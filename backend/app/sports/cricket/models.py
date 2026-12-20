"""Cricket-specific models."""
from __future__ import annotations

from enum import Enum
from uuid import uuid4

from sqlalchemy import JSON, Float, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class CricketFormat(Enum):
    """Cricket match format."""
    TEST = "test"
    ONE_DAY = "one_day"
    T20 = "t20"
    T10 = "t10"


class CricketInnings(Base):
    """Cricket innings record."""
    __tablename__ = "cricket_innings"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    innings_number: Mapped[int] = mapped_column(Integer, nullable=False)
    batting_team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False
    )
    bowling_team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False
    )
    runs_scored: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wickets_lost: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    overs_bowled: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    overs_remaining: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    run_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    required_run_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_complete: Mapped[bool] = mapped_column(default=False, nullable=False)
    is_final: Mapped[bool] = mapped_column(default=False, nullable=False)

    match: Mapped[Match] = relationship("Match", back_populates="cricket_innings")  # noqa: F821
    breakdown: Mapped[list[CricketInningsBreakdown]] = relationship("CricketInningsBreakdown", back_populates="innings")  # noqa: F821

    __table_args__ = (
        Index("ix_cricket_innings_match", "match_id", "innings_number", unique=True),
        {"extend_existing": True},
    )

    def __repr__(self) -> str:
        return f"<CricketInnings(match_id={self.match_id}, innings={self.innings_number}, {self.runs_scored}-{self.wickets_lost})>"


class CricketInningsBreakdown(Base):
    """Detailed batting/bowling breakdown for a cricket innings."""
    __tablename__ = "cricket_innings_breakdown"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    innings_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("cricket_innings.id", ondelete="CASCADE"), nullable=False
    )
    batsman_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("players.id", ondelete="SET NULL"), nullable=True
    )
    bowler_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("players.id", ondelete="SET NULL"), nullable=True
    )
    runs_scored: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    balls_faced: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    balls_bowled: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fours: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    sixes: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    fifties: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    hundreds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wickets_taken: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    overs_bowled: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    maidens: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wides: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    no_balls: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wides_bowled: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    extras: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    innings: Mapped[CricketInnings] = relationship("CricketInnings", back_populates="breakdown")

    __table_args__ = (
        Index("ix_cricket_breakdown_innings", "innings_id"),
        {"extend_existing": True},
    )

    @property
    def strike_rate(self) -> float:
        """Batting strike rate (runs per 100 balls)."""
        if self.balls_faced > 0:
            return (self.runs_scored / self.balls_faced) * 100.0
        return 0.0

    @property
    def economy_rate(self) -> float:
        """Bowling economy rate (runs per over)."""
        if self.overs_bowled > 0:
            return self.runs_scored / self.overs_bowled
        return 0.0

    def to_dict(self) -> dict:
        return {
            "batsman_id": str(self.batsman_id) if self.batsman_id else None,
            "bowler_id": str(self.bowler_id) if self.bowler_id else None,
            "runs_scored": self.runs_scored,
            "balls_faced": self.balls_faced,
            "balls_bowled": self.balls_bowled,
            "fours": self.fours,
            "sixes": self.sixes,
            "fifties": self.fifties,
            "hundreds": self.hundreds,
            "wickets_taken": self.wickets_taken,
            "overs_bowled": self.overs_bowled,
            "maidens": self.maidens,
            "wides": self.wides,
            "no_balls": self.no_balls,
            "wides_bowled": self.wides_bowled,
            "extras": self.extras,
            "strike_rate": self.strike_rate,
            "economy_rate": self.economy_rate,
        }


class CricketMatchState(Base):
    """Match state for cricket during an innings."""
    __tablename__ = "cricket_match_states"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    match_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("matches.id", ondelete="CASCADE"), nullable=False, index=True
    )
    innings_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    current_format: Mapped[str] = mapped_column(String(10), default="T20", nullable=False)
    batting_team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )
    bowling_team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False
    )
    batting_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    batting_wickets: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    bowling_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    bowling_wickets: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    overs_completed: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    overs_remaining: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    run_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    required_run_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    is_complete: Mapped[bool] = mapped_column(default=False, nullable=False)
    is_tie: Mapped[bool] = mapped_column(default=False, nullable=False)
    last_over_runs: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    last_over_wickets: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    match: Mapped[Match] = relationship("Match", back_populates="cricket_match_state")  # noqa: F821

    __table_args__ = (
        Index("ix_cricket_state_match_innings", "match_id", "innings_number"),
        {"extend_existing": True},
    )

    @property
    def overs_label(self) -> str:
        """Get overs format (e.g., '20.1', '15.3')."""
        overs_int = int(self.overs_completed)
        balls = int(round((self.overs_completed - overs_int) * 10))
        if overs_int == 0 and balls == 0:
            return "0.0"
        return f"{overs_int}.{balls}"

    def __repr__(self) -> str:
        return f"<CricketMatchState(match_id={self.match_id}, {self.overs_label}, {self.batting_score}-{self.batting_wickets})>"


class CricketTeamRating(Base):
    """Team rating for cricket match probability calculation."""
    __tablename__ = "cricket_team_ratings"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    team_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("teams.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    competition_id: Mapped[UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("competitions.id", ondelete="SET NULL"), nullable=True
    )
    season: Mapped[str | None] = mapped_column(String(10), nullable=True)
    format_type: Mapped[str] = mapped_column(String(10), default="T20", nullable=False)
    overall_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    batting_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    bowling_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    home_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    away_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    first_innings_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    second_innings_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    recent_form: Mapped[list] = mapped_column(JSON, default=list, nullable=False)
    form_rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    matches_analyzed: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    rating_confidence: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)

    # Legacy fields for backward compatibility
    rating: Mapped[float] = mapped_column(Float, default=1500.0, nullable=False)
    volatility: Mapped[float] = mapped_column(Float, default=200.0, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.5, nullable=False)
    matches_played: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wins: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    losses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    win_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    team: Mapped[Team] = relationship("Team", back_populates="cricket_team_ratings")  # noqa: F821

    __table_args__ = (
        {"extend_existing": True},
    )

    def update_after_match(self, won: bool, runs_for: int, runs_against: int) -> None:
        """Update rating after a cricket match using Elo-style update."""
        expected = 1 / (1 + 10 ** ((self.rating - 1500) / 400))
        k = 15 * min(1.0, self.matches_played / 50)

        actual = 1.0 if won else 0.0
        new_rating = self.rating + k * (actual - expected)

        self.rating = new_rating
        self.volatility = max(50, min(400, self.volatility + abs(actual - expected) * 10))
        self.confidence = min(1.0, self.confidence + 0.1)
        self.matches_played += 1
        if won:
            self.wins += 1
        else:
            self.losses += 1
        self.win_rate = self.wins / self.matches_played if self.matches_played > 0 else 0.0


# Module-level imports to resolve circular references for SQLAlchemy relationships
from app.models.match import Match  # noqa: E402, F401
from app.models.team import Team  # noqa: E402, F401
