import os
import psycopg
from fastapi import HTTPException
from prometheus_client import Gauge
from pydantic import BaseModel, Field
from common import create_app

app, log = create_app("orders")
DATABASE_URL = os.environ["DATABASE_URL"]


def connect():
    return psycopg.connect(DATABASE_URL, connect_timeout=2)


def db_is_up() -> int:
    try:
        with connect() as conn:
            conn.execute("SELECT 1")
        return 1
    except psycopg.Error:
        return 0


Gauge("db_up", "1 if the database answers").set_function(db_is_up)


class Order(BaseModel):
    item: str = Field(min_length=1, max_length=50)
    quantity: int = Field(gt=0, le=100)


@app.get("/health")
def health():
    if not db_is_up():
        raise HTTPException(503, "database unavailable")
    return {"status": "ok"}


@app.post("/orders", status_code=201)
def create(order: Order):
    if os.getenv("RELEASE") == "v2":  # deliberately faulty demo release
        log("error", "order_failed", release="v2", error="KeyError: 'price'")
        raise HTTPException(500, "internal error")
    try:
        with connect() as conn:
            row = conn.execute(
                "INSERT INTO orders (item, quantity) VALUES (%s, %s) RETURNING id",
                (order.item, order.quantity)).fetchone()
    except psycopg.Error as e:
        log("error", "db_error", error=str(e).strip())
        raise HTTPException(503, "database unavailable")
    return {"id": row[0]}
