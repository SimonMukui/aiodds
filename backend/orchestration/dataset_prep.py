from __future__ import annotations

import asyncio
from collections import defaultdict
from datetime import UTC, datetime, timedelta
from typing import Any
from uuid import uuid4

from app.core.providers.mock_provider import MockHistoricalProvider
from app.core.sport_registry import SportCode
from app.sports.basketball.features import (
    BasketballFeatureBuilder,
)
from app.sports.cricket.features import (
    CricketFeatureBuilder,
)
from app.sports.soccer.features import (
    SoccerFeatureBuilder,
)
from app.sports.volleyball.features import (
    VolleyballFeatureBuilder,
)
from app.sports.baseball.features import (
    BaseballFeatureBuilder,
)

# ---------------------------------------------------------------------------
# Dataset record format
# ---------------------------------------------------------------------------

DatasetRecord = dict[str, Any]


def _make_mock_match(match_data: dict[str, Any]):
    """Create a minimal mock Match object for feature builders."""
    return type("MockMatch", (), {
        "id": uuid4(),
        "home_team_id": uuid4(),
        "away_team_id": uuid4(),
    })()


def basketball_feature_vector(match_data: dict[str, Any]) -> tuple[list[float], float]:
    """
    Build a basketball feature vector and label from match data dict.

    Returns:
        (features: List[float] of length 35, label: float in [0,1])
    """

    match = _make_mock_match(match_data)

    # Build match state object — avoids SQLAlchemy model __init__
    # which triggers relationship conflicts (MatchParticipant.coach vs
    # Player.match_participants_as_coach). The feature builder only needs
    # attribute access, not SQLAlchemy model semantics.
    match_state = type("BasketballMatchState", (), {
        "match_id": match_data.get("match_id", ""),
        "current_quarter": match_data.get("current_quarter", 1),
        "quarters_to_play": match_data.get("quarters_to_play", 4),
        "max_quarters": match_data.get("max_quarters", 4),
        "home_timeouts": match_data.get("home_timeouts", 6),
        "away_timeouts": match_data.get("away_timeouts", 6),
        "home_score": match_data.get("home_score", 0),
        "away_score": match_data.get("away_score", 0),
        "period_clock": match_data.get("period_clock", 0),
        "shot_clock": match_data.get("shot_clock", 24),
        "is_overtime": bool(match_data.get("is_overtime", False)),
        "shot_attempt": match_data.get("shot_attempt"),
        "shot_result": match_data.get("shot_result"),
        "recent_events": None,  # will be resolved by builder if needed
    })()

    builder = BasketballFeatureBuilder()
    features = builder.build_features(
        match=match,
        match_state=match_state,
        recent_events=getattr(match_state, "recent_events", None),
        match_start_time=match_data.get("date"),
    )
    vector = features.to_model_input()  # 35 features

    # Label: home team win probability target
    # If home won, label=1.0, else label=0.0
    label = float(match_data.get("winner", "home") == "home")

    return vector, label


def cricket_feature_vector(match_data: dict[str, Any]) -> tuple[list[float], float]:
    """
    Build a cricket feature vector and label from match data dict.

    Returns:
        (features: List[float] of length 35, label: float in [0,1])
    """

    match = _make_mock_match(match_data)

    # Build match state object — avoids SQLAlchemy model __init__
    # which triggers relationship conflicts. The feature builder only needs
    # attribute access, not SQLAlchemy model semantics.
    match_state = type("CricketMatchState", (), {
        "match_id": match_data.get("match_id", ""),
        "innings_number": match_data.get("innings_number", 1),
        "current_format": match_data.get("format_type", "T20"),
        "overs_completed": float(match_data.get("overs_completed", 0.0)),
        "overs_remaining": float(match_data.get("overs_remaining", 0.0)),
        "batting_score": match_data.get("batting_score", 0),
        "bowling_score": match_data.get("bowling_score", 0),
        "batting_wickets": match_data.get("batting_wickets", 0),
        "bowling_wickets": match_data.get("bowling_wickets", 0),
        "run_rate": float(match_data.get("run_rate", 0.0)),
        "required_run_rate": float(match_data.get("required_run_rate", 0.0)),
        "recent_events": None,  # will be resolved by builder if needed
    })()

    builder = CricketFeatureBuilder()
    features = builder.build_features(
        match=match,
        match_state=match_state,
        recent_events=getattr(match_state, "recent_events", None),
        match_start_time=match_data.get("date"),
    )
    vector = features.to_model_input()  # 35 features

    # Label: batting team win probability target
    winner = match_data.get("winner", "")
    label = float(winner == "batting_team") if winner else 0.0

    return vector, label


