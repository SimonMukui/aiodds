"""Mock provider for testing and development."""
from app.core.providers import HistoricalProvider, LiveProvider, OddsProvider, ProviderManager
from app.core.sport_registry import SportCode, SportConfig
from typing import List, Dict, Optional, AsyncGenerator
from datetime import datetime, timedelta
import asyncio
import random
import uuid


class MockHistoricalProvider(HistoricalProvider):
    """Mock provider for historical data."""

    @property
    def provider_name(self) -> str:
        return "mock_historical"

    @property
    def supported_sports(self) -> set:
        return {SportCode.VOLLEYBALL, SportCode.BASKETBALL, SportCode.CRICKET}

    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> List[Dict]:
        """Generate mock upcoming matches."""
        matches = []
        for i in range(random.randint(5, 15)):
            start_time = datetime.utcnow() + timedelta(hours=random.randint(1, days_ahead * 24))
            matches.append({
                "external_id": f"mock_{sport.value}_{i}",
                "sport": sport.value,
                "home_team": f"Team {chr(65 + i)}",
                "away_team": f"Team {chr(65 + i + 1)}",
                "competition": f"{sport.value.title()} League",
                "scheduled_start": start_time.isoformat(),
                "venue": "Main Arena",
            })
        return matches

    async def fetch_live_matches(self, sport: SportCode) -> List[Dict]:
        """Generate mock live matches."""
        matches = []
        for i in range(random.randint(0, 5)):
            matches.append({
                "external_id": f"mock_live_{sport.value}_{i}",
                "sport": sport.value,
                "home_team": f"Team {chr(65 + i)}",
                "away_team": f"Team {chr(65 + i + 1)}",
                "competition": f"{sport.value.title()} League",
                "status": "live",
                "current_period": random.randint(1, 5),
                "home_score": random.randint(0, 25),
                "away_score": random.randint(0, 25),
            })
        return matches

    async def fetch_match_details(self, sport: SportCode, match_id: str) -> Optional[Dict]:
        """Return mock match details."""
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
        """Generate mock odds."""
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

    async def fetch_match_events(self, sport: SportCode, match_id: str) -> List[Dict]:
        """Generate mock match events."""
        events = []
        config = SportConfig
        if sport == SportCode.VOLLEYBALL:
            event_types = ["serve", "attack", "block", "dig", "set", "point_won", "rotation"]
        elif sport == SportCode.BASKETBALL:
            event_types = ["shot", "rebound", "assist", "turnover", "foul", "free_throw"]
        else:
            event_types = ["ball", "run", "wicket", "boundary", "over_complete"]

        for i in range(random.randint(50, 200)):
            events.append({
                "match_id": match_id,
                "event_type": random.choice(event_types),
                "period": random.randint(1, 5),
                "timestamp_seconds": i * 30,
                "team": random.choice(["home", "away"]),
                "player": f"Player {random.randint(1, 12)}",
                "details": {},
            })
        return events

    async def fetch_player_stats(self, sport: SportCode, match_id: str) -> List[Dict]:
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


class MockLiveProvider(LiveProvider):
    """Mock provider for live data."""

    @property
    def provider_name(self) -> str:
        return "mock_live"

    @property
    def supported_sports(self) -> set:
        return {SportCode.VOLLEYBALL, SportCode.BASKETBALL, SportCode.CRICKET}

    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> List[Dict]:
        return []

    async def fetch_live_matches(self, sport: SportCode) -> List[Dict]:
        return []

    async def fetch_match_details(self, sport: SportCode, match_id: str) -> Optional[Dict]:
        return None

    async def fetch_odds(self, sport: SportCode, match_id: str) -> List[Dict]:
        return []

    async def subscribe_live_updates(
        self, sport: SportCode, match_ids: List[str]
    ) -> AsyncGenerator[Dict, None]:
        """Simulate live updates."""
        for match_id in match_ids:
            for i in range(100):
                await asyncio.sleep(1)  # 1 second between updates
                yield {
                    "match_id": match_id,
                    "type": "score_update",
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": {
                        "home_score": random.randint(0, 25),
                        "away_score": random.randint(0, 25),
                        "period": random.randint(1, 5),
                    }
                }

    async def fetch_live_odds(self, sport: SportCode, match_id: str) -> List[Dict]:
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


class MockOddsProvider(OddsProvider):
    """Mock provider for odds data."""

    @property
    def provider_name(self) -> str:
        return "mock_odds"

    @property
    def supported_sports(self) -> set:
        return {SportCode.VOLLEYBALL, SportCode.BASKETBALL, SportCode.CRICKET}

    async def fetch_upcoming_matches(self, sport: SportCode, days_ahead: int = 7) -> List[Dict]:
        return []

    async def fetch_live_matches(self, sport: SportCode) -> List[Dict]:
        return []

    async def fetch_match_details(self, sport: SportCode, match_id: str) -> Optional[Dict]:
        return None

    async def fetch_odds(self, sport: SportCode, match_id: str) -> List[Dict]:
        return []

    async def fetch_pre_match_odds(self, sport: SportCode, match_id: str) -> List[Dict]:
        """Generate mock pre-match odds from multiple bookmakers."""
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
                    # Add bookmaker-specific variation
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

    async def fetch_odds_history(self, sport: SportCode, match_id: str) -> List[Dict]:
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
        all_odds = await self.fetch_pre_match_odds(sport, match_id)
        relevant = [o for o in all_odds if o["market_type"] == market and o["selection"] == selection]
        if not relevant:
            return None
        return max(relevant, key=lambda x: x["odds"])


def register_mock_providers():
    """Register all mock providers with the provider manager."""
    from app.core.providers import provider_manager

    historical = MockHistoricalProvider()
    live = MockLiveProvider()
    odds = MockOddsProvider()

    provider_manager.register(historical, priority=10)
    provider_manager.register(live, priority=20)
    provider_manager.register(odds, priority=10)

    return historical, live, odds