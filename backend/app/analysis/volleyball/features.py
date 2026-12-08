"""Volleyball-specific feature engineering for match probability prediction."""
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any, Union, Callable
from uuid import UUID
import math

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Match, VolleyballMatchState, VolleyballSetStats, VolleyballMatchEvent


@dataclass
class VolleyballFeatures:
    """Feature set for volleyball match probability prediction."""
    # Match context features
    head_to_head_record: float = 0.0  # Home/Homes win rate (0-1)
    current_form_diff: float = 0.0  # Recent form differential

    # Team rating features
    home_rating: float = 1500.0
    away_rating: float = 1500.0
    rating_diff: float = 0.0  # Home rating - Away rating

    # Rotation features
    current_rotation_home: int = 1
    current_rotation_away: int = 1
    rotation_advantage: float = 0.0  # Based on court positions
    rotation_performance_home: float = 0.0
    rotation_performance_away: float = 0.0

    # Set progression features
    set_score_home: int = 0
    set_score_away: int = 0
    sets_behind: int = 0
    sets_ahead: int = 0
    set_pressure: float = 1.0  # 1 = leading, 0 = behind, 0.5 = tied

    # Momentum features
    recent_point_diff: int = 0  # Points won in last N points
    serve_pressure: float = 0.0  # Serve reception quality
    attack_efficiency: float = 0.0
    block_effectiveness: float = 0.0
    dig_success_rate: float = 0.0

    # Statistical features
    home_attack_pct: float = 0.0
    away_attack_pct: float = 0.0
    home_ace_rate: float = 0.0
    away_ace_rate: float = 0.0
    home_block_points: float = 0.0
    away_block_points: float = 0.0

    # Tactical features
    home_first_ball_control: float = 0.0  # Side-out percentage
    away_first_ball_control: float = 0.0
    home_serving_accuracy: float = 0.0
    away_serving_accuracy: float = 0.0

    # Environmental features
    home_court_advantage: float = 0.05  # Home court boost
    tournament_stage: float = 0.5  # 0 = early, 1 = final

    # Time-based features
    match_time_seconds: int = 0
    set_number: int = 1
    is_tiebreak: bool = False

    # Opponent pressure indicators
    away_under_pressure: bool = False
    home_under_pressure: bool = False

    # Fatigue factors
    home_fatigue: float = 0.0
    away_fatigue: float = 0.0


