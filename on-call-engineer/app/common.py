import json, logging, time
from fastapi import FastAPI, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, generate_latest

REQUESTS = Counter("http_requests_total", "HTTP requests", ["service", "status"])


def create_app(service: str):
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logger = logging.getLogger(service)

    def log(level: str, event: str, **fields):
        logger.log(getattr(logging, level.upper()), json.dumps(
            {"time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "level": level, "service": service, "event": event, **fields}))

    app = FastAPI()

    @app.middleware("http")
    async def record(request: Request, call_next):
        start = time.time()
        response = await call_next(request)
        if request.url.path not in ("/metrics", "/health"):
            REQUESTS.labels(service, str(response.status_code)).inc()
            log("info", "request", path=request.url.path,
                status=response.status_code,
                ms=round((time.time() - start) * 1000))
        return response

    @app.get("/metrics")
    def metrics():
        return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    return app, log
