"""Celery tasks for AIOdds background processing."""
from .celery import app


@app.task(bind=True, default_retry_delay=60, max_retries=3)
def process_odds_update(self, sport: str = "football", event_id: str = None):
    """Process odds update from external providers."""
    # Task implementation will be added as needed
    pass

@app.task(bind=True, default_retry_delay=60, max_retries=3)
def send_alert_notifications(self, alert_id: int = None):
    """Send alert notifications to subscribed users."""
    # Task implementation will be added as needed
    pass
