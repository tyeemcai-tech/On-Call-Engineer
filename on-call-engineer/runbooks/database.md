# Database unavailable

Signs: DatabaseDown, 503 from checkout.
Check: container status of db. If db is running, read orders errors and see the credentials runbook.
Fix: start_db, only if db is stopped.
Verify: health is OK, a test order succeeds, alerts clear.
