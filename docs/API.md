# API quick reference
The same-origin client first GETs /api/v1/factory, retaining the plant cookie. GET /api/v1/knowledge?q=overheating returns cited passages. GET /api/v1/digital-twin/export downloads the current stage. GET /api/v1/digital-twin/state returns the same snapshot as factory. Health and readiness are /health and /ready.

POST /api/v1/command requires application/json, X-Demo set to 1 and the session cookie. Examples follow.

~~~json
{"op":"trigger","idx":0,"kind":"heat"}
~~~
~~~json
{"op":"approve","id":"replace with current case ID","version":1}
~~~

Use reject with an optional reason, pause to toggle the clock, speed with 1, 2 or 4, or reset to clear the session. Invalid input returns 422. Stale or conflicting operations return 409. Requests beyond the per-session rate limit return 429.
