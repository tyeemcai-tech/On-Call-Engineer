"""Shared Docker helpers."""
import pathlib, subprocess, time

ROOT = pathlib.Path(__file__).parent
ENV = ROOT / "deploy.env"


def compose(*args):
    cmd = ["docker", "compose"]
    if ENV.exists():
        cmd += ["--env-file", str(ENV)]
    r = subprocess.run(cmd + list(args), cwd=ROOT, capture_output=True,
                       encoding="utf-8", errors="replace", timeout=120)
    if r.returncode:
        raise RuntimeError(r.stderr.strip())
    return r.stdout


def set_setting(key, value=None):
    """Change one orders setting (None restores the default) and redeploy."""
    lines = ENV.read_text().splitlines() if ENV.exists() else []
    lines = [l for l in lines if not l.startswith(key + "=")]
    if value:
        lines.append(f"{key}={value}")
    ENV.write_text("\n".join(lines) + "\n")
    with open(ROOT / "changes.log", "a") as f:
        what = f"release set to {value or 'v1'}" if key == "ORDERS_RELEASE" else "database configuration updated"
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())} orders: {what}\n")
    compose("up", "-d", "--no-deps", "orders")
