"""Volleyball Intelligence Engine - Main processing pipeline."""
import asyncio
import logging
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.analysis.volleyball.features import (
    VolleyballFeatureExtractor,
    VolleyballFeatures,
    calculate_set_probability,
)
from app.analysis.volleyball.probability import (
    VolleyballProbabilityModel,
    calculate_odds_from_probability,
)
from app.models import Match
from app.sports.base.models import MatchStatus

# Probability threshold constants
WIN_THRESHOLD = 0.5
STRONG_FAVORITE_THRESHOLD = 0.7
UNDERDOG_THRESHOLD = 0.3
SIGNIFICANT_RATING_DIFF = 50
H2H_DOMINANCE_THRESHOLD = 0.6
H2H_WEAKNESS_THRESHOLD = 0.4
RECENT_EVENTS_BUFFER = 20
MOMENTUM_THRESHOLD = 3

logger = logging.getLogger(__name__)


class VolleyballIntelligenceEngine:
    """Engine for processing volleyball match data and generating predictions."""

    def __init__(self, db: AsyncSession | Callable[[], AsyncSession]):
        """Initialize the engine with either a session or session getter.

        Args:
            db: Either an AsyncSession instance or a callable that returns one
        """
        if callable(db):
            self._session_getter = db
            self.db = None  # Will be fetched lazily
        else:
            self._session_getter = None
            self.db = db

        # Initialize feature extractor with session getter
        session_source = self._session_getter if self._session_getter else self.db
        self.feature_extractor = VolleyballFeatureExtractor(session_source)
        self.probability_model = VolleyballProbabilityModel()

    async def _get_session(self) -> AsyncSession:
        """Get database session."""
        if self._session_getter:
            return self._session_getter()
        return self.db

    async def process_match(
        self,
        match: Match,
        include_live_state: bool = True,
    ) -> dict[str, Any]:
        """Process a match and generate comprehensive analysis.

        Returns:
            Dictionary containing match analysis, probabilities, and insights
        """
        result = {
            "match_id": str(match.id),
            "processed_at": datetime.now(UTC).isoformat(),
            "status": "processed",
        }

        try:
            # Extract features
            features = await self.feature_extractor.extract_match_features(
                match, include_live_state
            )

            # Calculate probabilities
            probabilities = await self._calculate_probabilities(match, features)

            # Generate insights
            insights = self._generate_insights(match, features, probabilities)

            # Store match state if available
            if include_live_state and match.volleyball_state:
                await self._store_match_analysis(match, features, probabilities, insights)

            result.update({
                "features": self._features_to_dict(features),
                "probabilities": probabilities,
                "insights": insights,
            })

        except Exception:
            logger.exception(f"Error processing match {match.id}")
            result["status"] = "error"
            result["error"] = "An error occurred during match processing"

        return result

    async def _calculate_probabilities(
        self,
        match: Match,
        features: VolleyballFeatures,
    ) -> dict[str, float]:
        """Calculate match and set probabilities."""
        probabilities = {
            "home_win_prob": 0.5,
            "away_win_prob": 0.5,
            "set_probs": [],
        }

        # Base probability from ratings
        rating_diff = features.home_rating - features.away_rating
        base_prob = 1 / (1 + 10 ** (-rating_diff / 400))

        # Adjust for home advantage
        base_prob = min(0.99, max(0.01, base_prob + features.home_court_advantage * 0.5))

        probabilities["home_win_prob"] = base_prob
        probabilities["away_win_prob"] = 1 - base_prob

        # Calculate set-by-set probabilities if we have state
        if match.volleyball_state:
            set_probs = []

            # Get set stats
            set_stats = {}
            if match.volleyball_set_stats:
                for stat in match.volleyball_set_stats:
                    set_stats[stat.set_number] = stat

            # Determine number of sets played
            max_set = 0
            if match.volleyball_state:
                max_set = max(max_set, match.volleyball_state.set_number or 0)
            if match.volleyball_set_stats:
                for stat in match.volleyball_set_stats:
                    max_set = max(max_set, stat.set_number)

            # Build set probabilities
            for set_num in range(1, 5):
                if set_num in set_stats:
                    stat = set_stats[set_num]
                    # Recreate set probability from stored data
                    prob = calculate_set_probability(
                        stat.home_points or 0,
                        stat.away_points or 0,
                        features.home_court_advantage if set_num == 1 else 0.05
                    )
                else:
                    # Use rating-based probability for unplayed sets
                    prob = base_prob if set_num == 1 else features.rating_diff / 1000 + 0.5
                set_probs.append(prob)

            probabilities["set_probs"] = set_probs

        return probabilities

    def _generate_insights(
        self,
        match: Match,
        features: VolleyballFeatures,
        probabilities: dict[str, float],
    ) -> dict[str, Any]:
        """Generate match insights and analysis."""
        insights = {
            "momentum": self._analyze_momentum(match, features),
            "tactical": self._analyze_tactics(features),
            "pressure": self._analyze_pressure(match, features),
            "predictions": {
                "winner": "home" if probabilities["home_win_prob"] > WIN_THRESHOLD else "away",
                "confidence": abs(probabilities["home_win_prob"] - WIN_THRESHOLD) * 2,
                "best_odds": calculate_odds_from_probability(probabilities["home_win_prob"]),
            },
            "recommendations": [],
        }

        # Generate recommendations
        if probabilities["home_win_prob"] > STRONG_FAVORITE_THRESHOLD:
            insights["recommendations"].append("Home team strong favorite - high confidence bet")
        elif probabilities["home_win_prob"] < UNDERDOG_THRESHOLD:
            insights["recommendations"].append("Away team strong favorite - value on home")

        if insights["momentum"]["home_form"]:
            insights["recommendations"].append("Home team in positive momentum")

        if features.rating_diff > SIGNIFICANT_RATING_DIFF:
            insights["recommendations"].append("Significant rating gap favors home team")
        elif features.rating_diff < -SIGNIFICANT_RATING_DIFF:
            insights["recommendations"].append("Significant rating gap favors away team")

        return insights

    def _analyze_momentum(
        self,
        match: Match,
        features: VolleyballFeatures,
    ) -> dict[str, Any]:
        """Analyze team momentum."""
        return {
            "home_form": features.current_form_diff > 0,
            "form_diff": features.current_form_diff,
            "h2h_home_wins": features.head_to_head_record > WIN_THRESHOLD,
            "h2h_advantage": "home" if features.head_to_head_record > H2H_DOMINANCE_THRESHOLD else ("away" if features.head_to_head_record < H2H_WEAKNESS_THRESHOLD else "none"),
        }

    def _analyze_tactics(self, features: VolleyballFeatures) -> dict[str, Any]:
        """Analyze tactical factors."""
        return {
            "rotation_advantage": features.rotation_advantage,
            "court_advantage": features.home_court_advantage,
            "attack_efficiency_diff": features.attack_efficiency,
            "block_effectiveness_diff": features.block_effectiveness,
        }

    def _analyze_pressure(
        self,
        match: Match,
        features: VolleyballFeatures,
    ) -> dict[str, Any]:
        """Analyze pressure situation."""
        pressure_context = {
            "is_deciding_set": False,
            "set_pressure": features.set_pressure,
            "pressure_indicators": [],
        }

        if features.sets_behind > 0:
            pressure_context["is_deciding_set"] = True
            pressure_context["pressure_indicators"].append("home_trailing")

        if features.sets_ahead > 0:
            pressure_context["is_deciding_set"] = True
            pressure_context["pressure_indicators"].append("home_leading")

        return pressure_context

    def _features_to_dict(self, features: VolleyballFeatures) -> dict[str, Any]:
        """Convert features to dictionary."""
        return {
            "rating_diff": features.rating_diff,
            "form_diff": features.current_form_diff,
            "h2h_record": features.head_to_head_record,
            "rotation_advantage": features.rotation_advantage,
            "set_pressure": features.set_pressure,
            "home_court_advantage": features.home_court_advantage,
            "tournament_stage": features.tournament_stage,
        }

    async def _store_match_analysis(
        self,
        match: Match,
        features: VolleyballFeatures,
        probabilities: dict[str, float],
        insights: dict[str, Any],
    ):
        """Store analysis results (for historical tracking)."""
        # This would store to a separate analysis table
        # For now, just log the analysis
        logger.debug(f"Match analysis stored for {match.id}")

    async def process_live_update(
        self,
        match_id: UUID,
        update: dict[str, Any],
    ) -> dict[str, Any]:
        """Process a live match update and recalculate probabilities.

        This is the main entry point for the WebSocket live update handler.
        """
        result = {
            "match_id": str(match_id),
            "timestamp": datetime.now(UTC).isoformat(),
            "status": "processed",
        }

        try:
            # Get current match state
            match = await self._get_match(match_id)
            if not match:
                result["status"] = "error"
                result["error"] = "Match not found"
                return result

            # Update match state based on incoming data
            await self._apply_update(match, update)

            # Extract current features for live probability calculation
            features = await self.feature_extractor.extract_match_features(match, include_live_state=True)

            # Recalculate probabilities
            probabilities = await self._calculate_probabilities(match, features)

            # Generate live insights
            insights = self._generate_live_insights(match, probabilities)

            result.update({
                "probabilities": probabilities,
                "insights": insights,
            })

        except Exception:
            logger.exception(f"Error processing live update for {match_id}")
            result["status"] = "error"
            result["error"] = "An error occurred during live update processing"

        return result

    async def _get_match(self, match_id: UUID) -> Match | None:
        """Get match by ID with related data."""
        db = await self._get_session()
        result = await db.execute(
            select(Match)
            .where(Match.id == match_id)
            .options(
                selectinload(Match.volleyball_state),
                selectinload(Match.volleyball_set_stats),
                selectinload(Match.volleyball_events),
            )
        )
        return result.scalar_one_or_none()

    async def _apply_update(
        self,
        match: Match,
        update: dict[str, Any],
    ):
        """Apply a live update to match state."""
        # Update match state based on event type
        event_type = update.get("event_type")

        if event_type == "point":
            await self._handle_point_update(match, update)
        elif event_type == "set_change":
            await self._handle_set_change(match, update)
        elif event_type == "match_end":
            await self._handle_match_end(match, update)

    async def _handle_point_update(
        self,
        match: Match,
        update: dict[str, Any],
    ):
        """Handle a point scored in the current set."""
        # Would create VolleyballMatchEvent and update state
        logger.debug(f"Point update for match {match.id}")

    async def _handle_set_change(
        self,
        match: Match,
        update: dict[str, Any],
    ):
        """Handle a set completion and transition to next set."""
        logger.debug(f"Set change for match {match.id}")

    async def _handle_match_end(
        self,
        match: Match,
        update: dict[str, Any],
    ):
        """Handle match completion."""
        db = await self._get_session()
        match.status = MatchStatus.FINISHED
        match.winner_id = update.get("winner_team_id")
        db.add(match)
        await db.commit()

    def _generate_live_insights(
        self,
        match: Match,
        probabilities: dict[str, float],
    ) -> dict[str, Any]:
        """Generate insights for a live match update."""
        return {
            "current_score": {
                "home": getattr(match, "home_score", 0),
                "away": getattr(match, "away_score", 0),
            },
            "set_scores": [
                {"home": s.home_points, "away": s.away_points}
                for s in (match.volleyball_set_stats or [])
            ],
            "probability_change": probabilities.get("change", 0),
            "key_momentum": self._identify_key_momentum(match),
        }

    def _identify_key_momentum(self, match: Match) -> str:
        """Identify what momentum factor is most significant."""
        if not match.volleyball_state:
            return "neutral"

        # Check recent point differential from events
        # Events use simple schema with `team` field as "home" or "away" string
        events = match.volleyball_events or []

        # Score events are those with event_type "point" or "set"
        recent_events = events[-RECENT_EVENTS_BUFFER:] if len(events) >= RECENT_EVENTS_BUFFER else events
        recent_home_points = sum(
            1 for e in recent_events
            if e.event_type in ("point", "set") and e.team == "home"
        )
        recent_away_points = sum(
            1 for e in recent_events
            if e.event_type in ("point", "set") and e.team == "away"
        )

        diff = recent_home_points - recent_away_points

        if diff >= MOMENTUM_THRESHOLD:
            return "home_momentum"
        if diff <= -MOMENTUM_THRESHOLD:
            return "away_momentum"
        return "neutral"

    async def get_match_history_analyzer(
        self,
        team_id: UUID,
        sport_id: UUID,
        lookback_days: int = 90,
    ) -> dict[str, Any]:
        """Analyze team's recent match history."""
        since = datetime.now(UTC).timestamp() - (lookback_days * 24 * 3600)

        db = await self._get_session()
        result = await db.execute(
            select(Match)
            .where(Match.sport_id == sport_id)
            .where(
                (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
            )
            .where(Match.actual_start >= since)
            .where(Match.status == MatchStatus.FINISHED)
            .order_by(Match.actual_start.desc())
            .limit(20)
        )

        matches = result.scalars().all()

        if not matches:
            return {"record": None, "win_rate": 0.5, "avg_margin": 0}

        wins = sum(1 for m in matches if m.winner_id == team_id)
        margins = []

        for m in matches:
            if m.winner_id == team_id:
                if m.home_team_id == team_id:
                    margins.append(m.home_score - m.away_score)
                else:
                    margins.append(m.away_score - m.home_score)
            elif m.home_team_id == team_id:
                margins.append(m.away_score - m.home_score)
            else:
                margins.append(m.home_score - m.away_score)

        win_rate = wins / len(matches)
        avg_margin = sum(margins) / len(margins) if margins else 0

        return {
            "total_matches": len(matches),
            "wins": wins,
            "losses": len(matches) - wins,
            "win_rate": win_rate,
            "avg_margin": avg_margin,
            "recent_form": "W" * wins + "L" * (len(matches) - wins),
        }


async def process_volleyball_matches_batch(
    db: AsyncSession,
    matches: list[Match],
) -> list[dict[str, Any]]:
    """Process multiple matches in batch."""
    engine = VolleyballIntelligenceEngine(db)

    tasks = [
        engine.process_match(match)
        for match in matches
    ]

    results = await asyncio.gather(*tasks)
    return list(results)
