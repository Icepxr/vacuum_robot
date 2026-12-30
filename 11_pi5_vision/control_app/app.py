"""MRC-001 web control gateway for Raspberry Pi 5."""

from __future__ import annotations

import asyncio
import os
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse

from .serial_gateway import SerialGateway

ROOT = Path(__file__).resolve().parent
WEB_PORT = int(os.getenv("MRC_WEB_PORT", "8000"))
CAMERA_URL = os.getenv("MRC_CAMERA_URL", "")
gateway = SerialGateway(
    port=os.getenv("MRC_SERIAL_PORT", "/dev/serial0"),
    baud=int(os.getenv("MRC_SERIAL_BAUD", "115200")),
    web_port=WEB_PORT,
    interface=os.getenv("MRC_WIFI_INTERFACE", "wlan0"),
)
control_owner: str | None = None
owner_lock = asyncio.Lock()


@asynccontextmanager
async def lifespan(_: FastAPI):
    gateway.start()
    try:
        yield
    finally:
        gateway.close()


app = FastAPI(title="MRC-001 Control", lifespan=lifespan)


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(ROOT / "static" / "index.html")


@app.get("/api/system")
async def system_status() -> dict:
    return {**gateway.snapshot(), "cameraUrl": CAMERA_URL}


@app.get("/healthz")
async def health() -> dict[str, bool]:
    return {"ok": True}


@app.websocket("/ws/robot")
async def robot_socket(socket: WebSocket) -> None:
    global control_owner
    client_id = secrets.token_hex(6)
    await socket.accept()
    async with owner_lock:
        if control_owner is not None:
            await socket.send_json({"type": "error", "message": "มีผู้ควบคุมหุ่นอยู่แล้ว"})
            await socket.close(code=4409)
            return
        control_owner = client_id

    try:
        await socket.send_json({"type": "ready", "clientId": client_id})
        while True:
            message = await socket.receive_json()
            kind = message.get("type")
            if kind == "drive":
                gateway.drive(int(message.get("left", 0)), int(message.get("right", 0)))
            elif kind == "cleaning":
                gateway.cleaning(bool(message.get("suction", False)), int(message.get("brush", 0)))
            elif kind == "stop":
                gateway.stop_all()
            elif kind == "ping":
                await socket.send_json({"type": "pong", "clientTime": message.get("clientTime")})
            else:
                await socket.send_json({"type": "error", "message": "คำสั่งไม่ถูกต้อง"})
    except (WebSocketDisconnect, ValueError, TypeError):
        pass
    finally:
        gateway.stop_all()
        async with owner_lock:
            if control_owner == client_id:
                control_owner = None
