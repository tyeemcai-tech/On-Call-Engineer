# AI on-call engineer (demo)

A learning project. An AI agent investigates failures in a small demo shop, explains the
likely cause with evidence, proposes one fix, waits for your approval, applies it, checks
the result and writes an incident report.

## Parts

- Shop: `web` (port 8080) -> `orders` -> Postgres `db`
- `traffic`: sends a test order about every second
- Prometheus (port 9090): alerts `ServiceDown`, `DatabaseDown`, `HighErrorRate`
- `agent/`: the investigation loop (`main.py`) and its read-only tools (`tools.py`)
- `runbooks/`: short notes the agent can read
- `failures/run.py`: breaks and resets the shop. The agent has no tool to read it
- `ops.py`: Docker commands shared by the agent and the failure script

## Setup (Windows PowerShell)

You need Docker running, Python and an Anthropic API key with a spending limit.
Run everything from this folder.

    python -m venv .venv
    .venv\Scripts\python -m pip install -r requirements-agent.txt
    $env:ANTHROPIC_API_KEY = "your-key"
    docker compose up -d --build
    docker compose ps

Send one test order:

    Invoke-RestMethod -Method Post -Uri http://localhost:8080/checkout -ContentType "application/json" -Body '{"item":"mug","quantity":1}'

Alerts: http://localhost:9090/alerts (all inactive when healthy)

## Run one incident

    .venv\Scripts\python failures\run.py break db_down

Wait until an alert shows Firing (up to about a minute), then:

    .venv\Scripts\python agent\main.py

The agent prints what it checked and its diagnosis. It changes nothing unless you type `yes`.
If you reject the fix, or it doesn't work, reset by hand:

    .venv\Scripts\python failures\run.py reset db_down

Wait for the alerts to clear before the next case.

| Case | What breaks | Expected fix |
|---|---|---|
| `db_down` | database container stopped | `start_db` |
| `orders_down` | orders container stopped | `start_orders` |
| `bad_password` | orders gets a wrong database password | `restore_orders_config` |
| `bad_release` | orders runs a faulty release, v2 | `rollback_orders` |

## What is enforced, and what isn't

- The agent's tools only read. The only changes are the actions listed in `agent/main.py`
  (the four above and `restart_orders`), each run after you approve it.
- An approval is cancelled if container states or `deploy.env` changed while you decided.
- Recovery is checked by code: health check, test order and no active alerts.
- Evidence not found word for word in tool output is listed as `unverified_evidence`.
  It does not block the action, so read it before approving.
- Limits: 10 model turns, and the loop stops after passing 60,000 tokens. Writing the
  report is one more call. These are not a money limit.
- Logs, metrics and runbook text are sent to the model API. Use demo data only.

## Output

- `traces/`: every tool call and result, the decision and the check, as JSON
- `reports/`: the incident report. It is written by the model, so compare it with the trace

## Not built yet

- No scoring script. Record results by hand.
- The runbooks describe these four cases closely, so passing them does not show the agent
  can handle a failure it has no runbook for.

## Everyday commands

    docker compose logs --tail 50 web orders
    docker compose down        # add -v to erase the database

`bad_password` and `bad_release` are stored in `deploy.env`. A plain `docker compose up`
ignores that file and can undo the break.
