import asyncio

from trading_system.integration.simulation import run_simulation


if __name__ == "__main__":
    print(asyncio.run(run_simulation(30)))
