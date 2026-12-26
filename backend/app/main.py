"""FastAPI entry point for PROJECT ECHO — Echovale v1.0 Ultimate Edition."""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from app.api.router import router as api_router
from app.api.expansion_router import exp_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.database.session import DatabaseManager
from app.simulation.kernel import SimulationKernel
from app.websocket.manager import WSManager

configure_logging("INFO")
logger = logging.getLogger("echo.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    db = DatabaseManager(settings.database_url)
    db.create_all()
    ws = WSManager()
    kernel = SimulationKernel(settings, db, ws)

    app.state.settings = settings
    app.state.db = db
    app.state.ws = ws
    app.state.kernel = kernel

    await kernel.start()
    logger.info("PROJECT ECHO v1.0 kernel online", extra={"extra_data": {"db": settings.database_url}})
    try:
        yield
    finally:
        await kernel.stop()
        db.dispose()
        logger.info("PROJECT ECHO v1.0 kernel stopped cleanly")


settings = get_settings()
app = FastAPI(title="PROJECT ECHO — Echovale v1.0", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.include_router(exp_router)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    ws: WSManager = app.state.ws
    kernel: SimulationKernel = app.state.kernel
    await ws.connect(websocket)
    try:
        with kernel.db.session() as sess:
            await websocket.send_json({"type": "world_state", "payload": kernel.serialize_snapshot(sess, kernel.active_timeline_id)})
        while True:
            msg = await websocket.receive_text()
            if msg == "ping":
                await websocket.send_json({"type": "pong"})
    except (WebSocketDisconnect, Exception):
        ws.disconnect(websocket)
