# Institutional Multi-Tier AI Trading System

Production-oriented implementation of a five-tier architecture:

1. **Tier 01 Data Engine** (`src/trading_system/tier01_data`)
2. **Tier 02 Prediction Engine** (`src/trading_system/tier02_prediction`)
3. **Tier 03 Trade Planner** (`src/trading_system/tier03_planner`)
4. **Tier 04 Execution Engine** (`src/trading_system/tier04_execution` + `mql5/Tier04_ExecutionEngine.mq5`)
5. **Tier 05 Ratchet Exit Manager** (`src/trading_system/tier05_ratchet`)

## Core properties
- Async data ingestion and synchronization
- Strict JSON packet contracts via pydantic schemas
- Deterministic streaming transforms
- Prediction-ID synchronization across planner/execution/exit
- Fault-tolerant connector patterns and reconnect hooks
- Docker-ready project structure

## Run simulation
```bash
python -m pip install -e .
python scripts/run_simulation.py
```

## Tests
```bash
pytest
```

## Messaging contract
See `src/trading_system/common/schemas.py` for:
- `MarketFeaturePacket`
- `PredictionPacket`
- `TradePlanPacket`
- `ExecutionStatePacket`
- `ExitStatePacket`
