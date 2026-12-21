"""Each plant owns a clock and an addressed FIFO. A tick processes one generation of messages."""

import asyncio
import json
import math
import time
from pathlib import Path
from typing import Literal, TypedDict
from uuid import uuid4

from . import knowledge as kb

model = json.loads(Path("ml/model.json").read_text())
types = [
    "CNC",
    "Mill",
    "Cooler",
    "Robot",
    "Press",
    "Belt",
    "Camera",
    "Scanner",
    "Motor",
    "Packer",
    "Robot",
    "Belt",
]
lines = ["Machining", "Assembly", "Inspection", "Packaging"]


def uid():
    return uuid4().hex[:16]


class Message(TypedDict):
    id: str
    trace: str
    tick: int
    source: str
    target: str
    event: str
    data: dict


class Monitor:
    def process(self, p):
        groups = {}
        for m in p.machines:
            if m["case"] or not m["load"]:
                continue
            bad = (
                m["temp"] > m["limit"]
                or m["vib"] > 6
                or m["pressure"] > 7
                or p.tick - m["last"] >= 3
            )
            m["count"] = m["count"] + 1 if bad else 0
            m["state"] = "Warning" if bad else "Running"
            if m["count"] >= 2:
                groups.setdefault(m["loop"] or m["id"], []).append(m)
        for group in groups.values():
            ident = uid()
            evidence = []
            for m in group:
                m.update(
                    case=ident,
                    state="Offline" if p.tick - m["last"] >= 3 else "Critical",
                )
                evidence.append(
                    {
                        k: m[k]
                        for k in [
                            "id",
                            "temp",
                            "base",
                            "limit",
                            "vib",
                            "pressure",
                            "last",
                            "state",
                        ]
                    }
                    | {"slope": round((m["temp"] - m["history"][-4]) / 3, 2)}
                )
            c = dict(
                id=ident,
                ids=[m["id"] for m in group],
                state="Detected",
                start=p.tick,
                evidence=evidence,
                severity="High" if m["state"] == "Offline" else "Critical",
                version=1,
            )
            p.cases.insert(0, c)
            if len(p.cases) > 80:
                p.cases.remove(
                    next(x for x in reversed(p.cases) if x["state"] == "Resolved")
                )
            p.send(
                c, "Monitor", "Predict", "Sustained deviation", {"readings": evidence}
            )


class Predictor:
    def process(self, p, c, msg):
        e = msg["data"]["readings"][0]
        vector = [
            max(0, (e["temp"] - e["base"]) / 10),
            max(0, (e["vib"] - 2) / 2),
            max(0, e["pressure"] - 4),
        ]
        mode = min(model, key=lambda k: math.dist(vector, model[k]))
        if len(c["ids"]) > 1 and e["pressure"] > 7:
            mode = "Cooling loss"
        offline = e["state"] == "Offline"
        risk = (
            None
            if offline
            else min(100, round(max(vector) * 22 + max(0, e["slope"]) * 2 + 8))
        )
        c.update(
            state="Analyzed",
            mode="Sensor offline" if offline else mode,
            risk=risk,
            trend=round(e["temp"] + 3 * e["slope"], 1) if not offline else None,
        )
        p.send(
            c,
            "Predict",
            "Decide",
            "Failure assessment",
            {k: c[k] for k in ("mode", "risk", "trend")},
        )


class Decision:
    def process(self, p, c, msg):
        mode = msg["data"]["mode"]
        repeat = sum(bool(set(i["ids"]) & set(c["ids"])) for i in p.cases if i != c)
        action = {
            "Thermal overload": "Reduce load and cool",
            "Bearing wear": "Schedule bearing inspection",
            "Sensor offline": "Inspect sensor feed",
            "Cooling loss": "Stop cooling group",
        }.get(mode, "Isolate equipment")
        if repeat:
            action += " + maintenance review"
        c.update(
            state="Recommended",
            action=action,
            repeat=repeat,
            sources=kb.retrieve(mode) + ([kb.docs[5]] if repeat else []),
            provider="Local policy",
        )
        p.send(
            c,
            "Decide",
            "Coordinate",
            action,
            {
                "approval": True,
                "prior": repeat,
                "sources": [d[0] for d in c["sources"]],
            },
        )
        if kb.key and (kb.model or kb.embed) and time.monotonic() - p.inference > 60:
            p.inference = time.monotonic()
            c["provider"] = "NVIDIA pending · local policy"
            asyncio.create_task(self.enhance(c))

    async def enhance(self, c):
        try:
            result = await asyncio.wait_for(kb.advise(c), 48)
            active = []
            if result.get("advice"):
                active.append("Nemotron")
            if "semantic" in result:
                active.append("NVIDIA embeddings")
            c.update(
                **result,
                provider=" + ".join(active + ["local policy"])
                if active
                else "Local fallback · NVIDIA unavailable",
            )
        except Exception:
            c.update(provider="Local fallback · NVIDIA unavailable")


