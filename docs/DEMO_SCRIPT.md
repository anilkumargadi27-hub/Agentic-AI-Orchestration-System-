# FactoryMind AI • narrated walkthrough

Synthetic English narration recorded with Flite. All telemetry is simulated.

0 | Welcome to Factory Mind. This smart factory demonstration connects twelve simulated machines across four production areas.
9 | The three dimensional floor is interactive. Selecting a machine connects the equipment on screen to its current sensor data.
20 | Let's simulate a cooling problem in the first machining center. I'll start an overheating scenario.
29 | As the motor heats up, the monitor waits for sustained readings above the operating limit before raising an incident.
38 | Here the agents exchange structured messages. The predictor uses temperature, vibration and pressure to classify the fault. The risk score is a heuristic, not a probability.
52 | The decision agent searches a local maintenance manual. Each recommendation carries its sources, so an operator can inspect the guidance alongside the evidence.
64 | The coordinator holds the action for approval. In this case, the machine has exceeded its temperature limit, and the proposed response is to reduce load and cool the motor.
78 | I review the affected machine and confirm this specific action. The server checks the incident revision before execution.
87 | The workload drops to twenty eight percent. The system waits for three stable readings before closing the incident.
97 | The incident history retains the work order, decision and supporting measurements for future maintenance reviews.
108 | Now I trigger a shared cooling failure. The agents group three affected machines into a single recommendation.
117 | This time I request supervisor inspection and reject the proposed stop. The incident escalates without executing the command.
130 | The prototype runs locally with optional NVIDIA inference. The browser uses Three J S. Open U S D exports carry the machine states into a separate Omniverse workflow.
144 | That completes the demonstration of Factory Mind. Thank you for watching.
