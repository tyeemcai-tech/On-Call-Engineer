# Orders service down

Signs: ServiceDown for orders, 502 from web.
Check: container status of orders.
Fix: start_orders if stopped; restart_orders if running but unresponsive.
Verify: health is OK, a test order succeeds, alerts clear.
