# Bad release

Signs: HighErrorRate with 500s while the database is healthy.
Check: orders errors and recent release changes.
Fix: rollback_orders.
Verify: health is OK, a test order succeeds, alerts clear.
