"""Live data ingestion pipeline."""
from dataclasses import dataclass
from datetime import datetime
from typing import List, Dict, Optional, Callable, Awaitable
from uuid import UUID
import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.core.database import get_db_session
from app.core.providers import provider_manager, LiveProvider
from app.core.sport_registry import SportCode, get_registry
from app.models import Match, VolleyballMatchState
from app.api.websocket import publish_match_update, publish_match_state_change

logger = logging.getLogger(__name__)


@dataclass
class LiveUpdate:
    """Represents a live match update."""
    match_id: str
    match_external_id: str
    update_type: str  # score, state, odds, event
    timestamp: datetime
    data: Dict
    period: Optional[int] = None


class LiveIngestionPipeline:
    """Pipeline for live match data ingestion."""

    def __init__(self, sport: SportCode):
        self.sport = sport
        self.registry = get_registry()
        self.config = self.registry.get_config(sport)
        self._running = False
        self._tasks: List[asyncio.Task] = []
        self._update_handlers: Dict[str, List[Callable[[LiveUpdate], Awaitable[None]]]] = {}

    async def start(self, match_ids: List[str] = None, interval_seconds: int = 5) -> None:
        """Start live ingestion for matches."""
        if self._running:
            logger.warning("Live ingestion already running")
            return

        self._running = True

        # If no match_ids provided, fetch all live matches
        if not match_ids:
            match_ids = await self._get_live_match_ids()

        logger.info(f"Starting live ingestion for {self.sport}: {len(match_ids)} matches")

        # Start ingestion task for each match
        for match_id in match_ids:
            task = asyncio.create_task(self._ingest_match_loop(match_id, interval_seconds))
            self._tasks.append(task)

    async def stop(self) -> None:
        """Stop live ingestion."""
        self._running = False

        for task in self._tasks:
            task.cancel()

        await asyncio.gather(*self._tasks, return_exceptions=True)
        self._tasks.clear()
        logger.info(f"Stopped live ingestion for {self.sport}")

    async def _get_live_match_ids(self) -> List[str]:
        """Get external IDs of currently live matches."""
        provider = provider_manager.get_best_provider(self.sport)
        if not provider or not isinstance(provider, LiveProvider):
            return []

        matches = await provider.fetch_live_matches(self.sport)
        return [m["external_id"] for m in matches]

    async def _ingest_match_loop(self, match_external_id: str, interval_seconds: int) -> None:
        """Continuous ingestion loop for a single match."""
        provider = provider_manager.get_best_provider(self.sport)
        if not provider or not isinstance(provider, LiveProvider):
            logger.error(f"No live provider for {self.sport}")
            return

        try:
            # Get internal match ID
            async with get_db_session() as db:
                result = await db.execute(
                    select(Match).where(Match.external_id == match_external_id)
                )
                match = result.scalar_one_or_none()
                if not match:
                    logger.warning(f"Match not found in DB: {match_external_id}")
                    return
                match_id = str(match.id)

            # Subscribe to live updates
            async for update in provider.subscribe_live_updates(self.sport, [match_external_id]):
                if not self._running:
                    break

                try:
                    await self._process_update(match_id, match_external_id, update)
                except Exception as e:
                    logger.error(f"Error processing live update for {match_external_id}: {e}")

                await asyncio.sleep(interval_seconds)

        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Live ingestion loop error for {match_external_id}: {e}")

    async def _process_update(
        self, match_id: str, match_external_id: str, update: Dict
    ) -> None:
        """Process a live update from provider."""
        update_type = update.get("type", "unknown")
        data = update.get("data", {})
        timestamp = datetime.fromisoformat(update.get("timestamp", datetime.utcnow().isoformat()))
        period = data.get("period")

        live_update = LiveUpdate(
            match_id=match_id,
            match_external_id=match_external_id,
            update_type=update_type,
            timestamp=timestamp,
            data=data,
            period=period,
        )

        # Update database
        await self._update_match_state(match_id, live_update)

        # Publish to WebSocket
        if update_type == "score_update":
            await publish_match_update(match_external_id, {
                "timestamp": timestamp.isoformat(),
                "home_score": data.get("home_score"),
                "away_score": data.get("away_score"),
                "period": period,
            })
        elif update_type == "state_change":
            await publish_match_state_change(match_external_id, {
                "timestamp": timestamp.isoformat(),
                "period": period,
                "state": data.get("state"),
            })

        # Call registered handlers
        handlers = self._update_handlers.get(update_type, [])
        for handler in handlers:
            try:
                await handler(live_update)
            except Exception as e:
                logger.error(f"Handler error for {update_type}: {e}")

    async def _update_match_state(self, match_id: str, update: LiveUpdate) -> None:
        """Update match state in database."""
        async with get_db_session() as db:
            # Update main match record
            result = await db.execute(select(Match).where(Match.id == UUID(match_id)))
            match = result.scalar_one_or_none()
            if not match:
                return

            data = update.data
            if "home_score" in data:
                match.home_score = data["home_score"]
            if "away_score" in data:
                match.away_score = data["away_score"]
            if update.period:
                match.current_period = update.period

            # Update sport-specific state
            if self.sport == SportCode.VOLLEYBALL:
                await self._update_volleyball_state(db, match, update)

            await db.commit()

    async def _update_volleyball_state(
        self, db: AsyncSession, match: Match, update: LiveUpdate
    ) -> None:
        """Update volleyball-specific match state."""
        data = update.data
        period = update.period or match.current_period or 1

        # Get or create match state
        result = await db.execute(
            select(VolleyballMatchState).where(
                VolleyballMatchState.match_id == match.id,
                VolleyballMatchState.current_set == period,
            )
        )
        state = result.scalar_one_or_none()

        if not state:
            state = VolleyballMatchState(
                match_id=match.id,
                current_set=period,
            )
            db.add(state)

        # Update state fields
        if "home_score" in data:
            state.home_points = data["home_score"]
        if "away_score" in data:
            state.away_points = data["away_score"]
        if "serving_team_id" in data:
            state.serving_team_id = data["serving_team_id"]
        if "home_rotation" in data:
            state.home_rotation = data["home_rotation"]
        if "away_rotation" in data:
            state.away_rotation = data["away_rotation"]

        state.updated_at = update.timestamp

    def register_handler(
        self, update_type: str, handler: Callable[[LiveUpdate], Awaitable[None]]
    ) -> None:
        """Register a handler for specific update types."""
        if update_type not in self._update_handlers:
            self._update_handlers[update_type] = []
        self._update_handlers[update_type].append(handler)

    def unregister_handler(
        self, update_type: str, handler: Callable[[LiveUpdate], Awaitable[None]]
    ) -> None:
        """Unregister a handler."""
        if update_type in self._update_handlers:
            self._update_handlers[update_type].remove(handler)


# Global pipeline instances
_live_pipelines: Dict[SportCode, LiveIngestionPipeline] = {}


def get_live_pipeline(sport: SportCode) -> LiveIngestionPipeline:
    """Get or create live ingestion pipeline for sport."""
    if sport not in _live_pipelines:
        _live_pipelines[sport] = LiveIngestionPipeline(sport)
    return _live_pipelines[sport]


async def start_all_live_pipelines() -> None:
    """Start live ingestion for all sports."""
    for sport in SportCode:
        pipeline = get_live_pipeline(sport)
        await pipeline.start()


async def stop_all_live_pipelines() -> None:
    """Stop all live ingestion pipelines."""
    for pipeline in _live_pipelines.values():
        await pipeline.stop()