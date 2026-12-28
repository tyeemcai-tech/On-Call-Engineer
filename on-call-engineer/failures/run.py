import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
from ops import compose, set_setting

CASES = {  # name: (break, reset, expected cause)
    "db_down": (lambda: compose("stop", "db"), lambda: compose("start", "db"),
                "database container stopped"),
    "orders_down": (lambda: compose("stop", "orders"), lambda: compose("start", "orders"),
                    "orders container stopped"),
    "bad_password": (lambda: set_setting("ORDERS_DB_URL", "postgresql://shop:wrong@db:5432/shop"),
                     lambda: set_setting("ORDERS_DB_URL"), "wrong database password in orders"),
    "bad_release": (lambda: set_setting("ORDERS_RELEASE", "v2"),
                    lambda: set_setting("ORDERS_RELEASE"), "faulty orders release v2"),
}

if len(sys.argv) != 3 or sys.argv[1] not in ("break", "reset") or sys.argv[2] not in CASES:
    sys.exit(f"usage: python failures/run.py break|reset {'|'.join(CASES)}")
CASES[sys.argv[2]][0 if sys.argv[1] == "break" else 1]()
print("done")
