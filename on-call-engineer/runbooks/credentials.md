# Database credentials

Signs: DatabaseDown while db is running; 'password authentication failed' in orders logs.
Check: recent changes to orders configuration.
Fix: restore_orders_config.
Verify: health is OK, a test order succeeds, alerts clear.
