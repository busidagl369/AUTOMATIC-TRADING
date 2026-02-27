# Deployment Guide

## Local / VPS topology
- Python brain process (tiers 01, 02, 03, 05)
- MT5 terminal process (tier 04 EA)
- ZeroMQ broker endpoints for all topics
- JSON log collector

## Startup sequence
1. Start messaging endpoints.
2. Start Python data/prediction/planner/ratchet services.
3. Attach MT5 EA and bridge to execution topic.
4. Run simulation dry-run before live routing.

## Safety checklist
- Verify spread/slippage limits.
- Enable news blackout integration.
- Validate broker reconciliation heartbeat.
- Confirm prediction-id drift checks are green.
