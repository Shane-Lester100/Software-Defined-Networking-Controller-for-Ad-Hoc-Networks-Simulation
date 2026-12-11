# Software-Defined Networking Simulation for Ad Hoc Networks

A simulation of routing in ad hoc wireless networks where the control logic lives in software, built to test how routes hold up across millions of generated test cases. It accompanies an academic paper I wrote ([networking_advance_paper.pdf](networking_advance_paper.pdf)).

## What it does
- Builds random network topologies: 1 to 8 base stations, each with its own user devices, across a configurable number of channels.
- Finds every node reachable from a given node, and the route between any source and destination.
- Runs large batches of simulated queries and reports system-level metrics.
- Shows the network graph and the results in a web dashboard.

## How it's built

| Layer | Tech | Where |
|---|---|---|
| Simulation engine | Python: graph, grid, channel, priority-queue and stats modules | `backend/network_simulator/application_logic` |
| API | Django REST API, SQLite | `backend/` |
| Dashboard | React (webpack, Babel) | `App/` |

## Run it
1. Start the backend: `cd backend && ./run_backend.sh`
2. Start the dashboard: `cd App && npm install && npm start`
3. Open the demo in Chrome: `./open_browser_for_demo.sh`

To debug the engine without the UI, run `python network_simulation_entry_point.py` from `application_logic`. It has a manual mode for single queries and a metrics mode that prints a full report.

## Background
Built during my computer science degree at Hunter College. The paper covers the motivation, the routing approach and the findings from the simulation runs.
