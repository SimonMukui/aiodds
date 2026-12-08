"""Celery application configuration for AIOdds background tasks."""
from celery import Celery

from app.core.config import settings

app = Celery(
    "aiodds",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
)

# Update Celery configuration from settings
app.conf.update(
    task_track_started=settings.celery_task_track_started,
    task_time_limit=settings.celery_task_time_limit,
)

# Autodiscover tasks from the workers package
app.autodiscover_tasks(["app.workers"])
