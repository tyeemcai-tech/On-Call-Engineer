"""Read-only tools. Nothing here can change the shop."""
import json, pathlib, re, sys, urllib.parse, urllib.request
ROOT = pathlib.Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))
from ops import compose

PROM = "http://127.0.0.1:9090/api/v1/"


def redact(text):
    text = re.sub(r"(postgresql://[^:\s]+:)[^@\s]+@", r"\1***@", text)
    return re.sub(r"sk-[A-Za-z0-9_-]{8,}", "***", text)


def prom(path):
    with urllib.request.urlopen(PROM + path, timeout=10) as r:
        return json.load(r)["data"]


def get_alerts():
    return json.dumps([{"name": a["labels"]["alertname"], "state": a["state"],
                        "labels": a["labels"]} for a in prom("alerts")["alerts"]])


def get_logs(service, minutes=5, contains=""):
    if service not in ("web", "orders", "db"):
        return "unknown service"
    out = compose("logs", "--no-color", "--since", f"{int(minutes)}m", service)
    lines = [l for l in out.splitlines()
             if " INFO:  " not in l and contains.lower() in l.lower()]
    return redact("\n".join(lines[-40:])) or "no matching lines"


def query_metrics(promql):
    return json.dumps(prom("query?query=" + urllib.parse.quote(promql))["result"])[:4000]


def container_status():
    return compose("ps", "-a", "--format", "table {{.Service}}\t{{.State}}\t{{.Status}}")


def recent_changes():
    f = ROOT / "changes.log"
    return "\n".join(f.read_text().splitlines()[-10:]) if f.exists() else "none recorded"


def read_runbook(name=""):
    books = {p.stem: p for p in (ROOT / "runbooks").glob("*.md")}
    return books[name].read_text() if name in books else "available: " + ", ".join(books)


def schema(tool_name, description, required=(), **props):
    return {"name": tool_name, "description": description, "input_schema": {
        "type": "object", "properties": props, "required": list(required)}}


S = {"type": "string"}
SCHEMAS = [
    schema("get_alerts", "Active alerts."),
    schema("get_logs", "Recent log lines. service: web, orders or db.", ["service"],
           service=S, minutes={"type": "integer"}, contains=S),
    schema("query_metrics", "Instant PromQL query (db_up, up, http_requests_total).",
           ["promql"], promql=S),
    schema("container_status", "State of every container."),
    schema("recent_changes", "Recent release and configuration changes."),
    schema("read_runbook", "Read a runbook. Empty name lists them.", name=S),
]
FUNCS = {f.__name__: f for f in (get_alerts, get_logs, query_metrics,
         container_status, recent_changes, read_runbook)}
