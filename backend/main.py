import asyncio, time, sqlite3, json, secrets, os
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .engine import Plant
from .knowledge import retrieve
from .usd import export

plants = {}
db = sqlite3.connect(os.getenv("STATE_DB", "factory.db"), check_same_thread=False)
db.execute(
    "create table if not exists memory (id text primary key, saved real, body text)"
)


def persist():
    now = time.time()
    for sid, p in list(plants.items()):
        if now - p.access > 900:
            del plants[sid]
            continue
        body = json.dumps([p.snapshot(), [(c["id"], m) for c, m in p.queue]])
        db.execute("replace into memory values(?,?,?)", (sid, now, body))
    db.execute("delete from memory where saved<?", (now - 900,))
    db.commit()


def restore(sid):
    p = Plant()
    row = db.execute(
        "select body from memory where id=? and saved>?", (sid, time.time() - 900)
    ).fetchone()
    if row:
        data, batch = json.loads(row[0])
        data.pop("nvidia")
        vars(p).update(data)
        p.queue = [
            (next(c for c in p.cases if c["id"] == id), msg) for id, msg in batch
        ]
    return p


async def clock():
    t = 0
    while True:
        await asyncio.sleep(1)
        for p in list(plants.values()):
            if not p.paused:
                for _ in range(p.speed):
                    p.step()
        t += 1
        if t % 10 == 0:
            persist()


@asynccontextmanager
async def lifespan(app):
    task = asyncio.create_task(clock())
    yield
    task.cancel()
    persist()


app = FastAPI(lifespan=lifespan, title="FactoryMind")


@app.middleware("http")
async def session(req: Request, call_next):
    if not req.url.path.startswith("/api/"):
        return await call_next(req)
    if req.method == "POST" and req.headers.get("x-demo") != "1":
        return Response(status_code=403)
    sid = req.cookies.get("plant", "")
    if sid not in plants:
        if len(plants) >= 64:
            return Response(status_code=503)
        if (
            not sid
            or not db.execute("select 1 from memory where id=?", (sid,)).fetchone()
        ):
            sid = secrets.token_hex(24)
        plants[sid] = restore(sid)
        plants[sid].requests = []
    p = plants[sid]
    p.access = time.time()
    p.requests = [x for x in p.requests if p.access - x < 10]
    if len(p.requests) > 80:
        return Response(status_code=429)
    p.requests.append(p.access)
    req.state.p = p
    res = await call_next(req)
    res.headers["Cache-Control"] = "no-store"
    if sid != req.cookies.get("plant"):
        res.set_cookie(
            "plant",
            sid,
            httponly=True,
            samesite="strict",
            secure=req.headers.get("x-forwarded-proto") == "https",
        )
    return res


@app.get("/health")
@app.get("/ready")
async def health():
    return {"status": "ok"}


@app.get("/api/v1/factory")
@app.get("/api/v1/digital-twin/state")
async def state(request: Request):
    return Response(
        json.dumps(request.state.p.snapshot()), media_type="application/json"
    )


@app.get("/api/v1/knowledge")
async def knowledge(q: str):
    return retrieve(q[:200])


@app.get("/api/v1/digital-twin/export")
async def scene(request: Request):
    return Response(
        export(request.state.p.machines),
        headers={"Content-Disposition": "attachment; filename=factory.usda"},
    )


class Command(BaseModel):
    op: Literal["trigger", "reset", "pause", "speed", "approve", "reject"]
    idx: int = Field(default=0, ge=0, lt=12)
    kind: Literal["heat", "cooling", "vibration", "pressure", "offline"] = "heat"
    id: str = ""
    version: int = 1
    reason: str = Field(default="", max_length=140)
    speed: Literal[1, 2, 4] = 1


@app.post("/api/v1/command")
async def command(request: Request, b: Command):
    p = request.state.p
    try:
        if b.op == "reset":
            p.__init__()
            persist()
        elif b.op == "trigger":
            p.trigger(b.idx, b.kind)
        elif b.op == "pause":
            p.paused = not p.paused
        elif b.op == "speed":
            p.speed = b.speed
        else:
            p.decide(b.id, b.version, b.op == "approve", b.reason)
            persist()
    except ValueError as e:
        raise HTTPException(409, str(e))
    return {"ok": True}


app.mount("/reference", StaticFiles(directory="docs"), name="reference")
app.mount("/", StaticFiles(directory="frontend/dist", html=True, check_dir=False))
