# One simulation per browser
![System](architecture.svg)

Each HttpOnly cookie identifies an isolated plant. A single async process advances each plant, one generation of FIFO messages per tick. The API sends snapshots about once per second through client polling. Rendering never decides whether a machine is safe. The 60-reading windows, 80 incidents and 150 messages bound the state. SQLite periodically checkpoints the plant and pending messages. Sessions idle for 15 minutes expire. Memory is limited to 64 active plants.

Dashed edges include optional hosted inference, external Kit and proposed extensions. See [mapping](NVIDIA_TECHNOLOGY_MAPPING.md).
