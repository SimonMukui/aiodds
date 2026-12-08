"""WebSocket endpoints for real-time live match updates."""
import json
import logging
from typing import Dict, Set
from uuid import UUID

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_async_session as get_db
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()


class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""

    def __init__(self):
        # match_id -> set of websockets
        self.match_connections: Dict[str, Set[WebSocket]] = {}
        # websocket -> set of match_ids subscribed
        self.client_subscriptions: Dict[WebSocket, Set[str]] = {}
        # Global connections for broadcast (e.g., new opportunities, alerts)
        self.global_connections: Set[WebSocket] = {}

    async def connect(self, websocket: WebSocket, match_id: str | None = None):
        """Accept a new WebSocket connection."""
        await websocket.accept()

        if match_id:
            if match_id not in self.match_connections:
                self.match_connections[match_id] = set()
            self.match_connections[match_id].add(websocket)

            if websocket not in self.client_subscriptions:
                self.client_subscriptions[websocket] = set()
            self.client_subscriptions[websocket].add(match_id)
        else:
            self.global_connections.add(websocket)

        logger.info(f"Client connected. Match: {match_id}, Global: {match_id is None}")

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        # Remove from match subscriptions
        if websocket in self.client_subscriptions:
            for match_id in self.client_subscriptions[websocket]:
                if match_id in self.match_connections:
                    self.match_connections[match_id].discard(websocket)
                    if not self.match_connections[match_id]:
                        del self.match_connections[match_id]
            del self.client_subscriptions[websocket]

        # Remove from global connections
        self.global_connections.discard(websocket)

        logger.info("Client disconnected")

    async def send_personal_message(self, message: dict, websocket: WebSocket):
        """Send a message to a specific client."""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Error sending personal message: {e}")

    async def broadcast_to_match(self, match_id: str, message: dict):
        """Broadcast a message to all clients subscribed to a match."""
        if match_id not in self.match_connections:
            return

        disconnected = set()
        for websocket in self.match_connections[match_id]:
            try:
                await websocket.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error broadcasting to match {match_id}: {e}")
                disconnected.add(websocket)

        # Clean up disconnected clients
        for ws in disconnected:
            self.disconnect(ws)

    async def broadcast_global(self, message: dict):
        """Broadcast a message to all global connections."""
        disconnected = set()
        for websocket in self.global_connections:
            try:
                await websocket.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Error broadcasting global: {e}")
                disconnected.add(websocket)

        for ws in disconnected:
            self.disconnect(ws)

    async def subscribe_to_match(self, websocket: WebSocket, match_id: str):
        """Subscribe an existing connection to a match."""
        if match_id not in self.match_connections:
            self.match_connections[match_id] = set()
        self.match_connections[match_id].add(websocket)

        if websocket not in self.client_subscriptions:
            self.client_subscriptions[websocket] = set()
        self.client_subscriptions[websocket].add(match_id)

        logger.info(f"Client subscribed to match {match_id}")

    async def unsubscribe_from_match(self, websocket: WebSocket, match_id: str):
        """Unsubscribe a connection from a match."""
        if match_id in self.match_connections:
            self.match_connections[match_id].discard(websocket)
            if not self.match_connections[match_id]:
                del self.match_connections[match_id]

        if websocket in self.client_subscriptions:
            self.client_subscriptions[websocket].discard(match_id)

        logger.info(f"Client unsubscribed from match {match_id}")


# Global connection manager
manager = ConnectionManager()


@router.websocket("/ws/matches/{match_id}")
async def match_websocket(
    websocket: WebSocket,
    match_id: str,
    token: str = Query(None, description="Optional auth token"),
    db: AsyncSession = Depends(get_db),
):
    """WebSocket endpoint for real-time match updates."""
    await manager.connect(websocket, match_id)

    try:
        # Send initial connection confirmation
        await manager.send_personal_message(
            {"type": "connected", "match_id": match_id, "message": "Connected to match updates"},
            websocket
        )

        # Keep connection alive and handle incoming messages
        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                await handle_client_message(websocket, match_id, message)
            except json.JSONDecodeError:
                await manager.send_personal_message(
                    {"type": "error", "message": "Invalid JSON format"},
                    websocket
                )
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error for match {match_id}: {e}")
        manager.disconnect(websocket)


@router.websocket("/ws/global")
async def global_websocket(
    websocket: WebSocket,
    token: str = Query(None, description="Optional auth token"),
):
    """WebSocket endpoint for global updates (opportunities, alerts, etc.)."""
    await manager.connect(websocket)

    try:
        await manager.send_personal_message(
            {"type": "connected", "scope": "global", "message": "Connected to global updates"},
            websocket
        )

        while True:
            data = await websocket.receive_text()
            try:
                message = json.loads(data)
                await handle_global_message(websocket, message)
            except json.JSONDecodeError:
                await manager.send_personal_message(
                    {"type": "error", "message": "Invalid JSON format"},
                    websocket
                )
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"Global WebSocket error: {e}")
        manager.disconnect(websocket)


