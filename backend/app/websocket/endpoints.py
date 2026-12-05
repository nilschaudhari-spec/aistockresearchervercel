"""WebSocket endpoints."""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.utils.market_calendar import get_market_session, now_ist
from app.websocket.manager import ws_manager

ws_router = APIRouter()


@ws_router.websocket("/ws/market")
async def market_ws(websocket: WebSocket) -> None:
    await ws_manager.connect(websocket)
    try:
        await websocket.send_json(
            {
                "type": "connected",
                "ist_time": now_ist().isoformat(),
                "nse_session": get_market_session(exchange="NSE"),
                "mcx_session": get_market_session(exchange="MCX"),
            }
        )
        while True:
            msg = await websocket.receive_text()
            await websocket.send_json({"type": "ack", "echo": msg})
    except WebSocketDisconnect:
        ws_manager.disconnect(websocket)
