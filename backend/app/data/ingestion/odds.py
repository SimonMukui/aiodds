"""Odds data ingestion pipeline."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set
from uuid import UUID
import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, or_

from app.core.database import get_db_session
from app.core.providers import provider_manager, OddsProvider
from app.core.sport_registry import SportCode, MarketType, get_registry
from app.models import Match, Odds, Opportunity
from app.api.websocket import publish_odds_update

logger = logging.getLogger(__name__)


@dataclass
class OddsSnapshot:
    """Snapshot of odds for a match at a point in time."""
    match_id: str
    match_external_id: str
    timestamp: datetime
    odds: List[Dict]  # List of {bookmaker, market_type, selection, odds}
    best_odds: Dict[str, Dict]  # market_type -> selection -> {odds, bookmaker}


class OddsIngestionPipeline:
    """Pipeline for odds data ingestion."""

    def __init__(self, sport: SportCode):
        self.sport = sport
        self.registry = get_registry()
        self.config = self.registry.get_config(sport)
        self._running = False
        self._tasks: List[asyncio.Task] = []
        self._seen_odds: Dict[str, Dict] = {}  # match_external_id -> {market_selection -> odds}

    async def run_once(
        self,
        match_ids: List[str] = None,
        days_ahead: int = 7,
    ) -> Dict:
        """Run a single odds ingestion cycle."""
        start_time = datetime.utcnow()
        result = {
            "matches_processed": 0,
            "odds_stored": 0,
            "opportunities_detected": 0,
            "errors": [],
            "duration_seconds": 0,
        }

        try:
            # Get matches to process
            if match_ids:
                matches = await self._get_matches_by_external_ids(match_ids)
            else:
                matches = await self._get_upcoming_matches(days_ahead)

            logger.info(f"Processing odds for {len(matches)} matches")

            for match in matches:
                try:
                    await self._process_match_odds(match, result)
                    result["matches_processed"] += 1
                except Exception as e:
                    logger.error(f"Error processing odds for match {match.external_id}: {e}")
                    result["errors"].append(f"Match {match.external_id}: {e}")

        except Exception as e:
            logger.error(f"Odds ingestion failed: {e}")
            result["errors"].append(str(e))

        result["duration_seconds"] = (datetime.utcnow() - start_time).total_seconds()
        return result

    async def start_continuous(self, interval_seconds: int = 60, days_ahead: int = 7) -> None:
        """Start continuous odds ingestion."""
        if self._running:
            logger.warning("Odds ingestion already running")
            return

        self._running = True
        logger.info(f"Starting continuous odds ingestion for {self.sport} every {interval_seconds}s")

        while self._running:
            try:
                await self.run_once(days_ahead=days_ahead)
            except Exception as e:
                logger.error(f"Continuous odds ingestion error: {e}")

            await asyncio.sleep(interval_seconds)

    def stop(self) -> None:
        """Stop continuous odds ingestion."""
        self._running = False
        logger.info(f"Stopped odds ingestion for {self.sport}")

    async def _get_upcoming_matches(self, days_ahead: int) -> List[Match]:
        """Get upcoming matches from database."""
        async with get_db_session() as db:
            cutoff = datetime.utcnow() + timedelta(days=days_ahead)
            result = await db.execute(
                select(Match).where(
                    Match.sport_id == (await self._get_sport_id(db)),
                    Match.status.in_(["scheduled", "live"]),
                    Match.scheduled_start <= cutoff,
                )
            )
            return result.scalars().all()

    async def _get_matches_by_external_ids(self, external_ids: List[str]) -> List[Match]:
        """Get matches by external IDs."""
        async with get_db_session() as db:
            sport_id = await self._get_sport_id(db)
            result = await db.execute(
                select(Match).where(
                    Match.sport_id == sport_id,
                    Match.external_id.in_(external_ids),
                )
            )
            return result.scalars().all()

    async def _get_sport_id(self, db: AsyncSession) -> UUID:
        """Get sport ID."""
        from app.models import Sport
        result = await db.execute(select(Sport).where(Sport.code == self.sport.value))
        sport = result.scalar_one()
        return sport.id

    async def _process_match_odds(self, match: Match, result: Dict) -> None:
        """Process odds for a single match."""
        provider = provider_manager.get_best_provider(self.sport)
        if not provider or not isinstance(provider, OddsProvider):
            return

        # Fetch odds from provider
        if match.status == "live":
            odds_data = await provider.fetch_live_odds(self.sport, match.external_id)
        else:
            odds_data = await provider.fetch_pre_match_odds(self.sport, match.external_id)

        if not odds_data:
            return

        # Group by market and selection, find best odds
        best_odds = self._find_best_odds(odds_data)

        # Store odds snapshots
        await self._store_odds(match, odds_data, result)

        # Check for significant odds movements
        await self._check_odds_movements(match, best_odds, result)

        # Publish to WebSocket
        await publish_odds_update(match.external_id, {
            "timestamp": datetime.utcnow().isoformat(),
            "odds": best_odds,
        })

    def _find_best_odds(self, odds_data: List[Dict]) -> Dict:
        """Find best odds for each market/selection combination."""
        best = {}

        for odd in odds_data:
            key = f"{odd['market_type']}:{odd['selection']}"
            if key not in best or odd['odds'] > best[key]['odds']:
                best[key] = {
                    'odds': odd['odds'],
                    'bookmaker': odd['bookmaker'],
                    'market_type': odd['market_type'],
                    'selection': odd['selection'],
                }

        # Group by market
        by_market = {}
        for key, value in best.items():
            market = value['market_type']
            if market not in by_market:
                by_market[market] = {}
            by_market[market][value['selection']] = value

        return by_market

    async def _store_odds(
        self, match: Match, odds_data: List[Dict], result: Dict
    ) -> None:
        """Store odds in database."""
        async with get_db_session() as db:
            timestamp = datetime.utcnow()

            for odd in odds_data:
                # Check if this exact odds already exists (avoid duplicates)
                existing = await db.execute(
                    select(Odds).where(
                        Odds.match_id == match.id,
                        Odds.bookmaker == odd['bookmaker'],
                        Odds.market_type == odd['market_type'],
                        Odds.selection == odd['selection'],
                        Odds.odds == odd['odds'],
                    )
                )

                if existing.scalar_one_or_none():
                    continue

                odds_record = Odds(
                    match_id=match.id,
                    bookmaker=odd['bookmaker'],
                    market_type=odd['market_type'],
                    selection=odd['selection'],
                    odds=odd['odds'],
                    timestamp=datetime.fromisoformat(
                        odd.get('timestamp', timestamp.isoformat()).replace('Z', '+00:00')
                    ),
                )
                db.add(odds_record)
                result["odds_stored"] += 1

            await db.commit()

    async def _check_odds_movements(
        self, match: Match, best_odds: Dict, result: Dict
    ) -> None:
        """Check for significant odds movements."""
        match_key = match.external_id

        if match_key not in self._seen_odds:
            self._seen_odds[match_key] = best_odds
            return

        previous = self._seen_odds[match_key]

        for market, selections in best_odds.items():
            if market not in previous:
                continue

            for selection, current in selections.items():
                if selection not in previous[market]:
                    continue

                prev_odds = previous[market][selection]['odds']
                curr_odds = current['odds']

                # Calculate percentage change
                change_pct = (curr_odds - prev_odds) / prev_odds

                # Significant movement threshold (configurable)
                if abs(change_pct) >= 0.05:  # 5% movement
                    logger.info(
                        f"Significant odds movement: {match.external_id} "
                        f"{market}:{selection} {prev_odds:.2f} -> {curr_odds:.2f} "
                        f"({change_pct:+.1%})"
                    )

                    # Could trigger opportunity re-evaluation here
                    result["opportunities_detected"] += 1

        self._seen_odds[match_key] = best_odds

    async def get_odds_history(
        self, match_external_id: str, hours_back: int = 24
    ) -> List[Dict]:
        """Get odds history for a match."""
        async with get_db_session() as db:
            match_result = await db.execute(
                select(Match).where(Match.external_id == match_external_id)
            )
            match = match_result.scalar_one_or_none()
            if not match:
                return []

            cutoff = datetime.utcnow() - timedelta(hours=hours_back)
            result = await db.execute(
                select(Odds).where(
                    Odds.match_id == match.id,
                    Odds.timestamp >= cutoff,
                ).order_by(Odds.timestamp)
            )

            odds = result.scalars().all()
            return [
                {
                    "bookmaker": o.bookmaker,
                    "market_type": o.market_type,
                    "selection": o.selection,
                    "odds": o.odds,
                    "timestamp": o.timestamp.isoformat(),
                }
                for o in odds
            ]


# Global pipeline instances
_odds_pipelines: Dict[SportCode, OddsIngestionPipeline] = {}


def get_odds_pipeline(sport: SportCode) -> OddsIngestionPipeline:
    """Get or create odds ingestion pipeline for sport."""
    if sport not in _odds_pipelines:
        _odds_pipelines[sport] = OddsIngestionPipeline(sport)
    return _odds_pipelines[sport]


async def run_odds_ingestion_all_sports(days_ahead: int = 7) -> Dict:
    """Run odds ingestion for all sports."""
    results = {}
    for sport in SportCode:
        pipeline = get_odds_pipeline(sport)
        results[sport.value] = await pipeline.run_once(days_ahead=days_ahead)
    return results