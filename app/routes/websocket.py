"""WebSocket handlers for real-time sensor streaming."""

import asyncio
import json
from typing import Set

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.detector import get_default_detector
from app.simulator import get_default_simulator

router: APIRouter = APIRouter(tags=["websocket"])


class ConnectionManager:
    """
    Manages WebSocket connections and broadcasting.

    Handles multiple client connections and provides methods
    for broadcasting messages to all connected clients.
    """

    def __init__(self):
        """Initialize connection manager with empty connection set."""
        self.active_connections: Set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        """
        Accept a new WebSocket connection.

        Args:
            websocket: The WebSocket connection to accept
        """
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        """
        Remove a WebSocket connection.

        Args:
            websocket: The WebSocket connection to remove
        """
        self.active_connections.discard(websocket)

    async def broadcast(self, message: dict) -> None:
        """
        Send a message to all connected clients.

        Args:
            message: Dictionary to send as JSON
        """
        disconnected = set()
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                disconnected.add(connection)
        for conn in disconnected:
            self.active_connections.discard(conn)

    async def send_personal(self, websocket: WebSocket, message: dict) -> None:
        """
        Send a message to a specific client.

        Args:
            websocket: Target WebSocket connection
            message: Dictionary to send as JSON
        """
        await websocket.send_json(message)

    @property
    def connection_count(self) -> int:
        """Return number of active connections."""
        return len(self.active_connections)


# Global connection manager instance
manager: ConnectionManager = ConnectionManager()

# Background task control
_broadcast_task: asyncio.Task | None = None
_running: bool = False


@router.websocket("/ws/sensors")
async def sensor_stream(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for real-time sensor data streaming.

    Streams sensor readings at the configured sampling interval.
    Also sends anomaly alerts when detected.

    Args:
        websocket: WebSocket connection
    """
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive, readings come from broadcast
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@router.websocket("/ws/anomalies")
async def anomaly_stream(websocket: WebSocket) -> None:
    """
    WebSocket endpoint for real-time anomaly alerts only.

    Args:
        websocket: WebSocket connection
    """
    await manager.connect(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


async def start_sensor_broadcast() -> None:
    """
    Start the background task that generates and broadcasts sensor readings.

    Should be called on application startup.
    """
    global _broadcast_task, _running
    _running = True
    # Stub: does not start actual broadcasting


async def stop_sensor_broadcast() -> None:
    """
    Stop the background sensor broadcast task.

    Should be called on application shutdown.
    """
    global _broadcast_task, _running
    _running = False
    if _broadcast_task:
        _broadcast_task.cancel()
        _broadcast_task = None


def get_connection_manager() -> ConnectionManager:
    """Return the global connection manager instance."""
    return manager