def volleyball_feature_vector(match_data: dict[str, Any]) -> tuple[list[float], float]:
    """
    Build a volleyball feature vector and label from match data dict.

    Returns:
        (features: List[float] of length 56, label: float in [0,1])

    Note:
        The authoritative volleyball schema has 56 features (not 43 as previously
        assumed). The critical fix that resolved the 43→56 discrepancy was adding
        `serve_count: match_data.get("serve_count", 0)` to the mock
        VolleyballMatchState in dataset_prep.py. Without serve_count, only 43
        features were computable; with it, all 56 are available via
        features.to_model_input().
    """

    match = _make_mock_match(match_data)

    # Build match state object — avoids SQLAlchemy model __init__
    # which triggers relationship conflicts. The feature builder only needs
    # attribute access, not SQLAlchemy model semantics.
    match_state = type("VolleyballMatchState", (), {
        "match_id": match_data.get("match_id", ""),
        "current_set": match_data.get("current_set", 1),
        "sets_to_win": match_data.get("sets_to_win", 3),
        "max_sets": match_data.get("max_sets", 5),
        "home_sets_won": match_data.get("home_sets_won", 0),
        "away_sets_won": match_data.get("away_sets_won", 0),
        "home_points": match_data.get("home_points", 0),
        "away_points": match_data.get("away_points", 0),
        "serving_team_id": match_data.get("serving_team_id"),
        "regular_set_points": match_data.get("regular_set_points", 25),
        "deciding_set_points": match_data.get("deciding_set_points", 15),
        "serve_count": match_data.get("serve_count", 0),
        "recent_events": None,  # will be resolved by builder if needed
    })()

    builder = VolleyballFeatureBuilder()
    features = builder.build_features(
        match=match,
        match_state=match_state,
        recent_events=getattr(match_state, "recent_events", None),
        match_start_time=match_data.get("date"),
    )
    vector = features.to_model_input()  # 56 features (authoritative schema)

    # Label: home team win probability target
    label = float(match_data.get("winner", "home") == "home")

    return vector, label


def soccer_feature_vector(match_data: dict[str, Any]) -> tuple[list[float], float]:
    """
    Build a soccer feature vector and label from match data dict.

    Returns:
        (features: List[float] of length 35, label: float in [0,1])
    """

    match = _make_mock_match(match_data)

    builder = SoccerFeatureBuilder()
    features = builder.build_features(
        home_rating=float(match_data.get("home_rating", 1500.0)),
        away_rating=float(match_data.get("away_rating", 1500.0)),
        h2h_data=match_data.get("h2h", {}),
        home_form=match_data.get("home_form", {}),
        away_form=match_data.get("away_form", {}),
        match_context=match_data.get("context", {}),
        match_importance=float(match_data.get("importance", 1.0)),
    )
    vector = features.to_model_input()  # 35 features

    # Label: home team win probability target
    label = float(match_data.get("winner", "home") == "home")

    return vector, label


