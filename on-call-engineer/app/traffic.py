import random, time
import httpx

while True:
    try:
        httpx.post("http://web:8000/checkout", timeout=10,
                   json={"item": random.choice(["mug", "shirt", "cap"]), "quantity": 1})
    except httpx.HTTPError as e:
        print("traffic error:", repr(e))
    time.sleep(1)
