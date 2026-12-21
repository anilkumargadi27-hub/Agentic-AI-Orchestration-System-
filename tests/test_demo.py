from backend.engine import Plant
from backend.main import app
from backend.knowledge import retrieve
from backend.usd import export
from fastapi.testclient import TestClient
import pytest


def advance(p, n=10):
    for _ in range(n):
        p.step()


@pytest.mark.parametrize(
    "kind,mode",
    [
        ("heat", "Thermal overload"),
        ("vibration", "Bearing wear"),
        ("cooling", "Cooling loss"),
        ("pressure", "Pressure surge"),
        ("offline", "Sensor offline"),
    ],
)
def test_lifecycle(kind, mode):
    p = Plant()
    p.trigger(0, kind)
    advance(p)
    (c,) = p.cases
    assert c["mode"] == mode and c["state"] == "Approval required" and c["sources"]
    assert len(c["ids"]) == (3 if kind == "cooling" else 1)
    assert len(p.events) == 3 and "ticket" not in c
    with pytest.raises(ValueError):
        p.decide(c["id"], 2, True)
    p.decide(c["id"], 1, True)
    with pytest.raises(ValueError):
        p.decide(c["id"], 1, True)
    advance(p, 16)
    assert c["state"] == "Resolved" and c["stable"] == 3 and c["ticket"]
    if kind == "cooling":
        assert all(m["state"] == "Stopped" for m in p.machines[:3])


def test_repeat():
    p = Plant()
    for i in range(2):
        p.trigger(3, "heat")
        advance(p)
        c = p.cases[0]
        assert c["repeat"] == i
        p.decide(c["id"], 1, True)
        advance(p, 16)


def test_normal_spike():
    p = Plant()
    p.machines[0]["temp"] = 85
    advance(p, 300)
    assert not p.events


def test_parallel():
    p = Plant()
    p.trigger(0, "heat")
    p.trigger(5, "vibration")
    advance(p)
    a, b = p.cases
    p.decide(a["id"], 1, False, "supervisor")
    advance(p, 200)
    assert all(c["state"] == "Escalated" and not c.get("ticket") for c in (a, b))
    with pytest.raises(ValueError):
        p.decide(b["id"], 1, True)


def test_search():
    assert retrieve("overheating")[0][0] == "T01"
    assert retrieve("galaxies") == []


def test_usd(tmp_path):
    from pxr import Usd

    path = tmp_path / "scene.usda"
    path.write_text(export(Plant().machines))
    stage = Usd.Stage.Open(str(path))
    assert len([v for v in stage.Traverse() if v.GetTypeName() == "Cube"]) == 12
    assert (
        stage.GetPrimAtPath("/World/Factory/Machining/CNC_01")
        .GetAttribute("status")
        .Get()
        == "Running"
    )


def test_isolation():
    with TestClient(app) as a:
        b = TestClient(app)
        url = "/api/v1/command"
        headers = {"X-Demo": "1"}
        assert a.post(url, json={"op": "reset"}).status_code == 403
        assert (
            a.post(url, headers=headers, json={"op": "trigger", "idx": 999}).status_code
            == 422
        )
        assert a.post(url, headers=headers, json={"op": "trigger"}).is_success
        assert a.get("/api/v1/factory").json()["machines"][0]["fault"] == "heat"
        assert not b.get("/api/v1/factory").json()["machines"][0]["fault"]
        assert (
            b.post(
                url, headers=headers, json={"op": "approve", "id": "unknown"}
            ).status_code
            == 409
        )


def test_optional_provider_failure(monkeypatch):
    import asyncio
    from backend import knowledge

    async def unavailable(case):
        raise TimeoutError()

    monkeypatch.setattr(knowledge, "advise", unavailable)
    p = Plant()
    p.trigger(0, "heat")
    advance(p)
    c = p.cases[0]
    original = c["action"]
    asyncio.run(p.agents["Decide"].enhance(c))
    assert "fallback" in c["provider"]
    assert c["state"] == "Approval required" and original == c["action"]


def test_force_verification_timeout():
    p = Plant()
    p.trigger(0, "heat")
    advance(p)
    c = p.cases[0]
    p.decide(c["id"], 1, True)
    p.step()
    p.machines[0]["fault"] = "heat"
    advance(p, 48)
    assert c["state"] == "Escalated" and "end" not in c


def test_duplicate_fault_rejected():
    p = Plant()
    p.trigger(0, "heat")
    with pytest.raises(ValueError):
        p.trigger(0, "vibration")
    advance(p, 20)
    assert len(p.cases) == 1


def test_advisory_without_embeddings(monkeypatch):
    from backend import knowledge
    import asyncio
    import httpx

    async def post(client, path, **kw):
        req = httpx.Request("POST", "https://example.invalid/")
        if path == "embeddings":
            return httpx.Response(404, request=req)
        content = '{"action":"Inspect","explanation":"Check sensor."}'
        return httpx.Response(
            200, request=req, json={"choices": [{"message": {"content": content}}]}
        )

    monkeypatch.setattr(httpx.AsyncClient, "post", post)
    monkeypatch.setattr(knowledge, "model", "test")
    monkeypatch.setattr(knowledge, "embed", "test")
    c = dict(
        mode="Sensor offline", evidence=[], sources=[], action="Inspect", risk=None
    )
    assert asyncio.run(knowledge.advise(c)) == {
        "embedding_error": 404,
        "advice": "Check sensor.",
    }
