import json
from datetime import datetime
from typing import List
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="GridPulse EV Real-Time Server")

# Allow your GitHub Pages or local index.html to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory live store (replace with PostgreSQL/TimescaleDB in production)
live_sessions = []

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            await connection.send_text(json.dumps(message))

manager = ConnectionManager()

@app.get("/api/sessions")
async def get_sessions():
    return live_sessions

@app.websocket("/ws/dashboard")
async def dashboard_ws(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        # Send existing sessions immediately on connect
        await websocket.send_text(json.dumps({"type": "init", "data": live_sessions}))
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.post("/api/ingest")
async def ingest_event(session: dict):
    """Receives live EV charging events from chargers or simulator."""
    session["received_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    live_sessions.insert(0, session)
    # Push instantly to all connected dashboards
    await manager.broadcast({"type": "new_session", "data": session})
    return {"status": "ok", "total_sessions": len(live_sessions)}

if __name__ == "__main__":
    uvicorn.run("backend.server:app", host="0.0.0.0", port=8000, reload=True)