class VolleyballFeatureExtractor:
    """Extracts and computes volleyball features from match data."""

    POINTS_PER_SET = 25
    TIE_BREAK_POINTS = 15

    def __init__(self, db: Union[AsyncSession, Callable[[], AsyncSession]]):
        """Initialize the feature extractor.

        Args:
            db: Either an AsyncSession instance or a callable that returns one
        """
        if callable(db):
            self._session_getter = db
            self.db = None  # Will be fetched lazily
        else:
            self._session_getter = None
            self.db = db

    async def _get_session(self) -> AsyncSession:
        """Get database session (calls the getter for fresh session each time)."""
        if self._session_getter:
            return self._session_getter()
        if self.db is not None:
            return self.db
        raise RuntimeError("No database session available")

    async def extract_match_features(
        self,
        match: Match,
        include_live_state: bool = True,
    ) -> VolleyballFeatures:
        """Extract all features for a match."""
        features = VolleyballFeatures()

        # Base match context
        features.head_to_head_record = await self._get_head_to_head_record(match)
        features.current_form_diff = await self._get_form_differential(match)

        # Team ratings
        features.home_rating = await self._get_team_rating(match.home_team_id)
        features.away_rating = await self._get_team_rating(match.away_team_id)
        features.rating_diff = features.home_rating - features.away_rating

        # Rotation features
        if include_live_state and match.volleyball_state:
            features.current_rotation_home = match.volleyball_state.home_rotation or 1
            features.current_rotation_away = match.volleyball_state.away_rotation or 1
            features.rotation_advantage = self._calculate_rotation_advantage(
                features.current_rotation_home,
                features.current_rotation_away
            )

            # Momentum and set progression
            stats = match.volleyball_set_stats
            if stats:
                # Aggregate points won by each team across all sets
                # Each team has their own row per set with points_won for that set
                home_points = sum(s.points_won for s in stats if s.team_id == match.home_team_id)
                away_points = sum(s.points_won for s in stats if s.team_id == match.away_team_id)
                features.set_score_home = home_points
                features.set_score_away = away_points
                features.sets_behind = max(0, features.set_score_away - features.set_score_home)
                features.sets_ahead = max(0, features.set_score_home - features.set_score_away)
                features.set_pressure = self._calculate_set_pressure(features.sets_ahead, features.sets_behind)

        # Recent match statistics
        if include_live_state:
            recent_stats = await self._get_recent_match_stats(match)
            features.serve_pressure = recent_stats.get("serve_pressure", 0.5)
            features.attack_efficiency = recent_stats.get("attack_efficiency", 0.3)
            features.block_effectiveness = recent_stats.get("block_effectiveness", 0.2)
            features.dig_success_rate = recent_stats.get("dig_success_rate", 0.7)

            # Calculate serve percentage metrics
            if match.volleyball_set_stats:
                set_stats = match.volleyball_set_stats
                home_team_id = match.home_team_id
                home_serves = sum(s.serves_total for s in set_stats if s.team_id == home_team_id)
                home_aces = sum(s.serves_aces for s in set_stats if s.team_id == home_team_id)
                home_errors = sum(s.serves_errors for s in set_stats if s.team_id == home_team_id)

                if home_serves > 0:
                    features.home_serve_pct = (home_aces + home_serves - home_errors) / (home_serves * 2)
                    features.home_serve_pct = max(0.0, min(1.0, features.home_serve_pct))

                away_serves = sum(s.serves_total for s in set_stats if s.team_id == match.away_team_id)
                away_aces = sum(s.serves_aces for s in set_stats if s.team_id == match.away_team_id)
                away_errors = sum(s.serves_errors for s in set_stats if s.team_id == match.away_team_id)

                if away_serves > 0:
                    features.away_serve_pct = (away_aces + away_serves - away_errors) / (away_serves * 2)
                    features.away_serve_pct = max(0.0, min(1.0, features.away_serve_pct))

        # Tournament context
        features.tournament_stage = await self._get_tournament_stage(match)

        # Environmental
        features.home_court_advantage = self._calculate_home_advantage(match)

        return features

    def _calculate_rotation_advantage(self, home_rot: int, away_rot: int) -> float:
        """Calculate rotation-based court advantage.

        In volleyball, being in right side attack position (rotation 2 front)
        provides serving advantage. Being in back row defense (rotation 4,5)
        reduces attack effectiveness.
        """
        # Simplified rotation advantage model
        home_advantage = 0.0

        # Right side attackers (rotations 2, 3) have slight advantage
        if home_rot in (2, 3):
            home_advantage += 0.02
        if away_rot in (2, 3):
            home_advantage -= 0.02

        # Back row defenders (rotations 4, 5) are slightly weaker
        if home_rot in (4, 5):
            home_advantage -= 0.01
        if away_rot in (4, 5):
            home_advantage += 0.01

        return home_advantage

    def _calculate_set_pressure(self, sets_ahead: int, sets_behind: int) -> float:
        """Calculate pressure based on set score."""
        if sets_behind > 0:
            # Behind in sets - high pressure (0 = most pressure)
            return max(0.1, 1.0 - (sets_behind * 0.15))
        elif sets_ahead > 0:
            # Ahead in sets - reduced pressure
            return min(0.9, 0.7 + (sets_ahead * 0.1))
        return 0.5  # Tied

    async def _get_head_to_head_record(self, match: Match) -> float:
        """Get historical head-to-head record (home win rate)."""
        db = await self._get_session()
        result = await db.execute(
            select(Match)
            .where(Match.sport_id == match.sport_id)
            .where(Match.home_team_id == match.home_team_id)
            .where(Match.away_team_id == match.away_team_id)
            .where(Match.status == "finished")
        )
        history = result.scalars().all()

        if not history:
            return 0.5

        wins = sum(1 for m in history if m.home_score > m.away_score and m.winner_id == match.home_team_id)
        return wins / len(history)

    async def _get_form_differential(self, match: Match) -> float:
        """Get recent form differential (last 10 matches)."""
        # Home team recent form
        home_win_rate = await self._get_recent_win_rate(match.home_team_id, match.sport_id)
        away_win_rate = await self._get_recent_win_rate(match.away_team_id, match.sport_id)

        return home_win_rate - away_win_rate

    async def _get_recent_win_rate(self, team_id: UUID, sport_id: UUID) -> float:
        """Get win rate for team in last 10 matches."""
        db = await self._get_session()
        result = await db.execute(
            select(Match)
            .where(Match.sport_id == sport_id)
            .where(
                (Match.home_team_id == team_id) | (Match.away_team_id == team_id)
            )
            .where(Match.status == "finished")
            .order_by(Match.actual_start.desc())
            .limit(10)
        )
        matches = result.scalars().all()

        if not matches:
            return 0.5

        wins = sum(1 for m in matches if m.winner_id == team_id)
        return wins / len(matches)

    async def _get_team_rating(self, team_id: UUID) -> float:
        """Get team rating from VolleyballTeamRating or default."""
        from app.models import VolleyballTeamRating

        db = await self._get_session()
        result = await db.execute(
            select(VolleyballTeamRating).where(VolleyballTeamRating.team_id == team_id)
        )
        rating = result.scalar_one_or_none()
        return rating.rating if rating else 1500.0

    async def _get_recent_match_stats(self, match: Match) -> Dict[str, float]:
        """Get recent statistical performance indicators."""
        # This would aggregate stats from recent matches
        # Simplified implementation for now
        stats = {}

        # Get set stats if available
        if match.volleyball_set_stats:
            stats_set = match.volleyball_set_stats

            # Aggregate across all sets for the match
            home_serves = sum(s.serves_total for s in stats_set if s.team_id == match.home_team_id)
            away_serves = sum(s.serves_total for s in stats_set if s.team_id == match.away_team_id)
            home_aces = sum(s.serves_aces for s in stats_set if s.team_id == match.home_team_id)
            away_aces = sum(s.serves_aces for s in stats_set if s.team_id == match.away_team_id)

            total_aces = home_aces + away_aces
            total_serves = home_serves + away_serves

            if total_serves > 0:
                stats["ace_rate"] = total_aces / total_serves

            home_blocks = sum(s.blocks_kills for s in stats_set if s.team_id == match.home_team_id)
            away_blocks = sum(s.blocks_kills for s in stats_set if s.team_id == match.away_team_id)
            home_attacks = sum(s.attacks_total for s in stats_set if s.team_id == match.home_team_id)
            away_attacks = sum(s.attacks_total for s in stats_set if s.team_id == match.away_team_id)

            total_blocks = home_blocks + away_blocks
            total_attack = home_attacks + away_attacks

            if total_attack > 0:
                stats["block_effectiveness"] = total_blocks / total_attack

            stats["dig_success_rate"] = 0.7  # Placeholder
            stats["attack_efficiency"] = 0.35  # Placeholder
            stats["serve_pressure"] = 0.5  # Average

        return stats

    async def _get_tournament_stage(self, match: Match) -> float:
        """Get normalized tournament stage (0=early, 1=final)."""
        # Would need tournament bracket info
        # Simplified: use current period as proxy for importance
        if match.current_period:
            # In volleyball, later sets are more crucial
            return min(1.0, (match.current_period - 1) / 4.0)
        return 0.5

    def _calculate_home_advantage(self, match: Match) -> float:
        """Calculate home court advantage."""
        # Base home advantage varies by tournament
        # Default: 5% boost in win probability
        return 0.05

    async def extract_live_features(
        self,
        match: Match,
        set_number: int,
    ) -> VolleyballFeatures:
        """Extract features for live probability calculation."""
        features = VolleyballFeatures()
        db = await self._get_session()

        # Get current set state
        result = await db.execute(
            select(VolleyballMatchState)
            .where(VolleyballMatchState.match_id == match.id)
            .where(VolleyballMatchState.current_set == set_number)
        )
        current_set = result.scalar_one_or_none()

        if current_set:
            features.match_time_seconds = 0  # Would track real time
            features.set_number = set_number
            features.is_tiebreak = current_set.is_tiebreak

            # Current set score
            if current_set.home_points:
                features.set_score_home = current_set.home_points
            if current_set.away_points:
                features.set_score_away = current_set.away_points

            features.set_pressure = self._calculate_set_pressure(
                features.set_score_home, features.set_score_away
            )

        # Get set stats for both home and away teams
        result = await db.execute(
            select(VolleyballSetStats)
            .where(VolleyballSetStats.match_id == match.id)
            .where(VolleyballSetStats.set_number == set_number)
        )
        current_stats_list = result.scalars().all()

        if current_stats_list:
            home_stats = next((s for s in current_stats_list if s.team_id == match.home_team_id), None)
            away_stats = next((s for s in current_stats_list if s.team_id == match.away_team_id), None)

            if home_stats and away_stats:
                total_attacks = home_stats.attacks_total + away_stats.attacks_total
                if total_attacks > 0:
                    features.attack_efficiency = home_stats.attacks_total / total_attacks

                total_serves = home_stats.serves_total + away_stats.serves_total
                if total_serves > 0:
                    home_serve_pct = home_stats.serves_aces / max(1, home_stats.serves_total)
                    features.serve_pressure = home_serve_pct

        return features

    def features_to_dict(self, features: VolleyballFeatures) -> Dict[str, float]:
        """Convert features to dictionary for model input."""
        return {
            # Match context
            "h2h_record": features.head_to_head_record,
            "form_diff": features.current_form_diff,

            # Ratings
            "home_rating": features.home_rating,
            "away_rating": features.away_rating,
            "rating_diff": features.rating_diff,

            # Rotation
            "rotation_home": features.current_rotation_home,
            "rotation_away": features.current_rotation_away,
            "rotation_advantage": features.rotation_advantage,
            "rotation_perf_home": features.rotation_performance_home,
            "rotation_perf_away": features.rotation_performance_away,

            # Set progression
            "set_score_home": features.set_score_home,
            "set_score_away": features.set_score_away,
            "sets_behind": features.sets_behind,
            "sets_ahead": features.sets_ahead,
            "set_pressure": features.set_pressure,

            # Momentum
            "recent_point_diff": features.recent_point_diff,
            "serve_pressure": features.serve_pressure,
            "attack_efficiency": features.attack_efficiency,
            "block_effectiveness": features.block_effectiveness,
            "dig_success_rate": features.dig_success_rate,

            # Statistics
            "home_attack_pct": features.home_attack_pct,
            "away_attack_pct": features.away_attack_pct,
            "home_ace_rate": features.home_ace_rate,
            "away_ace_rate": features.away_ace_rate,
            "home_block_points": features.home_block_points,
            "away_block_points": features.away_block_points,

            # Tactical
            "home_first_ball_control": features.home_first_ball_control,
            "away_first_ball_control": features.away_first_ball_control,
            "home_serving_accuracy": features.home_serving_accuracy,
            "away_serving_accuracy": features.away_serving_accuracy,

            # Environmental
            "home_court_advantage": features.home_court_advantage,
            "tournament_stage": features.tournament_stage,

            # Time-based
            "match_time_seconds": features.match_time_seconds,
            "set_number": features.set_number,
            "is_tiebreak": int(features.is_tiebreak),

            # Pressure
            "away_under_pressure": int(features.away_under_pressure),
            "home_under_pressure": int(features.home_under_pressure),

            # Fatigue
            "home_fatigue": features.home_fatigue,
            "away_fatigue": features.away_fatigue,
        }