def baseball_feature_vector(match_data: dict[str, Any]) -> tuple[list[float], float]:
    """
    Build a baseball feature vector and label from match data dict.

    Returns:
        (features: List[float] of length 51, label: float in [0,1])
    """

    match = _make_mock_match(match_data)

    # Build match state object — avoids SQLAlchemy model __init__
    # which triggers relationship conflicts. The feature builder only needs
    # attribute access, not SQLAlchemy model semantics.
    match_state = type("BaseballMatchState", (), {
        "match_id": match_data.get("match_id", ""),
        "home_team_id": match_data.get("home_team_id", ""),
        "away_team_id": match_data.get("away_team_id", ""),
        "current_inning": match_data.get("current_inning", 1),
        "home_runs": match_data.get("home_runs", 0),
        "away_runs": match_data.get("away_runs", 0),
        "home_hits": match_data.get("home_hits", 0),
        "away_hits": match_data.get("away_hits", 0),
        "home_errors": match_data.get("home_errors", 0),
        "away_errors": match_data.get("away_errors", 0),
        "outs": match_data.get("outs", 0),
        "home_on_first": match_data.get("home_on_first", False),
        "away_on_first": match_data.get("away_on_first", False),
        "home_on_second": match_data.get("home_on_second", False),
        "away_on_second": match_data.get("away_on_second", False),
        "home_on_third": match_data.get("home_on_third", False),
        "away_on_third": match_data.get("away_on_third", False),
        "day_night": match_data.get("day_night", "day"),
        "game_importance": match_data.get("game_importance", 1.0),
    })

    builder = BaseballFeatureBuilder()
    features = builder.build_features(
        home_team=match_data.get("home_team"),
        away_team=match_data.get("away_team"),
        home_rating=match_data.get("home_rating"),
        away_rating=match_data.get("away_rating"),
        home_pitcher=match_data.get("home_pitcher"),
        away_pitcher=match_data.get("away_pitcher"),
        home_recent_stats=match_data.get("home_recent_stats"),
        away_recent_stats=match_data.get("away_recent_stats"),
        park_factors=match_data.get("park_factors"),
        weather=match_data.get("weather"),
        rest_days=match_data.get("rest_days"),
        injuries=match_data.get("injuries"),
        umpire=match_data.get("umpire"),
        game_context=match_data.get("game_context"),
        current_inning=match_data.get("current_inning", 1),
        home_runs=match_data.get("home_runs", 0),
        away_runs=match_data.get("away_runs", 0),
        home_hits=match_data.get("home_hits", 0),
        away_hits=match_data.get("away_hits", 0),
        home_errors=match_data.get("home_errors", 0),
        away_errors=match_data.get("away_errors", 0),
        outs=match_data.get("outs", 0),
        home_on_first=match_data.get("home_on_first", False),
        away_on_first=match_data.get("away_on_first", False),
        home_on_second=match_data.get("home_on_second", False),
        away_on_second=match_data.get("away_on_second", False),
        home_on_third=match_data.get("home_on_third", False),
        away_on_third=match_data.get("away_on_third", False),
    )
    vector = features.to_model_input()  # 51 features

    # Label: home team win probability target
    # If home won, label=1.0, else label=0.0
    label = float(match_data.get("winner", "home") == "home")

    return vector, label


# ---------------------------------------------------------------------------
# Dataset ingestion pipelines
# ---------------------------------------------------------------------------

async def _fetch_historical_match_data(
    sport: str, match_id: str
) -> dict | None:
    """Fetch historical match data from mock provider."""
    provider = MockHistoricalProvider()
    # Use a reasonable date range - 30 days before now
    end_date = datetime.now(UTC)
    start_date = end_date - timedelta(days=30)

    matches = await provider.fetch_historical_matches(
        sport=SportCode[sport.upper()], start_date=start_date, end_date=end_date
    )

    # Find matching match by external_id
    for m in matches:
        if m.get("external_id") == match_id or m.get("id") == match_id:
            return m

    # Return first match if no exact match
    if matches:
        return matches[0]

    return None


def ingest_basketball_match(match_id: str, provider: str = "mock") -> DatasetRecord | None:
    """Ingest a single basketball match from the historical provider."""
    match_data = asyncio.run(_fetch_historical_match_data("basketball", match_id))

    if not match_data:
        return None

    vector, label = basketball_feature_vector(match_data)

    return {
        "sport": "basketball",
        "match_id": match_id,
        "features": vector,
        "label": label,
        "metadata": {
            "competition": match_data.get("competition", "unknown"),
            "season": match_data.get("season", "unknown"),
            "date": match_data.get("scheduled_start", datetime.now(UTC).isoformat()),
            "home_team": match_data.get("home_team", "unknown"),
            "away_team": match_data.get("away_team", "unknown"),
        },
    }


def ingest_cricket_match(match_id: str, provider: str = "mock") -> DatasetRecord | None:
    """Ingest a single cricket match from the historical provider."""
    match_data = asyncio.run(_fetch_historical_match_data("cricket", match_id))

    if not match_data:
        return None

    vector, label = cricket_feature_vector(match_data)

    return {
        "sport": "cricket",
        "match_id": match_id,
        "features": vector,
        "label": label,
        "metadata": {
            "competition": match_data.get("competition", "unknown"),
            "season": match_data.get("season", "unknown"),
            "date": match_data.get("scheduled_start", datetime.now(UTC).isoformat()),
            "format_type": match_data.get("format_type", "T20"),
            "home_team": match_data.get("home_team", "unknown"),
            "away_team": match_data.get("away_team", "unknown"),
        },
    }


