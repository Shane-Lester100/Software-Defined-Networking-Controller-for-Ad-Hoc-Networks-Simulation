"""Channel sweep: how the number of radio channels affects routing.

Runs the same sweep as metrics mode (24 network sizes x 7 channel counts x
5 random queries), repeated over several seeded runs, and reports the share
of queries that could be routed and the average hops per routed query.

Run from this folder:  python channel_sweep.py [runs]
"""
import json
import os
import random
import sys
from collections import defaultdict

# Python randomizes set ordering per process; fix it so results repeat.
if os.environ.get("PYTHONHASHSEED") != "0":
    os.environ["PYTHONHASHSEED"] = "0"
    os.execv(sys.executable, [sys.executable] + sys.argv)

import numpy

import graph
import grid
from network_simulation_entry_point import NetworkSimulationEntryPoint

CHANNELS = [4, 5, 6, 7, 8, 9, 10]
QUERIES_PER_NETWORK = 5


def main(runs: int = 5) -> None:
    attempts = defaultdict(int)
    routed = defaultdict(int)
    hops = defaultdict(list)
    sizes = [[n] * i for n in (3, 4, 5) for i in range(1, 9)]
    for seed in range(runs):
        random.seed(seed)
        numpy.random.seed(seed)
        for bs_list in sizes:
            for chan in CHANNELS:
                sim = NetworkSimulationEntryPoint()
                sim._entry_grid = grid.Grid(bs_list)
                sim.entry_graph = graph.RoutingSystemMasterGraph(
                    sim._entry_grid.device_data, sim._entry_grid.TRANSMISSION_RADIUS, chan)
                for _ in range(QUERIES_PER_NETWORK):
                    attempts[chan] += 1
                    sources = [n for n, v in sim.entry_graph.graph.items() if v[1]]
                    if not sources:
                        continue
                    src = random.choice(sources)
                    dst = random.choice(sim.entry_graph.get_reachable_nodes(src))
                    route = json.loads(sim.retrieve_query_results_as_json(src, dst))
                    if route:
                        routed[chan] += 1
                        hops[chan].append(len(route) - 1)
    total_a, total_r = sum(attempts.values()), sum(routed.values())
    print(f"{runs} runs, {total_a} queries, {total_r} routed ({100 * total_r / total_a:.1f}%)\n")
    print("channels | queries | routed | share  | mean hops")
    for chan in CHANNELS:
        share = 100 * routed[chan] / attempts[chan]
        mean_hops = sum(hops[chan]) / len(hops[chan])
        print(f"{chan:8d} | {attempts[chan]:7d} | {routed[chan]:6d} | {share:5.1f}% | {mean_hops:.2f}")


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 5)
