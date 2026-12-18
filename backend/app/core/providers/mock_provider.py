"""Mock provider for testing and development - sport-specific implementations."""

from app.core.providers import HistoricalProvider, LiveProvider, OddsProvider, SportProvider
from app.core.providers.volleyball_provider import VolleyballProvider, create_volleyball_provider
from app.core.providers.basketball_provider import BasketballProvider, create_basketball_provider
from app.core.providers.cricket_provider import CricketProvider, create_cricket_provider
from app.core.sport_registry import SportCode, SportConfig
from typing import List, Dict, Optional, AsyncGenerator
from datetime import datetime, timedelta
import asyncio
import random
import uuid


class MockHistoricalProvider(HistoricalProvider):
    """Mock provider for historical data - supports all 3 sports."""

    @property
    def provider_name(self) -> str:
        return "mock_historical"

    @property
    def supported_sports(self) -> set:
        return {SportCode.VOLLEYBALL, SportCode.BASKETBALL, SportCode.CRICKET}

    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> List[Dict]:
        """Generate mock upcoming matches for the specified sport."""
        matches = []
        config_map = {
            SportCode.VOLLEYBALL: {"prefix": "volley", "teams_range": (0, 26)},
            SportCode.BASKETBALL: {"prefix": "bball", "teams_range": (0, 26)},
            SportCode.CRICKET: {"prefix": "cricket", "teams_range": (0, 26)},
        }
        config = config_map.get(sport, {"prefix": "mock", "teams_range": (0, 26)})

        for i in range(random.randint(5, 15)):
            start_time = datetime.utcnow() + timedelta(hours=random.randint(1, days_ahead * 24))
            matches.append({
                "external_id": f"{config['prefix']}_{sport.value}_{i}",
                "sport": sport.value,
                "home_team": f"Team {chr(65 + random.randint(0, 10))}",
                "away_team": f"Team {chr(65 + random.randint(0, 10))}",
                "competition": f"{sport.value.title()} League",
                "scheduled_start": start_time.isoformat(),
                "venue": "Main Arena",
            })
        return matches

    async def fetch_live_matches(self, sport: SportCode) -> List[Dict]:
        """Generate mock live matches for the specified sport."""
        matches = []
        config_map = {
            SportCode.VOLLEYBALL: {"prefix": "live_volley"},
            SportCode.BASKETBALL: {"prefix": "live_bball"},
            SportCode.CRICKET: {"prefix": "live_cricket"},
        }
        config = config_map.get(sport, {"prefix": "mock"})

        for i in range(random.randint(0, 5)):
            matches.append({
                "external_id": f"{config['prefix']}_{i}",
                "sport": sport.value,
                "home_team": f"Team {chr(65 + i)}",
                "away_team": f"Team {chr(65 + i + 1)}",
                "competition": f"{sport.value.title()} League",
                "status": "live",
                "current_period": random.randint(1, 5) if sport == SportCode.VOLLEYBALL else random.randint(1, 4) if sport == SportCode.BASKETBALL else random.randint(1, 3),
                "home_score": random.randint(0, 25) if sport == SportCode.VOLLEYBALL else random.randint(0, 120) if sport == SportCode.BASKETBALL else random.randint(0, 300),
                "away_score": random.randint(0, 25) if sport == SportCode.VOLLEYBALL else random.randint(0, 120) if sport == SportCode.BASKETBALL else random.randint(0, 300),
            })
        return matches

    async def fetch_match_details(self, sport: SportCode, match_id: str) -> Optional[Dict]:
        """Return mock match details for the specified sport."""
        return {
            "id": match_id,
            "external_id": match_id,
            "sport": sport.value,
            "status": random.choice(["scheduled", "live", "finished"]),
            "home_team": {"name": "Home Team", "id": "1"},
            "away_team": {"name": "Away Team", "id": "2"},
            "competition": {"name": f"{sport.value.title()} League"},
            "venue": {"name": "Main Arena"},
        }

    async def fetch_odds(self, sport: SportCode, match_id: str) -> List[Dict]:
        """Generate mock odds for the specified sport."""
        return [
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "home",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "away",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
        ]

    async def fetch_historical_matches(
        self, sport: SportCode, start_date: datetime, end_date: datetime
    ) -> List[Dict]:
        """Generate mock historical matches for the specified sport."""
        matches = []
        days = (end_date - start_date).days
        for i in range(min(days * 2, 50)):
            match_date = start_date + timedelta(days=random.randint(0, days))
            matches.append({
                "external_id": f"mock_hist_{sport.value}_{i}",
                "sport": sport.value,
                "home_team": f"Team {chr(65 + random.randint(0, 10))}",
                "away_team": f"Team {chr(65 + random.randint(0, 10))}",
                "competition": f"{sport.value.title()} League",
                "scheduled_start": match_date.isoformat(),
                "status": "finished",
                "home_score": random.randint(0, 100),
                "away_score": random.randint(0, 100),
                "winner": random.choice(["home", "away"]),
            })
        return matches

    async def fetch_match_events(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock match events for the specified sport."""
        events = []
        config_map = {
            SportCode.VOLLEYBALL: ["serve", "attack", "block", "dig", "set", "reception", "point_won", "rotation", "timeout", "substitution", "challenge"],
            SportCode.BASKETBALL: ["shot", "rebound", "assist", "turnover", "foul", "timeout", "substitution", "free_throw", "three_pointer"],
            SportCode.CRICKET: ["ball", "run", "wicket", "boundary", "wide", "no_ball", "bye", "leg_bye", "over_complete", "innings_break", "powerplay"],
        }
        event_types = config_map.get(sport, ["event"])

        # Generate realistic number of events per sport
        if sport == SportCode.VOLLEYBALL:
            total_events = random.randint(30, 80)
        elif sport == SportCode.BASKETBALL:
            total_events = random.randint(80, 200)
        else:
            total_events = random.randint(50, 150)

        for i in range(total_events):
            events.append({
                "match_id": match_id,
                "event_type": random.choice(event_types),
                "period": random.randint(1, 5) if sport == SportCode.VOLLEYBALL else random.randint(1, 4) if sport == SportCode.BASKETBALL else random.randint(1, 3),
                "timestamp_seconds": i * 30,
                "team": random.choice(["home", "away"]),
                "player": f"Player {random.randint(1, 12)}",
                "details": {},
            })
        return events

    async def fetch_player_stats(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock player stats for the specified sport."""
        stats = []
        for i in range(12):
            stats.append({
                "match_id": match_id,
                "player_id": f"player_{i}",
                "team": "home" if i < 6 else "away",
                "minutes_played": random.randint(0, 48),
                "points": random.randint(0, 30),
                "assists": random.randint(0, 10),
                "rebounds": random.randint(0, 15),
            })
        return stats


class MockLiveProvider(LiveProvider):
    """Mock provider for live data - supports all 3 sports."""

    @property
    def provider_name(self) -> str:
        return "mock_live"

    @property
    def supported_sports(self) -> set:
        return {SportCode.VOLLEYBALL, SportCode.BASKETBALL, SportCode.CRICKET}

    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> List[Dict]:
        """Mock upcoming matches - live provider returns empty."""
        return []

    async def fetch_live_matches(self, sport: SportCode) -> List[Dict]:
        """Generate mock live matches for the specified sport."""
        matches = []
        config_map = {
            SportCode.VOLLEYBALL: {"prefix": "live_volley"},
            SportCode.BASKETBALL: {"prefix": "live_bball"},
            SportCode.CRICKET: {"prefix": "live_cricket"},
        }
        config = config_map.get(sport, {"prefix": "mock"})

        for i in range(random.randint(0, 5)):
            matches.append({
                "external_id": f"{config['prefix']}_{i}",
                "sport": sport.value,
                "home_team": f"Team {chr(65 + i)}",
                "away_team": f"Team {chr(65 + i + 1)}",
                "competition": f"{sport.value.title()} League",
                "status": "live",
                "current_period": random.randint(1, 5) if sport == SportCode.VOLLEYBALL else random.randint(1, 4) if sport == SportCode.BASKETBALL else random.randint(1, 3),
                "home_score": random.randint(0, 25) if sport == SportCode.VOLLEYBALL else random.randint(0, 120) if sport == SportCode.BASKETBALL else random.randint(0, 300),
                "away_score": random.randint(0, 25) if sport == SportCode.VOLLEYBALL else random.randint(0, 120) if sport == SportCode.BASKETBALL else random.randint(0, 300),
            })
        return matches

    async def subscribe_live_updates(
        self, sport: SportCode, match_ids: List[str]
    ) -> AsyncGenerator[Dict, None]:
        """Subscribe to live match updates."""
        for match_id in match_ids:
            for i in range(100):
                await asyncio.sleep(0.1)  # Faster for testing
                yield {
                    "match_id": match_id,
                    "type": "score_update",
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": {
                        "home_score": random.randint(0, 25) if sport == SportCode.VOLLEYBALL else random.randint(0, 120) if sport == SportCode.BASKETBALL else random.randint(0, 300),
                        "away_score": random.randint(0, 25) if sport == SportCode.VOLLEYBALL else random.randint(0, 120) if sport == SportCode.BASKETBALL else random.randint(0, 300),
                        "period": random.randint(1, 5) if sport == SportCode.VOLLEYBALL else random.randint(1, 4) if sport == SportCode.BASKETBALL else random.randint(1, 3),
                    }
                }

    async def fetch_live_odds(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Fetch current live odds for the specified sport."""
        return [
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "home",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
        ]

    # Implement abstract methods from SportProvider parent
    async def fetch_match_details(
        self, sport: SportCode, match_id: str
    ) -> Optional[Dict]:
        """Return mock match details for the specified sport."""
        return {
            "id": match_id,
            "external_id": match_id,
            "sport": sport.value,
            "status": random.choice(["scheduled", "live", "finished"]),
            "home_team": {"name": "Home Team", "id": "1"},
            "away_team": {"name": "Away Team", "id": "2"},
            "competition": {"name": f"{sport.value.title()} League"},
            "venue": {"name": "Main Arena"},
        }

    async def fetch_odds(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock odds for the specified sport."""
        return [
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "home",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "away",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
        ]

    # Implement abstract methods from HistoricalProvider parent
    async def fetch_historical_matches(
        self, sport: SportCode, start_date: datetime, end_date: datetime
    ) -> List[Dict]:
        """Generate mock historical matches."""
        matches = []
        days = (end_date - start_date).days
        for i in range(min(days * 2, 50)):
            match_date = start_date + timedelta(days=random.randint(0, days))
            matches.append({
                "external_id": f"mock_hist_{sport.value}_{i}",
                "sport": sport.value,
                "home_team": f"Team {chr(65 + random.randint(0, 10))}",
                "away_team": f"Team {chr(65 + random.randint(0, 10))}",
                "competition": f"{sport.value.title()} League",
                "scheduled_start": match_date.isoformat(),
                "status": "finished",
                "home_score": random.randint(0, 100),
                "away_score": random.randint(0, 100),
                "winner": random.choice(["home", "away"]),
            })
        return matches

    async def fetch_match_events(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock match events."""
        events = []
        config_map = {
            SportCode.VOLLEYBALL: ["serve", "attack", "block", "dig", "set", "reception", "point_won", "rotation", "timeout", "substitution", "challenge"],
            SportCode.BASKETBALL: ["shot", "rebound", "assist", "turnover", "foul", "timeout", "substitution", "free_throw", "three_pointer"],
            SportCode.CRICKET: ["ball", "run", "wicket", "boundary", "wide", "no_ball", "bye", "leg_bye", "over_complete", "innings_break", "powerplay"],
        }
        event_types = config_map.get(sport, ["event"])

        if sport == SportCode.VOLLEYBALL:
            total_events = random.randint(30, 80)
        elif sport == SportCode.BASKETBALL:
            total_events = random.randint(80, 200)
        else:
            total_events = random.randint(50, 150)

        for i in range(total_events):
            events.append({
                "match_id": match_id,
                "event_type": random.choice(event_types),
                "period": random.randint(1, 5) if sport == SportCode.VOLLEYBALL else random.randint(1, 4) if sport == SportCode.BASKETBALL else random.randint(1, 3),
                "timestamp_seconds": i * 30,
                "team": random.choice(["home", "away"]),
                "player": f"Player {random.randint(1, 12)}",
                "details": {},
            })
        return events

    async def fetch_player_stats(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock player stats."""
        stats = []
        for i in range(12):
            stats.append({
                "match_id": match_id,
                "player_id": f"player_{i}",
                "team": "home" if i < 6 else "away",
                "minutes_played": random.randint(0, 48),
                "points": random.randint(0, 30),
                "assists": random.randint(0, 10),
                "rebounds": random.randint(0, 15),
            })
        return stats

    # Implement abstract methods from OddsProvider parent
    async def fetch_pre_match_odds(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock pre-match odds."""
        return [
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "home",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "away",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
        ]

    async def fetch_odds_history(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock odds history."""
        history = []
        for i in range(50):
            timestamp = datetime.utcnow() - timedelta(minutes=50 - i)
            history.append({
                "match_id": match_id,
                "bookmaker": "Pinnacle",
                "market_type": "match_winner",
                "selection": "home",
                "odds": round(2.0 + random.uniform(-0.3, 0.3), 2),
                "timestamp": timestamp.isoformat(),
            })
        return history

    async def get_best_odds(
        self, sport: SportCode, match_id: str, market: str, selection: str
    ) -> Optional[Dict]:
        """Get best odds across bookmakers."""
        all_odds = await self.fetch_odds(sport, match_id)
        relevant = [o for o in all_odds if o["market_type"] == market and o["selection"] == selection]
        if not relevant:
            return None
        return max(relevant, key=lambda x: x["odds"])


class MockOddsProvider(OddsProvider):
    """Mock provider for odds data - supports all 3 sports."""

    @property
    def provider_name(self) -> str:
        return "mock_odds"

    @property
    def supported_sports(self) -> set:
        return {SportCode.VOLLEYBALL, SportCode.BASKETBALL, SportCode.CRICKET}

    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> List[Dict]:
        """Mock upcoming matches - odds provider returns empty."""
        return []

    async def fetch_live_matches(self, sport: SportCode) -> List[Dict]:
        """Mock live matches - odds provider returns empty."""
        return []

    async def fetch_match_details(self, sport: SportCode, match_id: str) -> Optional[Dict]:
        """Mock match details - odds provider returns None."""
        return None

    async def fetch_odds(self, sport: SportCode, match_id: str) -> List[Dict]:
        """Generate mock odds from multiple bookmakers for the specified sport."""
        bookmakers = ["Bet365", "Pinnacle", "Betfair", "William Hill", "1xBet"]
        markets = ["match_winner", "total_points", "handicap"]
        selections = {
            "match_winner": ["home", "away"],
            "total_points": ["over", "under"],
            "handicap": ["home", "away"],
        }

        odds = []
        for bookmaker in bookmakers:
            for market in markets:
                for selection in selections[market]:
                    base_odds = random.uniform(1.5, 3.5)
                    variation = random.uniform(-0.1, 0.1)
                    odds.append({
                        "match_id": match_id,
                        "bookmaker": bookmaker,
                        "market_type": market,
                        "selection": selection,
                        "odds": round(base_odds + variation, 2),
                        "timestamp": datetime.utcnow().isoformat(),
                    })
        return odds

    async def fetch_historical_matches(
        self, sport: SportCode, start_date: datetime, end_date: datetime
    ) -> List[Dict]:
        """Generate mock historical matches."""
        matches = []
        days = (end_date - start_date).days
        for i in range(min(days * 2, 50)):
            match_date = start_date + timedelta(days=random.randint(0, days))
            matches.append({
                "external_id": f"mock_hist_{sport.value}_{i}",
                "sport": sport.value,
                "home_team": f"Team {chr(65 + random.randint(0, 10))}",
                "away_team": f"Team {chr(65 + random.randint(0, 10))}",
                "competition": f"{sport.value.title()} League",
                "scheduled_start": match_date.isoformat(),
                "status": "finished",
                "home_score": random.randint(0, 100),
                "away_score": random.randint(0, 100),
                "winner": random.choice(["home", "away"]),
            })
        return matches

    async def fetch_pre_match_odds(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock pre-match odds."""
        return [
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "home",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
            {
                "match_id": match_id,
                "bookmaker": "MockBook",
                "market_type": "match_winner",
                "selection": "away",
                "odds": round(random.uniform(1.5, 3.0), 2),
                "timestamp": datetime.utcnow().isoformat(),
            },
        ]

    async def fetch_odds_history(
        self, sport: SportCode, match_id: str
    ) -> List[Dict]:
        """Generate mock odds history for the specified sport."""
        history = []
        for i in range(50):
            timestamp = datetime.utcnow() - timedelta(minutes=50 - i)
            history.append({
                "match_id": match_id,
                "bookmaker": "Pinnacle",
                "market_type": "match_winner",
                "selection": "home",
                "odds": round(2.0 + random.uniform(-0.3, 0.3), 2),
                "timestamp": timestamp.isoformat(),
            })
        return history

    async def get_best_odds(
        self, sport: SportCode, match_id: str, market: str, selection: str
    ) -> Optional[Dict]:
        """Get best odds across bookmakers for the specified sport."""
        all_odds = await self.fetch_odds(sport, match_id)
        relevant = [o for o in all_odds if o["market_type"] == market and o["selection"] == selection]
        if not relevant:
            return None
        return max(relevant, key=lambda x: x["odds"])


def register_mock_providers():
    """Register all mock providers with the provider manager and sport-specific mappings."""
    from app.core.providers import provider_manager
    from app.core.providers.unified_provider import unified_provider_manager

    historical = MockHistoricalProvider()
    live = MockLiveProvider()
    odds = MockOddsProvider()

    # Register with global provider manager
    provider_manager.register(historical, priority=10)
    provider_manager.register(live, priority=20)
    provider_manager.register(odds, priority=10)

    # Register with unified sport-specific manager
    unified_provider_manager.register_volleyball_provider(historical)
    unified_provider_manager.register_volleyball_provider(live)
    unified_provider_manager.register_volleyball_provider(odds)

    unified_provider_manager.register_basketball_provider(historical)
    unified_provider_manager.register_basketball_provider(live)
    unified_provider_manager.register_basketball_provider(odds)

    unified_provider_manager.register_cricket_provider(historical)
    unified_provider_manager.register_cricket_provider(live)
    unified_provider_manager.register_cricket_provider(odds)

    return historical, live, odds