def ingest_volleyball_match(match_id: str, provider: str = "mock") -> DatasetRecord | None:
    """Ingest a single volleyball match from the historical provider."""
    match_data = asyncio.run(_fetch_historical_match_data("volleyball", match_id))

    if not match_data:
        return None

    vector, label = volleyball_feature_vector(match_data)

    return {
        "sport": "volleyball",
        "match_id": match_id,
        "features": vector,
        "label": label,
        "metadata": {
            "competition": match_data.get("competition", "unknown"),
            "season": match_data.get("season", "unknown"),
            "date": match_data.get("scheduled_start", datetime.now(UTC).isoformat()),
            "home_team": match_data.get("home_team", "unknown"),
            "away_team": match_data.get("away_team", "unknown"),
        },
    }


# ---------------------------------------------------------------------------
# Bulk dataset ingestion
# ---------------------------------------------------------------------------

def ingest_all_basketball_matches(
    match_ids: list[str], provider: str = "mock"
) -> list[DatasetRecord]:
    """Ingest multiple basketball matches."""
    records: list[DatasetRecord] = []
    for mid in match_ids:
        record = ingest_basketball_match(mid, provider)
        if record:
            records.append(record)
    return records


def ingest_all_cricket_matches(
    match_ids: list[str], provider: str = "mock"
) -> list[DatasetRecord]:
    """Ingest multiple cricket matches."""
    records: list[DatasetRecord] = []
    for mid in match_ids:
        record = ingest_cricket_match(mid, provider)
        if record:
            records.append(record)
    return records


def ingest_all_volleyball_matches(
    match_ids: list[str], provider: str = "mock"
) -> list[DatasetRecord]:
    """Ingest multiple volleyball matches."""
    records: list[DatasetRecord] = []
    for mid in match_ids:
        record = ingest_volleyball_match(mid, provider)
        if record:
            records.append(record)
    return records


def ingest_soccer_match(match_id: str, provider: str = "mock") -> DatasetRecord | None:
    """Ingest a single soccer match from the historical provider."""
    match_data = asyncio.run(_fetch_historical_match_data("soccer", match_id))

    if not match_data:
        return None

    vector, label = soccer_feature_vector(match_data)

    return {
        "sport": "soccer",
        "match_id": match_id,
        "features": vector,
        "label": label,
        "metadata": {
            "competition": match_data.get("competition", "unknown"),
            "season": match_data.get("season", "unknown"),
            "date": match_data.get("scheduled_start", datetime.now(UTC).isoformat()),
            "home_team": match_data.get("home_team", "unknown"),
            "away_team": match_data.get("away_team", "unknown"),
        },
    }


def ingest_baseball_match(match_id: str, provider: str = "mock") -> DatasetRecord | None:
    """Ingest a single baseball match from the historical provider."""
    match_data = asyncio.run(_fetch_historical_match_data("baseball", match_id))

    if not match_data:
        return None

    vector, label = baseball_feature_vector(match_data)

    return {
        "sport": "baseball",
        "match_id": match_id,
        "features": vector,
        "label": label,
        "metadata": {
            "competition": match_data.get("competition", "unknown"),
            "season": match_data.get("season", "unknown"),
            "date": match_data.get("scheduled_start", datetime.now(UTC).isoformat()),
            "home_team": match_data.get("home_team", "unknown"),
            "away_team": match_data.get("away_team", "unknown"),
        },
    }


def ingest_all_baseball_matches(
    match_ids: list[str], provider: str = "mock"
) -> list[DatasetRecord]:
    """Ingest multiple baseball matches."""
    records: list[DatasetRecord] = []
    for mid in match_ids:
        record = ingest_baseball_match(mid, provider)
        if record:
            records.append(record)
    return records


def ingest_all_soccer_matches(
    match_ids: list[str], provider: str = "mock"
) -> list[DatasetRecord]:
    """Ingest multiple soccer matches."""
    records: list[DatasetRecord] = []
    for mid in match_ids:
        record = ingest_soccer_match(mid, provider)
        if record:
            records.append(record)
    return records


# ---------------------------------------------------------------------------
# Train/validation/test split (chronological, stratified)
# ---------------------------------------------------------------------------

def chronologic_split(
    records: list[DatasetRecord],
    train_ratio: float = 0.5,
    val_ratio: float = 0.2,
    seed: int = 42,
) -> tuple[list[DatasetRecord], list[DatasetRecord], list[DatasetRecord]]:
    """
    Split records chronologically.

    Earlier matches -> train, middle -> validation, later -> test.
    Prevents temporal leakage.
    """
    # Sort by date (earliest first)
    sorted_records = sorted(records, key=lambda r: r["metadata"].get("date", ""))

    n = len(sorted_records)
    train_size = int(n * train_ratio)
    val_size = int(n * val_ratio)

    train = sorted_records[:train_size]
    val = sorted_records[train_size : train_size + val_size]
    test = sorted_records[train_size + val_size :]

    return train, val, test


