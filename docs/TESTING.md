# Verification
Install pytest, usd-core, ruff and playwright in addition to runtime packages. Run the following commands from the root with the app built.
~~~sh
ruff check --select F,E9 backend tests ml
python -m pytest -q
python -m playwright install chromium
uvicorn backend.main:app --port 8111
~~~
In a second terminal run `python tests/browser.py`. APP overrides the URL. CHROME overrides the executable. CAPTURE=1 writes viewport images to /tmp.

Local run completed with 14 passing tests covering five fault types, replay, rejection, expiry, repeat faults, normal operation, retrieval, session isolation, optional inference failure, failed recovery, duplicate injections and OpenUSD parsing. Chromium exercised approval, rejection, refresh and seven viewport widths from 360 to 1920 pixels. The remote WebGL session reached the approval gate. A separate public browser run with WebGL disabled passed approval, rejection and reload. The production TypeScript build passed. Docker was built by Render. [Hosted verification history](https://github.com/anilkumargadi27-hub/Agentic-AI-Orchestration-System-/actions) includes the Docker and browser jobs.
