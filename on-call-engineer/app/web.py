import os
import httpx
from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from common import create_app

app, log = create_app("web")
ORDERS_URL = os.environ["ORDERS_URL"]


def call_orders(method: str, path: str, **kwargs):
    try:
        r = httpx.request(method, ORDERS_URL + path, timeout=5, **kwargs)
    except httpx.HTTPError as e:
        log("error", "orders_unreachable", error=repr(e))
        raise HTTPException(502, "orders service unreachable")
    return JSONResponse(r.json(), status_code=r.status_code)


@app.get("/health")
def health():
    return call_orders("GET", "/health")


@app.post("/checkout")
async def checkout(request: Request):
    body = await request.body()
    return call_orders("POST", "/orders", content=body,
                       headers={"content-type": "application/json"})
