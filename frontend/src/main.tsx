import { useState, useEffect, lazy, Suspense } from "react";
import { createRoot } from "react-dom/client";
import {
  LayoutDashboard,
  Boxes,
  Network,
  TriangleAlert,
  ShieldCheck,
  ChartSpline,
  BookOpen,
  Workflow,
  Settings2,
  Play,
  Pause,
  RotateCcw,
  ChevronRight,
  Factory,
  Activity,
  Zap,
  ScanLine,
} from "lucide-react";
import "./style.css";
const Twin = lazy(() => import("./twin"));
export interface Machine {
  id: string;
  line: string;
  state: string;
  temp: number;
  vib: number;
  pressure: number;
  kw: number;
  load: number;
  last: number;
  history: number[];
  power: number[];
  limit: number;
  fault: string;
}
interface Incident {
  id: string;
  ids: string[];
  action: string;
  mode: string;
  state: string;
  risk: number | null;
  trend: number | null;
  sources: string[][];
  version: number;
  start: number;
  ticket: string;
  repeat: number;
  reason: string;
  provider: string;
  advice: string;
  semantic: string[][];
  severity: string;
}
interface Msg {
  id: string;
  trace: string;
  tick: number;
  source: string;
  target: string;
  event: string;
  data: unknown;
}
interface Plant {
  machines: Machine[];
  events: Msg[];
  cases: Incident[];
  tick: number;
  paused: boolean;
  speed: number;
  nvidia: boolean;
}
const pages = [
  "Overview",
  "Digital twin",
  "AI agents",
  "Incidents",
  "Approvals",
  "Analytics",
  "Knowledge",
  "Architecture",
  "Simulation",
];
const icons = [
  LayoutDashboard,
  Boxes,
  Network,
  TriangleAlert,
  ShieldCheck,
  ChartSpline,
  BookOpen,
  Workflow,
  Settings2,
];
const agents = ["Monitor", "Predict", "Decide", "Coordinate"];
function chart(values: number[], color = "#49dfba") {
  const min = Math.min(...values) - 1,
    d = Math.max(...values) - min + 1;
  const pts = values
    .map((v, i) =>
      [(i * 300) / (values.length - 1), 66 - ((v - min) * 64) / d].join(","),
    )
    .join(" ");
  return (
    <svg viewBox="0 0 300 70" preserveAspectRatio="none" className="graph">
      <polygon points={"0,70 " + pts + " 300,70"} fill={color} opacity=".09" />
      <polyline points={pts} stroke={color} strokeWidth="2" fill="none" />
    </svg>
  );
}
function App() {
  const [s, set] = useState<Plant>(),
    [online, connect] = useState(false),
    [page, go] = useState(0),
    [idx, pick] = useState(0),
    [fault, choose] = useState("heat"),
    [error, warn] = useState(""),
    [query, search] = useState("motor overheating"),
    [docs, show] = useState<string[][]>([]),
    [filter, match] = useState(""),
    [confirming, review] = useState(""),
    [reason, write] = useState("");
  const api = "/api/v1/";
  async function read() {
    try {
      const r = await fetch(api + "factory", {
        signal: AbortSignal.timeout(5000),
      });
      if (!r.ok) throw Error();
      set(await r.json());
      connect(true);
    } catch {
      connect(false);
    }
  }
  useEffect(() => {
    let stop = false;
    async function poll() {
      await read();
      if (!stop) setTimeout(poll, 950);
    }
    poll();
    return () => {
      stop = true;
    };
  }, []);
  useEffect(() => {
    if (page === 6)
      fetch(api + "knowledge?q=" + encodeURIComponent(query))
        .then((r) => r.json())
        .then(show)
        .catch(() => show([]));
  }, [page, query]);
  async function cmd(op: string, extra: object = {}) {
    try {
      warn("");
      const r = await fetch(api + "command", {
        method: "POST",
        headers: { "Content-Type": "application/json", "X-Demo": "1" },
        body: JSON.stringify({ op, ...extra }),
      });
      if (!r.ok)
        throw Error(
          r.status === 409 ? (await r.json()).detail : "Command unavailable",
        );
      review("");
      write("");
      await read();
    } catch (e) {
      warn(String(e));
    }
  }
  if (!s)
    return <main>Connecting to the simulation… Retrying automatically.</main>;
  const { machines, events, cases, tick } = s,
    m = machines[idx],
    active = cases.filter((c) => c.state !== "Resolved"),
    pending = cases.filter((c) => c.state === "Approval required"),
    current = cases.find((c) => c.ids.includes(m.id)),
    running = machines.filter((x) => x.state === "Running").length;
  const run = () => {
    go(0);
    cmd("trigger", { idx, kind: fault });
  };
  const control = (
    <>
      <select
        aria-label="Equipment"
        value={idx}
        onChange={(e) => pick(+e.target.value)}
      >
        {machines.map((v, i) => (
          <option key={i} value={i}>
            {v.id}
          </option>
        ))}
      </select>
      <select
        aria-label="Fault"
        value={fault}
        onChange={(e) => choose(e.target.value)}
      >
        {Object.entries({
          heat: "Overheating",
          vibration: "Vibration",
          cooling: "Cooling failure",
          offline: "Sensor offline",
          pressure: "Pressure surge",
        }).map(([k, v]) => (
          <option key={k} value={k}>
            {v}
          </option>
        ))}
      </select>
      <button className="primary" onClick={run}>
        <Play /> Run demo
      </button>
    </>
  );
  function incident(c: Incident) {
    return (
      <article key={c.id}>
        <header>
          <strong>{c.mode || "Anomaly detected"}</strong>
          <span />
          <em>{c.state}</em>
        </header>
        <small>
          {c.ids.join(" · ")} / T+{c.start} / {c.severity}
        </small>
        <p>{c.action || "Analyzing recent measurements…"}</p>
        {c.mode && (
          <small>
            Risk {c.risk === null ? "unknown" : c.risk + "/100"} ·{" "}
            {c.trend !== null
              ? "3s forecast " + c.trend + " °C"
              : "Last reading stale"}{" "}
            · {c.provider || "Analyzing"}
          </small>
        )}
        {c.advice && <p>{c.advice}</p>}
        {c.ticket && <p>Work order {c.ticket}</p>}
        {c.state === "Escalated" && (
          <p>Supervisor review required. {c.reason}</p>
        )}
        {c.state === "Approval required" && (
          <div className="row">
            {confirming !== c.id ? (
              <button className="primary" onClick={() => review(c.id)}>
                Review action
              </button>
            ) : (
              <>
                <p>
                  Apply “{c.action}” to {c.ids.join(", ")} in this simulation?
                </p>
                <input
                  placeholder="Optional rejection reason"
                  maxLength={140}
                  value={reason}
                  onChange={(e) => write(e.target.value)}
                />
                <button
                  className="primary"
                  onClick={() =>
                    cmd("approve", { id: c.id, version: c.version })
                  }
                >
                  Approve
                </button>
                <button
                  onClick={() =>
                    cmd("reject", { id: c.id, version: c.version, reason })
                  }
                >
                  Reject
                </button>
              </>
            )}
          </div>
        )}
        <details>
          <summary>Evidence &amp; timeline</summary>
          {[...(c.sources || []), ...(c.semantic || [])].map((d, i) => (
            <p key={i}>{d.join(" · ")}</p>
          ))}
          <pre>{JSON.stringify(c, null, 2)}</pre>
          {events
            .filter((e) => e.trace === c.id)
            .reverse()
            .map(message)}
        </details>
      </article>
    );
  }
  function message(e: Msg) {
    return (
      <details key={e.id}>
        <summary>
          T+{e.tick}　{e.source} → {e.target}　{e.event}
        </summary>
        <pre>{JSON.stringify(e, null, 2)}</pre>
      </details>
    );
  }
  const twin = (
    <Suspense fallback={<section>Loading scene…</section>}>
      <Twin machines={machines} index={idx} pick={pick} paused={s.paused} />
    </Suspense>
  );
  const telemetry = (
    <section>
      <header>
        <ScanLine />
        {m.id}
        <span />
        <em>{m.state}</em>
      </header>
      <small>
        {m.line} / Sample T+{m.last} · {tick - m.last}s ago
      </small>
      <h2>
        {m.temp} °C <small>Limit {m.limit} °C</small>
      </h2>
      {chart(m.history)}
      {Object.entries({
        Vibration: m.vib + " mm/s",
        Pressure: m.pressure + " bar",
        "Power draw": m.kw + " kW",
        Workload: m.load + "%",
      }).map(([k, v]) => (
        <div key={k} className="metric">
          {k}
          <span />
          {v}
        </div>
      ))}
      {current ? (
        incident(current)
      ) : (
        <p>
          {m.fault
            ? "Checking for sustained deviation…"
            : "No active incident on this asset."}
        </p>
      )}
    </section>
  );
  const flow = (
    <section>
      <header>
        <Network />
        Agent workflow
        <span />
        <small>FIFO • {events.length} recent messages</small>
      </header>
      <div className="cards">
        {agents.map((a, i) => {
          const ev = events.find((e) => e.source === a || e.target === a);
          return (
            <article
              key={a}
              className={ev && tick - ev.tick < 4 ? "pulse" : ""}
            >
              <header>
                <small>0{i + 1}</small>
                {a}
                <span />
                <ChevronRight />
              </header>
              <small>
                {ev
                  ? "T+" + ev.tick + " / " + ev.event
                  : i
                    ? "Awaiting event"
                    : "Sampling 12 assets"}
              </small>
            </article>
          );
        })}
      </div>
      {events.slice(0, page === 2 ? 150 : 3).map(message)}
    </section>
  );
  return (
    <>
      <aside>
        <h3>
          <img src="/mark.svg" width="30" />
          FactoryMind <b>AI</b>
        </h3>
        <small>CONTROL ROOM</small>
        {pages.map((p, i) => {
          const Icon = icons[i];
          return (
            <button
              key={p}
              className={page === i ? "sel" : ""}
              onClick={() => {
                go(i);
                match("");
              }}
            >
              <Icon />
              {p}
              {i === 4 && pending.length > 0 && <em>{pending.length}</em>}
            </button>
          );
        })}
        <div className="foot">
          SIMULATED PLANT
          <br />
          01 / West hall
        </div>
      </aside>
      <main>
        <header className="top">
          <Factory /> Plant 01 <small>/ West hall</small>
          <span />
          <small>
            {online ? (s.paused ? "Paused" : "● Connected") : "Reconnecting"} •
            T+{tick}s · {s.speed}×
          </small>
          <button title="Pause or resume" onClick={() => cmd("pause")}>
            {s.paused ? <Play /> : <Pause />}
          </button>
          <button
            title="Reset demo"
            onClick={() => {
              if (confirm("Clear this simulation and history?")) cmd("reset");
            }}
          >
            <RotateCcw />
          </button>
        </header>
        <div className="title">
          <h1>{page === 0 ? "Operations overview" : pages[page]}</h1>
          <span />
          {control}
        </div>
        {error && <p role="alert">{error}</p>}
        {page === 0 && (
          <>
            <div className="cards kpis">
              {[
                "Machines running",
                "Open incidents",
                "Awaiting approval",
                "Power draw",
              ].map((x, i) => {
                const Icon = [Activity, TriangleAlert, ShieldCheck, Zap][i];
                return (
                  <section key={x}>
                    <header>
                      <Icon />
                      {x}
                    </header>
                    <h2>
                      {
                        [
                          running + " / 12",
                          active.length,
                          pending.length,
                          machines.reduce((a, v) => a + v.kw, 0).toFixed(1) +
                            " kW",
                        ][i]
                      }
                    </h2>
                  </section>
                );
              })}
            </div>
            <div className="split">
              {twin}
              {telemetry}
            </div>
            {flow}
          </>
        )}
        {page === 1 && (
          <>
            {twin}
            {telemetry}
          </>
        )}
        {page === 2 && flow}
        {(page === 3 || page === 4) && (
          <section>
            <input
              placeholder="Filter by machine, status or fault"
              value={filter}
              onChange={(e) => match(e.target.value)}
            />
            {(page === 4 ? pending : cases)
              .filter((c) =>
                [c.ids, c.state, c.mode, c.severity]
                  .join(" ")
                  .toLowerCase()
                  .includes(filter.toLowerCase()),
              )
              .map(incident)}
            {!(page === 4 ? pending : cases).length && (
              <p>No records. Run a demo to create an incident.</p>
            )}
          </section>
        )}
        {page === 5 && (
          <div className="cards">
            {machines.map((x, i) => (
              <section key={i}>
                <button
                  onClick={() => {
                    pick(i);
                    go(1);
                  }}
                >
                  {x.id} · {x.state}
                </button>
                <p>
                  {x.temp} °C / {x.kw} kW
                </p>
                {chart(x.history)}
                {chart(x.power, "#56baff")}
                <small>
                  Temperature / Power · {x.history.length} samples
                  <br />
                  {cases.filter((c) => c.ids.includes(x.id)).length} incidents
                </small>
              </section>
            ))}
          </div>
        )}
        {page === 6 && (
          <section>
            <h2>Simulation manuals</h2>
            <input
              value={query}
              onChange={(e) => search(e.target.value)}
              placeholder="Search maintenance procedures"
            />
            {docs.map((d) => (
              <article key={d[0]}>
                {d[0]} · {d[1]}
                <p>{d[2]}</p>
              </article>
            ))}
            {!docs.length && <p>Insufficient evidence</p>}
            <h2>Incident memory</h2>
            {cases.map(incident)}
          </section>
        )}
        {page === 7 && (
          <section>
            <h2>
              Local simulation ·{" "}
              {s.nvidia ? "NVIDIA configured" : "NVIDIA inactive"}
            </h2>
            <p>
              Nearest-centroid prediction, cosine retrieval and policy checks
              run locally. Three.js renders telemetry. OpenUSD exports the same
              state for a separate Kit session.
            </p>
            <div className="row">
              <a href="/docs">API reference</a>
              <a href="/reference/NVIDIA_TECHNOLOGY_MAPPING.md">
                NVIDIA mapping
              </a>
              <a href="https://github.com/anilkumargadi27-hub/Agentic-AI-Orchestration-System-">
                GitHub
              </a>
            </div>
            {["architecture", "workflow", "sequence"].map((x) => (
              <img
                key={x}
                className="diagram"
                src={"/reference/" + x + ".svg"}
              />
            ))}
          </section>
        )}
        {page === 8 && (
          <section>
            <h2>Simulated clock</h2>
            <p>
              One sample per simulation second. The clock pauses for all assets
              together. Use the controls above to inject a fault.
            </p>
            {[1, 2, 4].map((speed) => (
              <button
                key={speed}
                className={s.speed === speed ? "sel" : ""}
                onClick={() => cmd("speed", { speed })}
              >
                {speed}×
              </button>
            ))}
            <p>
              Three sustained recovery readings close the incident. Approval
              requests expire after 180 simulated seconds. Reset clears this
              visitor’s data.
            </p>
          </section>
        )}
        <footer>Simulation only • No physical equipment connected</footer>
      </main>
    </>
  );
}
createRoot(document.getElementById("root")!).render(<App />);