class Coordinator:
    def process(self, p, c, msg):
        if msg["source"] == "Decide":
            c["state"] = "Approval required"
        elif (
            msg["source"] == "Operator"
            and c["state"] == "Approved"
            and c["version"] == msg["data"]["version"]
        ):
            if any(m["case"] != c["id"] for m in p.members(c)):
                c["state"] = "Failed"
                return
            for m in p.members(c):
                m.update(
                    fault="",
                    loop="",
                    state="Maintenance",
                    load=0 if c["mode"] in ("Cooling loss", "Pressure surge") else 28,
                )
            c.update(
                state="Verifying",
                ticket="WO-" + c["id"][:6].upper(),
                stable=0,
                executed=p.tick,
            )
            p.send(
                c,
                "Coordinate",
                "Twin",
                "Applied once",
                {"action": c["action"], "ticket": c["ticket"]},
            )

    def verify(self, p, c):
        ok = all(
            m["temp"] < m["limit"] - 6
            and m["vib"] < 4
            and m["pressure"] < 6
            and m["last"] == p.tick
            for m in p.members(c)
        )
        c["stable"] = c["stable"] + 1 if ok else 0
        if c["stable"] >= 3:
            for m in p.members(c):
                m.update(state="Running" if m["load"] else "Stopped", count=0, case="")
            c.update(state="Resolved", end=p.tick)
            p.send(c, "Coordinate", "Monitor", "Recovery verified", {"stable": 3})
        elif p.tick - c["executed"] > 45:
            c["state"] = "Escalated"


class Plant:
    def __init__(self):
        self.tick = 0
        self.speed = 1
        self.paused = False
        self.events = []
        self.queue = []
        self.cases = []
        self.inference = 0
        self.agents = {
            "Monitor": Monitor(),
            "Predict": Predictor(),
            "Decide": Decision(),
            "Coordinate": Coordinator(),
        }
        self.machines = []
        for i, kind in enumerate(types):
            base = 54 + i % 5 * 2
            self.machines.append(
                dict(
                    id=f"{kind}-{i + 1:02}",
                    line=lines[i // 3],
                    kind=kind,
                    state="Running",
                    temp=base,
                    base=base,
                    limit=base + 21,
                    vib=2,
                    pressure=4,
                    load=65 + i % 4 * 6,
                    kw=0,
                    history=[],
                    power=[],
                    fault="",
                    case="",
                    loop="",
                    last=0,
                    count=0,
                )
            )
        for _ in range(30):
            self.step()

    def members(self, c):
        return [m for m in self.machines if m["id"] in c["ids"]]

    def send(self, c, source, target, event, data):
        msg = Message(
            id=uid(),
            trace=c["id"],
            tick=self.tick,
            source=source,
            target=target,
            event=event,
            data=data,
        )
        self.events = [msg] + self.events[:149]
        if target in self.agents and target != "Monitor":
            self.queue.append((c, msg))

    def trigger(
        self,
        idx: int,
        kind: Literal["heat", "vibration", "offline", "cooling", "pressure"],
    ):
        group = (
            self.machines[idx // 3 * 3 : idx // 3 * 3 + 3]
            if kind == "cooling"
            else [self.machines[idx]]
        )
        if any(m["case"] or m["fault"] or not m["load"] for m in group):
            raise ValueError(
                "Equipment busy or stopped. Choose another machine or reset."
            )
        loop = uid() if len(group) > 1 else ""
        for m in group:
            m.update(fault=kind, loop=loop)
        self.paused = False

    def decide(self, id, version, approve, reason=""):
        c = next((i for i in self.cases if i["id"] == id), None)
        if (
            not c
            or c["state"] != "Approval required"
            or version != c["version"]
            or self.tick - c["start"] > 180
        ):
            raise ValueError("Request expired or already handled")
        c.update(
            state="Approved" if approve else "Escalated",
            version=version + 1,
            reason=reason,
        )
        self.send(
            c,
            "Operator",
            "Coordinate",
            c["state"],
            {"version": version + 1, "reason": reason, "action": c["action"]},
        )

    def step(self):
        self.tick += 1
        for i, m in enumerate(self.machines):
            f = m["fault"]
            if f == "offline":
                continue
            wave = math.sin(self.tick * 0.35 + i)
            target = (
                m["base"]
                + wave * 2
                + (41 if f in ("heat", "cooling") else 0)
                + (m["load"] - 65) * 0.08
            )
            m.update(
                temp=round(m["temp"] * 0.75 + target * 0.25, 1),
                vib=round((8 if f == "vibration" else 2) + wave * 0.23, 2)
                if m["load"]
                else 0,
                pressure=round(
                    (8 if f in ("pressure", "cooling") else 4) + wave * 0.14, 2
                ),
                last=self.tick,
                kw=round(m["load"] * (0.12 + 0.01 * (i % 3) + wave * 0.006), 1),
            )
            for field, value in [("history", "temp"), ("power", "kw")]:
                m[field] = m[field][-59:] + [m[value]]
        batch, self.queue = self.queue, []
        self.agents["Monitor"].process(self)
        for c, msg in batch:
            self.agents[msg["target"]].process(self, c, msg)
        for c in self.cases:
            if c["state"] == "Verifying":
                self.agents["Coordinate"].verify(self, c)
            if c["state"] == "Approval required" and self.tick - c["start"] > 180:
                c["state"] = "Escalated"

    def snapshot(self):
        return dict(
            tick=self.tick,
            machines=self.machines,
            cases=self.cases,
            events=self.events,
            paused=self.paused,
            speed=self.speed,
            nvidia=bool(kb.key and (kb.model or kb.embed)),
        )
