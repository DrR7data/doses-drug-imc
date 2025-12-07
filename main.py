from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from database import get_db

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# --- Modelo paciente ---
class Patient(BaseModel):
    name: str
    age_years: float
    weight: float
    height: float


# --- WebSocket Manager ---
class ConnectionManager:
    def __init__(self):
        self.connections: list[WebSocket] = []

    async def connect(self, ws: WebSocket):
        await ws.accept()
        self.connections.append(ws)

    def disconnect(self, ws: WebSocket):
        if ws in self.connections:
            self.connections.remove(ws)

    async def broadcast(self, msg: dict):
        for ws in list(self.connections):
            try:
                await ws.send_json(msg)
            except WebSocketDisconnect:
                self.disconnect(ws)


manager = ConnectionManager()


# -------------------------
#       ENDPOINTS
# -------------------------


@app.websocket("/ws")
async def websocket(ws: WebSocket):
    await manager.connect(ws)
    try:
        while True:
            await ws.receive_text()  # mantener conexión viva
    except WebSocketDisconnect:
        manager.disconnect(ws)


@app.post("/patient")
async def save_patient(p: Patient):

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO patients (name, age_years, weight, height)
        VALUES (?, ?, ?, ?)
    """,
        (p.name, p.age_years, p.weight, p.height),
    )

    conn.commit()

    new_id = cur.lastrowid

    row = cur.execute("SELECT * FROM patients WHERE id = ?", (new_id,)).fetchone()
    conn.close()

    record = dict(row)

    # 📡 enviar nuevo paciente a todos los navegadores
    await manager.broadcast({"event": "new_patient", "data": record})

    return {"status": "ok"}


@app.get("/percentiles")
def get_percentiles():
    conn = get_db()
    rows = conn.execute("SELECT * FROM weight_percentiles").fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])


@app.get("/patients")
def get_patients():
    conn = get_db()
    rows = conn.execute("SELECT * FROM patients").fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})
