# FactoryMind AI

**Smart factory orchestration • Gadi Anilkumar • 24 Media Films internship challenge**

[Open the live simulation](https://factorymind-ai-7x93.onrender.com/) · [Demo video](https://factorymind-ai-7x93.onrender.com/reference/demo/FactoryMind-AI-Demo.mp4) · [Assessment report](docs/Assessment.pdf) · [Coverage](docs/ASSESSMENT_COVERAGE.md) · [API](https://factorymind-ai-7x93.onrender.com/docs)

![Operations dashboard](docs/screenshots/overview.png)

## Try a fault in under a minute

1. Leave CNC-01 and Overheating selected. Click **Run demo**. Watch the temperature cross 75 °C for two readings.
2. Open **AI agents** and expand a message. The trace links the measurement, forecast, policy decision and approved tool call.
3. Open **Approvals → Review action → Approve**. Return to Overview. Load falls to 28% and the temperature decays. Three safe readings close the incident.
4. Choose **Cooling failure** to fault three linked assets. Reject the proposed stop to escalate without execution. Reset using the circular arrow to clear your session.

Everything here is simulated. No physical controllers, credentials or GPU are required. The free host may need time to wake.

## How the agents work

![Architecture](docs/architecture.svg)

Solid arrows show the core path. Dashed paths cover optional providers, the separate Kit adapter and proposed extensions. The browser uses Three.js. The [OpenUSD file](omniverse/factory.usda) represents the same equipment using proxy geometry.

| Agent | Consumes | Emits |
|---|---|---|
| Monitor | Per-machine readings, freshness and consecutive violations | Grouped observation with baseline, limit and slope |
| Predict | Observation and synthetic class centroids | Mode, risk index and a three-second temperature projection |
| Decide | Mode, prior cases and cited procedures | Policy-approved proposal and repeat-fault review |
| Coordinate | Proposal, operator revision and recovery samples | One simulated work order or escalation |

![Workflow](docs/workflow.svg)

## Run locally

From the repository root, use Python 3.12 and Node 24. Run the server with one worker.

~~~sh
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
(cd frontend && npm ci && npm run build)
uvicorn backend.main:app --port 8000
~~~

On Windows PowerShell use `.venv\Scripts\Activate.ps1`, then run the frontend commands individually inside frontend before returning to the root. Alternatively run `docker compose up --build`. Open http://localhost:8000 and http://localhost:8000/docs.

## Engineering notes

- [Architecture](docs/ARCHITECTURE.md) · [Workflow](docs/WORKFLOW.md) · [Messages](docs/AGENT_COMMUNICATION.md) · [Design choices](docs/DESIGN_DECISIONS.md)
- [NVIDIA mapping](docs/NVIDIA_TECHNOLOGY_MAPPING.md) · [Digital twin](docs/DIGITAL_TWIN.md) · [Kit instructions](docs/OMNIVERSE_SETUP.md)
- [Model evaluation](docs/MODEL_EVALUATION.md) · [Tests](docs/TESTING.md) · [Deployment](docs/DEPLOYMENT.md) · [API](docs/API.md)
- [Limitations](docs/KNOWN_LIMITATIONS.md) · [Narration](docs/DEMO_SCRIPT.md) · [Captions](docs/demo/FactoryMind.srt)

The Python package under backend contains the simulator, event handlers, retrieval adapter and API. frontend/src contains the dashboard and scene. ml contains the training script and centroid artifact. knowledge contains original simulated procedures. omniverse contains a snapshot and Kit watcher. Tests and CI live in tests and .github/workflows.

## Optional inference

Use server-side environment variables from .env.example through your host or shell. The app does not automatically load local env files. Enable NVIDIA_API_KEY and one or both model identifiers only with authorized access. No live model is required. The system retains local policy on failure. Read the limitations before enabling metered endpoints.
