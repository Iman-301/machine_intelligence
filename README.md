# Grid Cleaning Agent

Lightweight Python simulation of a reflex-based cleaning agent on a 10x10 grid with random dirt and obstacles.

## Overview
- Environment: `GridEnvironment` initializes a 10x10 grid with ~15% obstacles (`X`) and ~30% dirt (`D`).
- Agent: `ReflexCleaningAgent` follows simple rules: clean if dirty, move toward adjacent dirt, otherwise move randomly while avoiding obstacles and boundaries.
- Metrics: performance score, cells cleaned, total dirt, steps taken, cleaning percentage, and efficiency (cells cleaned per step).

## Requirements
- Python 3.10+
- numpy (`pip install numpy`)

## Quickstart
```bash
cd machine_intelligence
python grid_cleaning_agent.py
```
This runs 5 simulations (seeded 0-4) and prints per-run stats plus averages.

## Single Simulation With Visualization
The `demonstrate_single_simulation()` helper shows the grid every 10 steps.
1) Open `grid_cleaning_agent.py`.
2) In the `if __name__ == "__main__":` block, comment out `run_multiple_simulations(...)` and uncomment `demonstrate_single_simulation()`.
3) Run:
```bash
python grid_cleaning_agent.py
```
Press Enter when prompted to start; the agent view updates every 10 steps.

## Tuning
- `max_steps`: passed to `run_cleaning_simulation` or `run_multiple_simulations` to cap the episode length.
- `seed`: set for reproducible grid layouts.

## Notes on Scoring
- Cleaning a dirty cell: +10
- Moving to a new cell: -1
- Illegal move (boundary or obstacle): -5

## Possible Extensions
- Add memory of visited cells to reduce backtracking.
- Implement path planning (e.g., A*) to reach distant dirt patches.
- Use exploration/frontier strategies when no nearby dirt is detected.
- Track obstacle map and prefer cleaning clusters before wandering.
