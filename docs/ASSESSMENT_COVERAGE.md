# Evidence index

See [test results](TESTING.md) and [integration boundaries](NVIDIA_TECHNOLOGY_MAPPING.md).

ID | Requirement | Verification | Source | Status
---|---|---|---|---
A01 | Monitoring|Inject heat and inspect two sustained deviations | [backend/engine.py](../backend/engine.py) | Implemented
A02 | Prediction|Inspect the trend and risk index | [backend/engine.py](../backend/engine.py) | Implemented
A03 | Decision|Find T01 in the evidence | [backend/engine.py](../backend/engine.py) | Implemented
A04 | Coordination|Follow the incident trace | [backend/engine.py](../backend/engine.py) | Implemented
A05 | Abnormality|Run a scenario | [backend/engine.py](../backend/engine.py) | Implemented
A06 | Messages|Expand the agent event log | [backend/engine.py](../backend/engine.py) | Implemented
A07 | Recommendation|Inspect the proposed load reduction | [backend/engine.py](../backend/engine.py) | Implemented
A08 | Alert|Watch the critical asset | [backend/engine.py](../backend/engine.py) | Implemented
A09 | Approval|Approve or reject the action | [backend/engine.py](../backend/engine.py) | Implemented
A10 | Twin|Select a highlighted machine | [frontend/src/twin.tsx](../frontend/src/twin.tsx) | Implemented
A11 | NIM|Review optional API routing | [docs/NVIDIA_TECHNOLOGY_MAPPING.md](../docs/NVIDIA_TECHNOLOGY_MAPPING.md) | Adapter only, runtime unverified
A12 | NeMo|Review evaluation design | [docs/NVIDIA_TECHNOLOGY_MAPPING.md](../docs/NVIDIA_TECHNOLOGY_MAPPING.md) | Design
A13 | Nemotron|Inspect the advisory JSON contract | [docs/NVIDIA_TECHNOLOGY_MAPPING.md](../docs/NVIDIA_TECHNOLOGY_MAPPING.md) | Adapter only, runtime unverified
A14 | Embeddings|Inspect query and passage calls | [docs/NVIDIA_TECHNOLOGY_MAPPING.md](../docs/NVIDIA_TECHNOLOGY_MAPPING.md) | Adapter only, runtime unverified
A15 | Omniverse|Inspect snapshot watcher instructions | [docs/NVIDIA_TECHNOLOGY_MAPPING.md](../docs/NVIDIA_TECHNOLOGY_MAPPING.md) | Adapter only, runtime unverified
A16 | OpenUSD|Open the exported stage | [docs/NVIDIA_TECHNOLOGY_MAPPING.md](../docs/NVIDIA_TECHNOLOGY_MAPPING.md) | Implemented
A17 | Isaac Sim|Review robotics extension | [docs/NVIDIA_TECHNOLOGY_MAPPING.md](../docs/NVIDIA_TECHNOLOGY_MAPPING.md) | Design
A18 | Architecture|Inspect system diagram | [docs/architecture.svg](../docs/architecture.svg) | Implemented
A19 | Workflow|Inspect recovery branches | [docs/workflow.svg](../docs/workflow.svg) | Implemented
A20 | Technology mapping|Read integration boundaries | [docs/NVIDIA_TECHNOLOGY_MAPPING.md](../docs/NVIDIA_TECHNOLOGY_MAPPING.md) | Implemented
A21 | Prototype|Run the public app | [frontend/src/main.tsx](../frontend/src/main.tsx) | Implemented
A22 | Video|Play narrated recording | [docs/demo/FactoryMind-AI-Demo.mp4](../docs/demo/FactoryMind-AI-Demo.mp4) | Implemented
A23 | GitHub|Use README setup | [README.md](../README.md) | Implemented
A24 | Memory|Repeat the same fault after recovery | [frontend/src/main.tsx](../frontend/src/main.tsx) | Implemented
A25 | Retrieval|Search motor overheating | [backend/knowledge.py](../backend/knowledge.py) | Implemented
A26 | Coordination|Inject cooling failure | [frontend/src/main.tsx](../frontend/src/main.tsx) | Implemented
A27 | Twin synchronization|Verify state updates in browser | [frontend/src/twin.tsx](../frontend/src/twin.tsx) | Implemented
A28 | Human intervention|Reject an action and check escalation | [frontend/src/main.tsx](../frontend/src/main.tsx) | Implemented
A29 | Render|Open public URL | [render.yaml](../render.yaml) | Implemented