def calculate_set_probability(home_points: int, away_points: int, home_advantage: float = 0.05) -> float:
    """Calculate probability that home team wins the current set.

    Uses a logistic regression approximation based on point differential.
    """
    point_diff = home_points - away_points
    total_points = max(home_points + away_points, 1)

    # Simple logistic model with point differential
    # Base rate: home advantage
    base = 0.5 + home_advantage

    # Point differential adjustment
    diff_factor = point_diff / max(total_points, 1)

    # Logistic function
    logit = -1.0 + (0.05 * diff_factor * 100)  # Scale factor
    prob = 1 / (1 + math.exp(-logit))

    # Blend with base probability based on total points played
    weight = min(total_points / 25, 1.0)

    return base * (1 - weight) + prob * weight


def calculate_match_probability(
    set_probs: List[float],
    sets_to_win: int = 3,
    home_advantage: float = 0.05,
) -> float:
    """Calculate overall match probability from set probabilities.

    Uses dynamic programming to compute the probability of winning
    the match based on independent set probabilities.
    """
    if not set_probs:
        return 0.5 + home_advantage

    # State: (home_sets, away_sets) -> probability
    # We need to compute probability of winning 3 sets first

    # Simplified: use current set score
    current_score = len(set_probs)
    home_wins = sum(1 for i, p in enumerate(set_probs) if p > 0.5)
    away_wins = current_score - home_wins

    # If match already decided
    if home_wins >= sets_to_win:
        return 1.0
    if away_wins >= sets_to_win:
        return 0.0

    # Remaining sets needed
    sets_remaining = sets_to_win - max(home_wins, away_wins)

    # Current set probability (last computed)
    current_prob = set_probs[-1] if set_probs else 0.5

    # Simple approximation: weighted average of remaining chances
    # This is a simplification - real implementation would use DP
    remaining_prob = current_prob if set_probs else 0.5

    avg_prob = remaining_prob

    # Apply match situation
    if home_wins > away_wins:
        avg_prob = min(0.95, avg_prob + 0.1)
    elif away_wins > home_wins:
        avg_prob = max(0.05, avg_prob - 0.1)

    return avg_prob