# NVIDIA integration boundaries

| Technology | Data flow and rationale | Status and requirements |
|---|---|---|
| [NIM](https://docs.api.nvidia.com/nim/reference/nvidia-nemotron-3-nano-30b-a3b-infer) | backend/knowledge.py sends structured simulated evidence to hosted inference to keep GPU work off the web host | Optional, requires authorized key and model access. Timeout retains local policy. |
| Nemotron | Reviews policy choice against retrieved manuals and returns JSON action and explanation. Action mismatch discards response. | Client implemented. No live inference verified. Advisory only. |
| [NVIDIA embeddings](https://docs.api.nvidia.com/nim/reference/nvidia-nv-embedqa-e5-v5-infer) | Embed passages and query with same model, cosine rank and show secondary citations. Rebuild on demand for ten passages. | Optional hosted client, unverified. Local word counts run independently. |
| [NeMo Agent Toolkit](https://docs.nvidia.com/nemo/agent-toolkit/latest/improve-workflows/evaluate.html) | Wrap monitor and prediction as functions, expose read-only retrieval as a tool and replay incident traces to evaluate latency, retrieval relevance and policy compliance. Keep execution outside model tools. | Proposed evaluation layer. FIFO engine runs now. |
| [OpenUSD](https://openusd.org/release/) | backend/usd.py maps telemetry to portable Y-up prim hierarchy and display colors. | Generated USDA opens with usd-core. Simplified proxy geometry. |
| [Omniverse Kit](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.usd_docs/latest/Omni.USD.html) | Local bridge updates active stage by machine ID using exported snapshots. | Kit runtime required, untested. Web scene uses Three.js. |
| [Isaac Sim](https://docs.isaacsim.omniverse.nvidia.com/) | Replace procedural arm motion with a simulated articulation and translate joint sensor timestamps into monitor events. Validate simulated limits before enabling feedback. | Future GPU simulation only. |