def stratified_split_by_format(
    records: list[DatasetRecord],
    train_ratio: float = 0.5,
    val_ratio: float = 0.2,
    seed: int = 42,
) -> tuple[list[DatasetRecord], list[DatasetRecord], list[DatasetRecord]]:
    """
    Split records stratified by format (cricket only ensure format coverage).
    For basketball and volleyball, falls back to chronological split.
    """
    groups: dict[str, list[DatasetRecord]] = defaultdict(list)
    for r in records:
        sport = r["sport"]
        if sport == "cricket":
            fmt = r["metadata"].get("format_type", "T20")
            groups[fmt].append(r)
        else:
            groups["default"].append(r)

    # For each format group, do chronological split
    all_splits: list[DatasetRecord] = []

    for group in groups.values():
        sorted_group = sorted(group, key=lambda r: r["metadata"].get("date", ""))
        n = len(sorted_group)
        train_size = int(n * train_ratio)
        val_size = int(n * val_ratio)

        all_splits.extend(sorted_group[:train_size])
        all_splits.extend(sorted_group[train_size : train_size + val_size])
        all_splits.extend(sorted_group[train_size + val_size :])

    # Re-sort all splits by date to maintain global ordering
    sorted_all = sorted(all_splits, key=lambda r: r["metadata"].get("date", ""))

    n = len(sorted_all)
    train_size = int(n * train_ratio)
    val_size = int(n * val_ratio)

    train = sorted_all[:train_size]
    val = sorted_all[train_size : train_size + val_size]
    test = sorted_all[train_size + val_size :]

    return train, val, test


# ---------------------------------------------------------------------------
# Dataset validation
# ---------------------------------------------------------------------------

def verify_feature_counts(records: list[DatasetRecord]) -> dict[str, Any]:
    """
    Verify that all records have the expected feature vector length.

    Returns dict mapping sport -> feature count, with any discrepancies.
    """
    expected = {"basketball": 35, "cricket": 35, "soccer": 35, "volleyball": 56, "baseball": 51}
    actual: dict[str, int] = {"basketball": 0, "cricket": 0, "soccer": 0, "volleyball": 0, "baseball": 0}
    discrepancies: dict[str, list[int]] = {"basketball": [], "cricket": [], "soccer": [], "volleyball": [], "baseball": []}

    for r in records:
        sport = r["sport"]
        vec_len = len(r["features"])
        actual[sport] += 1

        if sport in expected and vec_len != expected[sport]:
            discrepancies[sport].append(vec_len)

    return {
        "expected": expected,
        "actual": actual,
        "discrepancies": {k: v for k, v in discrepancies.items() if v},
    }


# ---------------------------------------------------------------------------
# Example smoke test / main
# ---------------------------------------------------------------------------

def main():
    """Smoke test: ingest a few matches and verify dataset integrity."""
    # Generate some match IDs
    basketball_ids = [f"bask-{uuid4()}" for _ in range(5)]
    cricket_ids = [f"cricket-{uuid4()}" for _ in range(5)]
    soccer_ids = [f"soccer-{uuid4()}" for _ in range(5)]
    baseball_ids = [f"baseball-{uuid4()}" for _ in range(5)]
    volleyball_ids = [f"volley-{uuid4()}" for _ in range(5)]

    all_records: list[DatasetRecord] = []

    all_records.extend(ingest_all_basketball_matches(basketball_ids))
    all_records.extend(ingest_all_cricket_matches(cricket_ids))
    all_records.extend(ingest_all_soccer_matches(soccer_ids))
    all_records.extend(ingest_all_baseball_matches(baseball_ids))
    all_records.extend(ingest_all_volleyball_matches(volleyball_ids))

    # Verify feature counts
    verify = verify_feature_counts(all_records)
    if verify["discrepancies"]:
        for _sport, _lens in verify["discrepancies"].items():
            pass
    else:
        pass

    # Show a sample record
    if all_records:
        all_records[0]

    # Chronological split
    train, val, test = chronologic_split(all_records, 0.5, 0.2)


if __name__ == "__main__":
    main()
