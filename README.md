<div align="center">

# Software-Defined Routing for Ad Hoc Wireless Networks

**A simulator that routes traffic around radio interference, with a live dashboard and a research paper**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-REST%20API-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-dashboard-61DAFB?logo=react&logoColor=black)
![Context](https://img.shields.io/badge/built-2019-555555)

</div>

In an ad hoc network, devices relay each other's traffic over shared radio channels, so every new route competes with the routes already running. This simulator puts the routing decisions in software. It builds random networks, picks a path and a channel for every hop that avoids interference at the lowest expected cost, and measures how routes behave as networks and channel counts grow. Across 4,200 seeded routing requests, the share that could be routed rose from 47.5% with 4 channels to 79.5% with 10. It accompanies my paper, [networking_advance_paper.pdf](networking_advance_paper.pdf).

## At a glance
| | |
|---|---|
| **Problem** | Route traffic between devices in a wireless network with no fixed infrastructure, where nearby transmissions on the same or adjacent channels interfere with each other. |
| **Approach** | Random topologies on a 10 x 10 grid, a depth-first search for candidate paths, a priority queue that tries the shortest paths first, and backtracking channel assignment that skips blocked channels and picks the least-loaded plan. |
| **Result** | 2,737 of 4,200 seeded requests routed (65.2%), rising steadily with the number of channels. A metrics run (840 requests across 168 random networks) takes about 18 seconds, and its statistics feed the dashboard's charts. |
| **Stack** | Python (NumPy), Django REST API, React dashboard (Cytoscape graph, react-vis charts) |
| **Context** | Built in 2019 during my computer science degree at Hunter College, alongside the paper. Re-run and documented in 2026. |

## How it works
```mermaid
flowchart LR
    A["Random network<br/>1 to 8 base stations,<br/>3 to 5 devices each"] --> B["Connectivity graph<br/>links within 2 cells"]
    B --> C["Candidate paths<br/>depth-first, up to 6 hops"]
    C --> D["Priority queue<br/>fewest hops first"]
    D --> E["Channel plan<br/>backtracking, skips blocked<br/>and adjacent channels"]
    E -->|"no plan"| D
    E -->|"plan found"| F["Commit route,<br/>mark channels busy"]
    F --> G["Hop and channel<br/>statistics"]
    G --> H["Dashboard charts"]
```
1. **Build a network.** Base stations are placed on a 10 x 10 grid at least 3 cells apart, and each gets its devices within 2 cells. Two devices within 2 cells of each other can talk directly.
2. **Model the channels.** Each of the 4 to 10 channels gets an exponentially distributed rate. A lower rate means the channel is less likely to be busy.
3. **Find candidate paths.** A depth-first search lists every path of up to 6 hops. A priority queue ranks them by hop count, and uses the channels already busy along each path to break ties.
4. **Assign channels.** For each candidate path, a backtracking search gives every hop a channel, skipping any channel (and its two neighbors) already in use within range. It keeps the plan with the lowest total rate. If no plan works, the next path is tried.
5. **Commit and measure.** The route's channels are marked busy at each device, so later routes have to work around them. Every route's hops and channel switches are recorded against the number of devices and channels.

## Results
**Channel sweep.** 5 seeded runs of the metrics sweep: 24 network sizes (3 to 40 devices) x 7 channel counts x 5 random requests.

| Channels | Requests | Routed | Share routed | Mean hops |
|---:|---:|---:|---:|---:|
| 4 | 600 | 285 | 47.5% | 1.74 |
| 5 | 600 | 319 | 53.2% | 1.91 |
| 6 | 600 | 374 | 62.3% | 1.74 |
| 7 | 600 | 403 | 67.2% | 1.84 |
| 8 | 600 | 437 | 72.8% | 1.94 |
| 9 | 600 | 442 | 73.7% | 2.00 |
| 10 | 600 | 477 | 79.5% | 2.00 |
| **All** | **4,200** | **2,737** | **65.2%** | |

Every extra channel makes more requests routable, because there's more room to avoid interference. A request fails when no path of 6 hops or fewer has a conflict-free channel plan. To reproduce the table, run `python channel_sweep.py`, added in 2026. Results repeat exactly from run to run.

**Charts in the dashboard.** The statistics engine holds the other variables constant and plots hops and channel switches against the number of channels and the number of devices. That gives four charts, on the dashboard's stats page.

## Quick start
Run in December 2026 with Python 3.10, Django 3.2 and Node 22.
```bash
git clone https://github.com/Shane-Lester100/Software-Defined-Networking-Controller-for-Ad-Hoc-Networks-Simulation.git
cd Software-Defined-Networking-Controller-for-Ad-Hoc-Networks-Simulation
python -m venv venv && source venv/bin/activate
pip install "django>=3.2,<4" django-cors-headers numpy
cd backend && ./run_backend.sh        # REST API on http://127.0.0.1:8081
```
In a second terminal, start the dashboard. Webpack 4 needs the legacy OpenSSL flag on Node 17 and later.
```bash
cd App && npm install
NODE_OPTIONS=--openssl-legacy-provider npm start   # opens http://localhost:8080
```
Engine only, without the UI:
```bash
cd backend/network_simulator/application_logic
echo Y | python network_simulation_entry_point.py   # one metrics run: each routed request plus a JSON report
python channel_sweep.py                             # the channel table above, about 2.5 minutes
```

| Endpoint (`/network_simulator/...`) | What it does |
|---|---|
| `init_sim/<devices per base station>/<channels>` | Builds a random network, for example `init_sim/3,4,5/6`. |
| `route_data/<source>/<destination>` | Routes one request and assigns its channels. |
| `get_reachable_nodes/<device>` | Lists the devices reachable from a device. |
| `collect_stats/` | Returns the statistics behind the charts. |
| `run_many_simulations/` | Runs a full metrics sweep. |
| `reset/` | Clears the network. |

## Project structure
```text
├── backend/
│   ├── run_backend.sh                 # starts the Django API on port 8081
│   └── network_simulator/
│       ├── views.py, urls.py          # REST endpoints
│       └── application_logic/
│           ├── grid.py                # random topologies on a 10 x 10 grid
│           ├── graph.py               # connectivity, candidate paths, committing routes
│           ├── channel.py             # channel rates and backtracking channel assignment
│           ├── priority_queue.py      # ranks paths and channel plans
│           ├── stat_manager.py        # hop and channel-switch statistics
│           ├── network_simulation_entry_point.py  # API facade, CLI and metrics mode
│           └── channel_sweep.py       # seeded channel sweep (added in 2026)
├── App/                               # React dashboard: network graph and charts
└── networking_advance_paper.pdf       # the accompanying paper
```

## Design decisions
- **Routing in software.** Keeping the path and channel decisions in one engine, apart from the devices, made it possible to test routing policies directly and reproduce them.
- **Interference as a hard constraint.** A channel is off-limits anywhere it's already in use within range, and so are its two neighbors, so a committed route never collides with an earlier one.
- **Rank first, then assign.** Sorting paths by hop count means the expensive channel search starts with the shortest paths and stops at the first one that works.
- **Measure what changes.** The statistics hold two variables constant at a time, so each chart isolates one effect: more channels, or more devices.

## What I'd do next
- Release channels when a route ends, to model traffic over time instead of a network that only fills up.
- Replace the exhaustive path and channel search with a heuristic that scales past 40 devices.
- Add the metrics sweep to automated tests, with fixed seeds.

---
<sub>Built by <b>Shane Lester</b>, data analytics director building AI products for pricing, billing and data quality. <a href="https://www.linkedin.com/in/shane-l">LinkedIn</a> · <a href="https://github.com/Shane-Lester100">GitHub</a></sub>

<details>
<summary><b>Original README (2019)</b></summary>

# Software Designed Networking Controller for Ad Hoc Networks: Simulation

This application provides a simulation of ad hoc networking protocols defined at the software level with a frontend data dashboard and a backend that runs millions of tests and generates data points on findings.

It accompanies an academic paper I wrote. 

To run this application open a google chrome browser with the `open_browser_for_demo.sh` the script, run the `run_backend.sh` script, and run the command  `npm start`.

This academic paper that accompanies this application is [here](networking_advance_paper.pdf).


</details>
