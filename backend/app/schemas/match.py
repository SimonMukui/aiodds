"""Pydantic schemas for matches API responses."""

from datetime import datetime
from typing import Optional, List, Dict, Any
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
    scheduled_start: Optional[datetime] = None
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    winner_id: Optional[UUID] = None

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
    serving_team_id: Optional[UUID] = None
    serve_count: int = 0
    home_rotation: Optional[int] = None
    away_rotation: Optional[int] = None
    is_tiebreak: bool = False
    set_status: Optional[str] = None
    home_set_scores: List[Any] = None
    away_set_scores: List[Any] = None
    home_timeouts: int = 0
    away_timeouts: int = 0
    technical_timeouts_taken: List[Any] = None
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
    rotation_stats: Dict[str, Any] = None
    winner: Optional[str] = None
    duration_seconds: Optional[int] = None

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
    team: Optional[str] = None
    player_name: Optional[str] = None
    details: Dict[str, Any] = None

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
    rotation_ratings: Dict[str, Any] = None
    recent_form: List[Any] = None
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
    venue_id: Optional[UUID] = None
    external_id: Optional[str] = None
    home_team_id: UUID
    away_team_id: UUID
    status: str
    match_format: Optional[str] = None
    scheduled_start: datetime
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    current_period: Optional[int] = None
    home_score: int = 0
    away_score: int = 0
    home_sets_won: int = 0
    away_sets_won: int = 0
    winner_id: Optional[UUID] = None
    match_data: Dict[str, Any] = None
    metadata_: Dict[str, Any] = None
    created_at: datetime
    updated_at: datetime

    # Volleyball-specific nested data
    volleyball_state: Optional[VolleyballMatchStateSchema] = None
    volleyball_set_stats: Optional[List[VolleyballSetStatsSchema]] = None
    volleyball_events: Optional[List[VolleyballMatchEventSchema]] = None
    volleyball_ratings: Optional[VolleyballTeamRatingSchema] = None

    model_config = ConfigDict(from_attributes=True)

    def __init__(self, **data):
        super().__init__(**data)
        if self.match_data is None:
            self.match_data = {}
        if self.metadata_ is None:
            self.metadata_ = {}


class MatchListResponse(BaseModel):
    """Response schema for a list of matches with pagination."""
    data: List[MatchResponse]
    pagination: Dict[str, Any] = {}

    model_config = ConfigDict(from_attributes=True)


class MatchDetailResponse(BaseModel):
    """Detailed response schema for a single match."""
    id: UUID
    sport_id: UUID
    competition_id: UUID
    venue_id: Optional[UUID] = None
    external_id: Optional[str] = None
    home_team_id: UUID
    away_team_id: UUID
    status: str
    match_format: Optional[str] = None
    scheduled_start: datetime
    actual_start: Optional[datetime] = None
    actual_end: Optional[datetime] = None
    current_period: Optional[int] = None
    home_score: int = 0
    away_score: int = 0
    home_sets_won: int = 0
    away_sets_won: int = 0
    winner_id: Optional[UUID] = None
    match_data: Dict[str, Any] = None
    metadata_: Dict[str, Any] = None
    created_at: datetime
    updated_at: datetime

    # Volleyball-specific nested data
    volleyball_state: Optional[VolleyballMatchStateSchema] = None
    volleyball_set_stats: Optional[List[VolleyballSetStatsSchema]] = None
    volleyball_events: Optional[List[VolleyballMatchEventSchema]] = None
    volleyball_ratings: Optional[VolleyballTeamRatingSchema] = None
    home_team: Optional[TeamSummary] = None
    away_team: Optional[TeamSummary] = None

    model_config = ConfigDict(from_attributes=True)

    def __init__(self, **data):
        super().__init__(**data)
        if self.match_data is None:
            self.match_data = {}
        if self.metadata_ is None:
            self.metadata_ = {}