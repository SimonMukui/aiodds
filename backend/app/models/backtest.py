"""Backtesting models for model validation."""
from datetime import UTC, datetime
from enum import Enum as PyEnum
from uuid import uuid4

from sqlalchemy import DateTime, Float, ForeignKey, Index, Integer, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class BacktestStatus(PyEnum):
    """Status of a backtest run."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"


class BacktestModel(PyEnum):
    """Available models for backtesting."""
    PREMATCH = "prematch"
    LIVE_SET = "live_set"
    LIVE_GAME = "live_game"
    MOMENTUM = "momentum"
    ROTATION = "rotation"


class BacktestRun(Base):
    """Backtest run configuration and results."""
    __tablename__ = "backtest_runs"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )

    # Configuration
    model_type: Mapped[str] = mapped_column(String(50), nullable=False)
    sport_code: Mapped[str] = mapped_column(String(20), nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    parameters: Mapped[dict] = mapped_column(JSONB, default=dict, nullable=False)

    # Status
    status: Mapped[str] = mapped_column(String(20), default=BacktestStatus.PENDING.value, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    error_message: Mapped[str | None] = mapped_column(String, nullable=True)

    # Results summary
    total_matches: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_opportunities_detected: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    opportunities_taken: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    wins: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    losses: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    win_rate: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Financial metrics
    total_stake: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    total_return: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    profit_loss: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    roi: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    avg_odd: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Performance metrics
    brier_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    log_loss: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Output paths
    results_path: Mapped[str | None] = mapped_column(String, nullable=True)
    summary_path: Mapped[str | None] = mapped_column(String, nullable=True)

    # Metadata
    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), onupdate=lambda: datetime.now(UTC), nullable=False)

    __table_args__ = (
        Index("ix_backtest_sport_status", "sport_code", "status"),
        Index("ix_backtest_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<BacktestRun({self.model_type} {self.sport_code} {self.status})>"

    @property
    def is_complete(self) -> bool:
        return self.status == BacktestStatus.COMPLETED.value

    @property
    def has_results(self) -> bool:
        return self.status == BacktestStatus.COMPLETED.value and self.total_matches > 0

    def calculate_performance_metrics(self) -> dict:
        """Calculate additional performance metrics."""
        if not self.has_results:
            return {}

        hit_rate = self.wins / self.opportunities_taken if self.opportunities_taken > 0 else 0
        avg_edge = (self.total_return / self.total_stake - 1) if self.total_stake > 0 else 0

        return {
            "hit_rate": hit_rate,
            "avg_edge": avg_edge,
            "avg_roi": self.roi,
            "profit_factor": self.total_return / self.total_stake if self.total_stake > 0 else 0,
            "matches_processed": self.total_matches,
            "opportunities_yield": self.total_opportunities_detected / max(self.total_matches, 1),
        }


class BacktestMatch(Base):
    """Individual match results from a backtest."""
    __tablename__ = "backtest_matches"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    run_id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("backtest_runs.id", ondelete="CASCADE"), nullable=False, index=True
    )
    match_external_id: Mapped[str] = mapped_column(String(100), nullable=False)

    # Bet details
    market_type: Mapped[str] = mapped_column(String(50), nullable=False)
    selection: Mapped[str] = mapped_column(String(50), nullable=False)
    bookmaker: Mapped[str] = mapped_column(String(50), nullable=False)
    odds_at_entry: Mapped[float] = mapped_column(Float, nullable=False)
    stake: Mapped[float] = mapped_column(Float, nullable=False)

    # Outcome
    predicted_winner: Mapped[str | None] = mapped_column(String(50), nullable=True)
    actual_winner: Mapped[str | None] = mapped_column(String(50), nullable=True)
    was_correct: Mapped[bool | None] = mapped_column(nullable=True)
    return_value: Mapped[float | None] = mapped_column(nullable=True)

    # Timing
    entry_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    exit_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    # Model confidence
    model_confidence: Mapped[float | None] = mapped_column(Float, nullable=True)
    expected_value: Mapped[float | None] = mapped_column(Float, nullable=True)

    run: Mapped["BacktestRun"] = relationship("BacktestRun", back_populates=None)

    __table_args__ = (
        Index("ix_backtest_matches_run_selection", "run_id", "selection"),
        Index("ix_backtest_matches_correct", "was_correct"),
    )

    def __repr__(self) -> str:
        return f"<BacktestMatch({self.match_external_id} {self.selection} correct={self.was_correct})>"

    @property
    def profit_loss(self) -> float | None:
        """Calculate P/L for this bet."""
        if self.was_correct is None or self.return_value is None:
            return None
        return self.return_value - self.stake


class ModelPerformance(Base):
    """Aggregated model performance by sport and time period."""
    __tablename__ = "model_performance"

    id: Mapped[UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid4
    )
    model_type: Mapped[str] = mapped_column(String(50), nullable=False)
    sport_code: Mapped[str] = mapped_column(String(20), nullable=False)

    # Time period
    period_start: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    period_end: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    # Performance metrics
    total_predictions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    correct_predictions: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    accuracy: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)

    # Calibration
    brier_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    calibration_error: Mapped[float | None] = mapped_column(Float, nullable=True)

    # Statistical significance
    confidence_interval_lower: Mapped[float | None] = mapped_column(Float, nullable=True)
    confidence_interval_upper: Mapped[float | None] = mapped_column(Float, nullable=True)

    created_at: Mapped[datetime] = mapped_column(default=lambda: datetime.now(UTC), nullable=False)

    __table_args__ = (
        Index("ix_model_perf_model_sport_period", "model_type", "sport_code", "period_start"),
        Index("ix_model_perf_sport", "sport_code"),
    )

    def __repr__(self) -> str:
        return f"<ModelPerformance({self.model_type} {self.sport_code} {self.accuracy:.2%})>"

    @property
    def is_well_calibrated(self) -> bool | None:
        """Check if model is well calibrated."""
        if self.calibration_error is None:
            return None
        return self.calibration_error < 0.1
