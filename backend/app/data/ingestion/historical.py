"""Historical data ingestion pipeline."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Set
from uuid import UUID
import asyncio
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_

from app.core.database import get_db_session
from app.core.providers import provider_manager, HistoricalProvider
from app.core.sport_registry import SportCode, get_registry
from app.models import (
    Sport, Competition, Venue, Team, Player, Match, MatchParticipant,
    VolleyballMatchState, VolleyballSetStats, VolleyballMatchEvent,
    VolleyballTeamRating,
)

logger = logging.getLogger(__name__)


@dataclass
class IngestionResult:
    """Result of an ingestion operation."""
    sport: SportCode
    matches_processed: int = 0
    matches_created: int = 0
    matches_updated: int = 0
    events_processed: int = 0
    players_processed: int = 0
    errors: List[str] = None
    duration_seconds: float = 0.0

    def __post_init__(self):
        if self.errors is None:
            self.errors = []


class BaseIngestionPipeline(ABC):
    """Base class for ingestion pipelines."""

    def __init__(self, sport: SportCode):
        self.sport = sport
        self.registry = get_registry()
        self.config = self.registry.get_config(sport)

    @abstractmethod
    async def run(self, **kwargs) -> IngestionResult:
        """Run the ingestion pipeline."""
        pass

    async def _get_or_create_sport(self, db: AsyncSession) -> Sport:
        """Get or create sport record."""
        result = await db.execute(select(Sport).where(Sport.code == self.sport.value))
        sport = result.scalar_one_or_none()
        if not sport:
            sport = Sport(code=self.sport.value, name=self.config.name, is_active=True)
            db.add(sport)
            await db.flush()
        return sport

    async def _get_or_create_competition(
        self, db: AsyncSession, name: str, external_id: str = None
    ) -> Competition:
        """Get or create competition."""
        query = select(Competition).where(Competition.name == name)
        if external_id:
            query = query.where(Competition.external_id == external_id)
        result = await db.execute(query)
        comp = result.scalar_one_or_none()
        if not comp:
            comp = Competition(
                name=name,
                external_id=external_id or name.lower().replace(" ", "_"),
                sport_id=(await self._get_or_create_sport(db)).id,
            )
            db.add(comp)
            await db.flush()
        return comp

    async def _get_or_create_venue(
        self, db: AsyncSession, name: str, external_id: str = None
    ) -> Venue:
        """Get or create venue."""
        query = select(Venue).where(Venue.name == name)
        if external_id:
            query = query.where(Venue.external_id == external_id)
        result = await db.execute(query)
        venue = result.scalar_one_or_none()
        if not venue:
            venue = Venue(
                name=name,
                external_id=external_id or name.lower().replace(" ", "_"),
            )
            db.add(venue)
            await db.flush()
        return venue

    async def _get_or_create_team(
        self, db: AsyncSession, name: str, short_name: str, sport_id: UUID, external_id: str = None
    ) -> Team:
        """Get or create team."""
        result = await db.execute(
            select(Team).where(Team.name == name, Team.sport_id == sport_id)
        )
        team = result.scalar_one_or_none()
        if not team:
            team = Team(
                name=name,
                short_name=short_name,
                sport_id=sport_id,
                external_id=external_id or name.lower().replace(" ", "_"),
            )
            db.add(team)
            await db.flush()
        return team

    async def _get_or_create_player(
        self, db: AsyncSession, name: str, team_id: UUID, external_id: str = None, **kwargs
    ) -> Player:
        """Get or create player."""
        result = await db.execute(
            select(Player).where(Player.name == name, Player.team_id == team_id)
        )
        player = result.scalar_one_or_none()
        if not player:
            player = Player(
                name=name,
                team_id=team_id,
                external_id=external_id or name.lower().replace(" ", "_"),
                **kwargs
            )
            db.add(player)
            await db.flush()
        return player


class HistoricalIngestionPipeline(BaseIngestionPipeline):
    """Pipeline for ingesting historical match data."""

    def __init__(self, sport: SportCode):
        super().__init__(sport)
        self.provider = provider_manager.get_best_provider(sport)

    async def run(
        self,
        start_date: datetime,
        end_date: datetime,
        batch_size: int = 100,
        provider_name: Optional[str] = None,
    ) -> IngestionResult:
        """Run historical ingestion for a date range."""
        start_time = datetime.utcnow()
        result = IngestionResult(sport=self.sport)

        if not self.provider:
            result.errors.append(f"No provider available for {self.sport}")
            return result

        try:
            logger.info(f"Starting historical ingestion for {self.sport} from {start_date} to {end_date}")

            # Fetch matches from provider
            matches = await self.provider.fetch_historical_matches(self.sport, start_date, end_date)
            logger.info(f"Fetched {len(matches)} historical matches")

            # Process in batches
            for i in range(0, len(matches), batch_size):
                batch = matches[i:i + batch_size]
                await self._process_batch(batch, result)

                # Log progress
                if i % (batch_size * 5) == 0:
                    logger.info(f"Processed {i + len(batch)}/{len(matches)} matches")

            result.duration_seconds = (datetime.utcnow() - start_time).total_seconds()
            logger.info(f"Historical ingestion completed in {result.duration_seconds:.1f}s: {result}")

        except Exception as e:
            logger.error(f"Historical ingestion failed: {e}")
            result.errors.append(str(e))
            result.duration_seconds = (datetime.utcnow() - start_time).total_seconds()

        return result

    async def _process_batch(self, matches: List[Dict], result: IngestionResult) -> None:
        """Process a batch of matches."""
        async with get_db_session() as db:
            sport = await self._get_or_create_sport(db)

            for match_data in matches:
                try:
                    await self._process_match(db, match_data, sport, result)
                    result.matches_processed += 1
                except Exception as e:
                    logger.error(f"Error processing match {match_data.get('external_id')}: {e}")
                    result.errors.append(f"Match {match_data.get('external_id')}: {e}")

            await db.commit()

    async def _process_match(
        self, db: AsyncSession, match_data: Dict, sport: Sport, result: IngestionResult
    ) -> None:
        """Process a single match."""
        external_id = match_data.get("external_id")
        if not external_id:
            raise ValueError("Match missing external_id")

        # Check if match exists
        existing = await db.execute(
            select(Match).where(Match.external_id == external_id, Match.sport_id == sport.id)
        )
        match = existing.scalar_one_or_none()

        is_new = False
        if not match:
            match = Match(
                external_id=external_id,
                sport_id=sport.id,
                status=match_data.get("status", "finished"),
            )
            is_new = True

        # Update match fields
        competition = await self._get_or_create_competition(
            db, match_data.get("competition", "Unknown League")
        )
        venue = await self._get_or_create_venue(db, match_data.get("venue", "Unknown Venue"))

        home_team = await self._get_or_create_team(
            db,
            match_data["home_team"],
            match_data["home_team"][:3].upper(),
            sport.id,
        )
        away_team = await self._get_or_create_team(
            db,
            match_data["away_team"],
            match_data["away_team"][:3].upper(),
            sport.id,
        )

        match.competition_id = competition.id
        match.venue_id = venue.id
        match.scheduled_start = datetime.fromisoformat(match_data["scheduled_start"].replace("Z", "+00:00"))

        if match_data.get("actual_start"):
            match.actual_start = datetime.fromisoformat(match_data["actual_start"].replace("Z", "+00:00"))
        if match_data.get("actual_end"):
            match.actual_end = datetime.fromisoformat(match_data["actual_end"].replace("Z", "+00:00"))

        match.status = match_data.get("status", "finished")
        match.current_period = match_data.get("current_period")
        match.home_score = match_data.get("home_score")
        match.away_score = match_data.get("away_score")
        match.winner = match_data.get("winner")

        if is_new:
            db.add(match)
            result.matches_created += 1
        else:
            result.matches_updated += 1

        await db.flush()

        # Create participants
        await self._create_participants(db, match, home_team, away_team)

        # Fetch and store events if detailed events needed
        if self.config.requires_detailed_events:
            await self._ingest_match_events(db, match, result)

    async def _create_participants(
        self, db: AsyncSession, match: Match, home_team: Team, away_team: Team
    ) -> None:
        """Create match participants."""
        # Check if participants exist
        existing = await db.execute(
            select(MatchParticipant).where(
                MatchParticipant.match_id == match.id,
                MatchParticipant.team_id == home_team.id,
            )
        )
        if not existing.scalar_one_or_none():
            db.add(MatchParticipant(
                match_id=match.id,
                team_id=home_team.id,
                is_home=True,
            ))

        existing = await db.execute(
            select(MatchParticipant).where(
                MatchParticipant.match_id == match.id,
                MatchParticipant.team_id == away_team.id,
            )
        )
        if not existing.scalar_one_or_none():
            db.add(MatchParticipant(
                match_id=match.id,
                team_id=away_team.id,
                is_home=False,
            ))

    async def _ingest_match_events(self, db: AsyncSession, match: Match, result: IngestionResult) -> None:
        """Ingest detailed match events."""
        if not isinstance(self.provider, HistoricalProvider):
            return

        try:
            events = await self.provider.fetch_match_events(self.sport, match.external_id)
            event_class = self.registry.get_event_class(self.sport)

            for event_data in events:
                # Create sport-specific event
                if self.sport == SportCode.VOLLEYBALL:
                    await self._create_volleyball_event(db, match, event_data)
                # Add other sports as needed

                result.events_processed += 1
        except Exception as e:
            logger.warning(f"Could not ingest events for match {match.external_id}: {e}")

    async def _create_volleyball_event(
        self, db: AsyncSession, match: Match, event_data: Dict
    ) -> None:
        """Create volleyball match event."""
        event = VolleyballMatchEvent(
            match_id=match.id,
            event_type=event_data.get("event_type", "unknown"),
            period=event_data.get("period", 1),
            timestamp_seconds=event_data.get("timestamp_seconds", 0),
            team=event_data.get("team"),
            player_name=event_data.get("player"),
            details=event_data.get("details", {}),
        )
        db.add(event)


class LiveIngestionPipeline(BaseIngestionPipeline):
    """Pipeline for live match data ingestion."""

    def __init__(self, sport: SportCode):
        super().__init__(sport)

    async def run(self, match_ids: List[str], provider_name: Optional[str] = None) -> IngestionResult:
        """Run live ingestion for specific matches."""
        result = IngestionResult(sport=self.sport)
        # Implementation for live updates
        return result


class OddsIngestionPipeline(BaseIngestionPipeline):
    """Pipeline for odds data ingestion."""

    def __init__(self, sport: SportCode):
        super().__init__(sport)

    async def run(
        self,
        match_ids: List[str] = None,
        start_date: datetime = None,
        end_date: datetime = None,
    ) -> IngestionResult:
        """Run odds ingestion."""
        result = IngestionResult(sport=self.sport)
        # Implementation for odds ingestion
        return result