async def handle_client_message(websocket: WebSocket, match_id: str, message: dict):
    """Handle incoming messages from match-specific clients."""
    msg_type = message.get("type")

    if msg_type == "subscribe":
        # Subscribe to additional matches
        additional_matches = message.get("matches", [])
        for m_id in additional_matches:
            await manager.subscribe_to_match(websocket, m_id)
        await manager.send_personal_message(
            {"type": "subscribed", "matches": additional_matches},
            websocket
        )

    elif msg_type == "unsubscribe":
        # Unsubscribe from matches
        remove_matches = message.get("matches", [])
        for m_id in remove_matches:
            await manager.unsubscribe_from_match(websocket, m_id)
        await manager.send_personal_message(
            {"type": "unsubscribed", "matches": remove_matches},
            websocket
        )

    elif msg_type == "ping":
        await manager.send_personal_message({"type": "pong"}, websocket)

    else:
        await manager.send_personal_message(
            {"type": "error", "message": f"Unknown message type: {msg_type}"},
            websocket
        )


async def handle_global_message(websocket: WebSocket, message: dict):
    """Handle incoming messages from global clients."""
    msg_type = message.get("type")

    if msg_type == "ping":
        await manager.send_personal_message({"type": "pong"}, websocket)

    elif msg_type == "subscribe_opportunities":
        # Could filter by sport, classification, etc.
        await manager.send_personal_message(
            {"type": "subscribed", "channel": "opportunities", "filters": message.get("filters", {})},
            websocket
        )

    elif msg_type == "subscribe_alerts":
        await manager.send_personal_message(
            {"type": "subscribed", "channel": "alerts", "filters": message.get("filters", {})},
            websocket
        )

    else:
        await manager.send_personal_message(
            {"type": "error", "message": f"Unknown message type: {msg_type}"},
            websocket
        )


# --- Event publishing functions (called from other services) ---

async def publish_match_update(match_id: str, update_data: dict):
    """Publish a match update to all subscribed clients."""
    message = {
        "type": "match_update",
        "match_id": match_id,
        "timestamp": update_data.get("timestamp"),
        "data": update_data,
    }
    await manager.broadcast_to_match(match_id, message)


async def publish_match_state_change(match_id: str, state_data: dict):
    """Publish a match state change (period, score, etc.)."""
    message = {
        "type": "state_change",
        "match_id": match_id,
        "timestamp": state_data.get("timestamp"),
        "data": state_data,
    }
    await manager.broadcast_to_match(match_id, message)


async def publish_odds_update(match_id: str, odds_data: dict):
    """Publish odds update for a match."""
    message = {
        "type": "odds_update",
        "match_id": match_id,
        "timestamp": odds_data.get("timestamp"),
        "data": odds_data,
    }
    await manager.broadcast_to_match(match_id, message)


async def publish_opportunity_created(opportunity_data: dict):
    """Publish new opportunity to global subscribers."""
    message = {
        "type": "opportunity_created",
        "timestamp": opportunity_data.get("detected_at"),
        "data": opportunity_data,
    }
    await manager.broadcast_global(message)


async def publish_opportunity_updated(opportunity_data: dict):
    """Publish opportunity update to global subscribers."""
    message = {
        "type": "opportunity_updated",
        "timestamp": opportunity_data.get("updated_at"),
        "data": opportunity_data,
    }
    await manager.broadcast_global(message)


async def publish_alert_created(alert_data: dict):
    """Publish new alert to global subscribers."""
    message = {
        "type": "alert_created",
        "timestamp": alert_data.get("created_at"),
        "data": alert_data,
    }
    await manager.broadcast_global(message)


async def publish_alert_acknowledged(alert_id: str):
    """Publish alert acknowledgement to global subscribers."""
    message = {
        "type": "alert_acknowledged",
        "alert_id": alert_id,
    }
    await manager.broadcast_global(message)


async def publish_model_probability_update(match_id: str, probability_data: dict):
    """Publish model probability update for a match."""
    message = {
        "type": "probability_update",
        "match_id": match_id,
        "timestamp": probability_data.get("timestamp"),
        "data": probability_data,
    }
    await manager.broadcast_to_match(match_id, message)


# Export manager for testing
__all__ = [
    "manager",
    "router",
    "publish_match_update",
    "publish_match_state_change",
    "publish_odds_update",
    "publish_opportunity_created",
    "publish_opportunity_updated",
    "publish_alert_created",
    "publish_alert_acknowledged",
    "publish_model_probability_update",
]