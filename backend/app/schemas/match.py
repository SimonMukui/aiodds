"""Pydantic schemas for matches API responses."""

from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class TeamSummary(BaseModel):
    """Summary of a team participating in a match."""
    id: UUID
    name: str
    # Basic team info - can be expanded as needed

    model_config = ConfigDict(from_attributes=True)


class MatchStatusInfo(BaseModel):
    """Match status with volleyball-specific details."""
    status: str
    scheduled_start: datetime | None = None
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    winner_id: UUID | None = None

    model_config = ConfigDict(from_attributes=True)


class VolleyballMatchStateSchema(BaseModel):
    """Volleyball match state during a set."""
    current_set: int = 1
    sets_to_win: int = 3
    max_sets: int = 5
    deciding_set_points: int = 15
    regular_set_points: int = 25
    home_sets_won: int = 0
    away_sets_won: int = 0
    home_points: int = 0
    away_points: int = 0
    serving_team_id: UUID | None = None
    serve_count: int = 0
    home_rotation: int | None = None
    away_rotation: int | None = None
    is_tiebreak: bool = False
    set_status: str | None = None
    home_set_scores: list[Any] = None
    away_set_scores: list[Any] = None
    home_timeouts: int = 0
    away_timeouts: int = 0
    technical_timeouts_taken: list[Any] = None
    home_challenges: int = 0
    away_challenges: int = 0

    model_config = ConfigDict(from_attributes=True)

    def __init__(self, **data):
        super().__init__(**data)
        if self.home_set_scores is None:
            self.home_set_scores = []
        if self.away_set_scores is None:
            self.away_set_scores = []
        if self.technical_timeouts_taken is None:
            self.technical_timeouts_taken = []


class VolleyballSetStatsSchema(BaseModel):
    """Statistics for a single volleyball set."""
    set_number: int = 1
    points_won: int = 0
    points_lost: int = 0
    attacks_total: int = 0
    attacks_kills: int = 0
    attacks_errors: int = 0
    attacks_blocked: int = 0
    serves_total: int = 0
    serves_aces: int = 0
    serves_errors: int = 0
    receptions_total: int = 0
    receptions_perfect: int = 0
    receptions_good: int = 0
    receptions_poor: int = 0
    reception_errors: int = 0
    blocks_total: int = 0
    blocks_kills: int = 0
    blocks_touches: int = 0
    digs_total: int = 0
    digs_excellent: int = 0
    digs_good: int = 0
    rotation_stats: dict[str, Any] = None
    winner: str | None = None
    duration_seconds: int | None = None

    model_config = ConfigDict(from_attributes=True)

    def __init__(self, **data):
        super().__init__(**data)
        if self.rotation_stats is None:
            self.rotation_stats = {}


class VolleyballMatchEventSchema(BaseModel):
    """Individual event in a volleyball match."""
    event_type: str
    period: int = 1
    timestamp_seconds: int = 0
    team: str | None = None
    player_name: str | None = None
    details: dict[str, Any] = None

    model_config = ConfigDict(from_attributes=True)

    def __init__(self, **data):
        super().__init__(**data)
        if self.details is None:
            self.details = {}


class VolleyballTeamRatingSchema(BaseModel):
    """Team rating for volleyball match probability calculation."""
    overall_rating: float = 1500.0
    attack_rating: float = 1500.0
    serve_rating: float = 1500.0
    block_rating: float = 1500.0
    reception_rating: float = 1500.0
    defense_rating: float = 1500.0
    home_rating: float = 1500.0
    away_rating: float = 1500.0
    first_set_rating: float = 1500.0
    deciding_set_rating: float = 1500.0
    rotation_ratings: dict[str, Any] = None
    recent_form: list[Any] = None
    form_rating: float = 1500.0
    matches_analyzed: int = 0
    rating_confidence: float = 0.5

    model_config = ConfigDict(from_attributes=True)

    def __init__(self, **data):
        super().__init__(**data)
        if self.rotation_ratings is None:
            self.rotation_ratings = {}
        if self.recent_form is None:
            self.recent_form = []


class MatchResponse(BaseModel):
    """Response schema for a single match listing."""
    id: UUID
    sport_id: UUID
    competition_id: UUID
    venue_id: UUID | None = None
    external_id: str | None = None
    home_team_id: UUID
    away_team_id: UUID
    status: str
    match_format: str | None = None
    scheduled_start: datetime
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    current_period: int | None = None
    home_score: int = 0
    away_score: int = 0
    home_sets_won: int = 0
    away_sets_won: int = 0
    winner_id: UUID | None = None
    match_data: dict[str, Any] = None
    metadata_: dict[str, Any] = None
    created_at: datetime
    updated_at: datetime

    # Volleyball-specific nested data
    volleyball_state: VolleyballMatchStateSchema | None = None
    volleyball_set_stats: list[VolleyballSetStatsSchema] | None = None
    volleyball_events: list[VolleyballMatchEventSchema] | None = None
    volleyball_ratings: VolleyballTeamRatingSchema | None = None

    model_config = ConfigDict(from_attributes=True)

    def __init__(self, **data):
        super().__init__(**data)
        if self.match_data is None:
            self.match_data = {}
        if self.metadata_ is None:
            self.metadata_ = {}


class MatchListResponse(BaseModel):
    """Response schema for a list of matches with pagination."""
    data: list[MatchResponse]
    pagination: dict[str, Any] = {}

    model_config = ConfigDict(from_attributes=True)


class MatchDetailResponse(BaseModel):
    """Detailed response schema for a single match."""
    id: UUID
    sport_id: UUID
    competition_id: UUID
    venue_id: UUID | None = None
    external_id: str | None = None
    home_team_id: UUID
    away_team_id: UUID
    status: str
    match_format: str | None = None
    scheduled_start: datetime
    actual_start: datetime | None = None
    actual_end: datetime | None = None
    current_period: int | None = None
    home_score: int = 0
    away_score: int = 0
    home_sets_won: int = 0
    away_sets_won: int = 0
    winner_id: UUID | None = None
    match_data: dict[str, Any] = None
    metadata_: dict[str, Any] = None
    created_at: datetime
    updated_at: datetime

    # Volleyball-specific nested data
    volleyball_state: VolleyballMatchStateSchema | None = None
    volleyball_set_stats: list[VolleyballSetStatsSchema] | None = None
    volleyball_events: list[VolleyballMatchEventSchema] | None = None
    volleyball_ratings: VolleyballTeamRatingSchema | None = None
    home_team: TeamSummary | None = None
    away_team: TeamSummary | None = None

    model_config = ConfigDict(from_attributes=True)

    def __init__(self, **data):
        super().__init__(**data)
        if self.match_data is None:
            self.match_data = {}
        if self.metadata_ is None:
            self.metadata_ = {}
