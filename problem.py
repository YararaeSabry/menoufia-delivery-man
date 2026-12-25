"""
problem.py - Yara: Problem Definition (main problem & idea)
------------------------------------------
This file defines the delivery problem ONCE, so all five search
algorithms work on exactly the same map:

    * Initial state : Shebin El-Kom (the main warehouse)
    * Goal state    : the destination city chosen by the user
    * State space   : the 10 cities below
    * Actions       : drive along a road to a neighbouring city
    * Path cost     : sum of the road distances (simulated km)

The road costs are approximate / simulated values for teaching.
To change a distance, edit ONE number in ROADS and every algorithm
(and the GUI) will use the new value automatically.
"""

import math

# The delivery man always starts at the warehouse.
START = "Shebin El-Kom"

# City positions on a simple 100 x 100 map.
# x grows to the east (right), y grows to the south (down).
# The layout is geographically sensible, not an exact survey map.
CITIES = {
    "Shebin El-Kom":   (58, 38),   # main warehouse, centre-east
    "Tala":            (38, 18),   # north
    "Berket El-Sabaa": (72, 20),   # north-east
    "Quesna":          (88, 42),   # east
    "El-Bagour":       (68, 64),   # south-east of Shebin
    "Sers El-Layan":   (44, 58),   # south-west of Shebin
    "Menouf":          (32, 62),   # west of Sers El-Layan
    "El-Shohada":      (28, 34),   # north-west
    "Ashmoun":         (46, 88),   # south
    "Sadat City":      (7, 72),    # far west (desert road)
}

# Roads as (city_a, city_b, cost_in_simulated_km).
# Roads can be driven in both directions.
# The order of this list also fixes the order in which neighbours are
# generated, which makes BFS / DFS results easy to trace by hand.
ROADS = [
    ("Shebin El-Kom", "Tala",            20),
    ("Shebin El-Kom", "Berket El-Sabaa", 15),
    ("Shebin El-Kom", "Quesna",          21),
    ("Shebin El-Kom", "El-Bagour",       18),
    ("Shebin El-Kom", "Sers El-Layan",   16),
    ("Shebin El-Kom", "El-Shohada",      19),
    ("Tala",          "Berket El-Sabaa", 24),
    ("Tala",          "El-Shohada",       13),
    ("Berket El-Sabaa", "Quesna",        19),
    ("Quesna",        "El-Bagour",       21),
    ("El-Bagour",     "Ashmoun",         23),
    ("Ashmoun",       "Sadat City",      45),
    ("Sers El-Layan", "Menouf",           8),
    ("Sers El-Layan", "Ashmoun",         21),
    ("Menouf",        "Ashmoun",         20),
    ("Menouf",        "El-Shohada",       20),
    ("El-Shohada",    "Sadat City",      34),
    ("Menouf",        "Sadat City",       38),
]

# Build the graph (adjacency list) from ROADS:
# GRAPH["Shebin El-Kom"] -> [("Tala", 20), ("Berket El-Sabaa", 15), ...]
GRAPH = {}
for city in CITIES:
    GRAPH[city] = []
for city_a, city_b, cost in ROADS:
    GRAPH[city_a].append((city_b, cost))
    GRAPH[city_b].append((city_a, cost))

# Every city except the warehouse can be a delivery destination.
DESTINATIONS = []
for city in CITIES:
    if city != START:
        DESTINATIONS.append(city)


def heuristic(city, goal):
    """h(n): estimated remaining distance from city to goal.

    We use the straight-line (Euclidean) distance on the map,
    scaled to kilometres. A straight line is never longer than
    the real road route, so h(n) never overestimates the true
    remaining cost: the heuristic is ADMISSIBLE. That is exactly
    the condition A* needs to guarantee an optimal path.
    """
    x1, y1 = CITIES[city]
    x2, y2 = CITIES[goal]
    straight_line = math.hypot(x2 - x1, y2 - y1)
    return round(0.62 * straight_line, 1)


def road_cost(city_a, city_b):
    """Return the cost of the direct road between two cities."""
    for neighbour, cost in GRAPH[city_a]:
        if neighbour == city_b:
            return cost
    return None  # no direct road


def path_cost(path):
    """Total travel cost of a path = sum of its road costs."""
    total = 0
    for i in range(len(path) - 1):
        total += road_cost(path[i], path[i + 1])
    return total



# ------------------------------------------------------------------
# Multi-order delivery (extra feature)
#
# The user picks several order cities and one algorithm.
# There is no single final city: the goal is to deliver every
# order, then finish wherever the last delivery is.
#
# How it works, in plain words:
#   1. Every leg (city -> next city) is one normal search with
#      the algorithm the user chose: BFS, DFS, UCS, Greedy or A*.
#   2. A* also tries EVERY visiting order (up to 6 orders) and
#      keeps the cheapest total route.
#   3. The other algorithms go to the nearest remaining order
#      first, one leg at a time.
# ------------------------------------------------------------------
from itertools import permutations


def join_legs(legs):
    """Join the leg results into one full route for the GUI."""
    full_path = []
    full_explored = []
    total_cost = 0
    leg_details = []

    for leg in legs:
        # Explored cities and cost simply add up over the legs.
        full_explored = full_explored + leg["explored"]
        total_cost = total_cost + leg["cost"]

        # Join the paths without repeating the joining city.
        if full_path == []:
            full_path = leg["path"]
        else:
            full_path = full_path + leg["path"][1:]

        # Remember each leg so the Details screen can show it.
        first_city = leg["path"][0]
        last_city = leg["path"][-1]
        leg_details.append({
            "from": first_city,
            "to": last_city,
            "path": leg["path"],
            "cost": leg["cost"],
            "explored": leg["explored"],
            "h_start": heuristic(first_city, last_city),
        })

    return {
        "path": full_path,
        "explored": full_explored,
        "cost": total_cost,
        "edges": len(full_path) - 1,
        "legs": leg_details,
    }


def plan_deliveries(start, orders, search, try_all_orders=False):
    """Plan one route that delivers to every city in orders.

    search is one algorithm function: bfs, dfs, ucs, greedy or astar.
    An order in the start city is already delivered, so we skip it.
    The result is the usual dictionary, plus "stops" (the order
    cities in visiting order) and "legs" (details per leg).
    """
    # Step 1: clean the order list (no repeats, no start city).
    remaining = []
    for city in orders:
        if city != start and city not in remaining:
            remaining.append(city)

    if remaining == []:
        return {"path": [start], "explored": [start], "cost": 0,
                "edges": 0, "stops": [], "legs": []}

    # Step 2 (A* only): try every visiting order, keep the cheapest.
    if try_all_orders and len(remaining) <= 6:
        best_total = None
        best_order = None
        best_legs = None
        orders_tried = 0

        for order in permutations(remaining):
            orders_tried = orders_tried + 1
            legs = []
            here = start
            total = 0
            for city in order:
                leg = search(here, city)   # one leg with A*
                legs.append(leg)
                total = total + leg["cost"]
                here = city
            if best_total is None or total < best_total:
                best_total = total
                best_order = order
                best_legs = legs

        result = join_legs(best_legs)
        result["stops"] = list(best_order)
        result["orders_tried"] = orders_tried
        return result

    # Step 3 (other algorithms): nearest remaining order first.
    legs = []
    stops = []
    here = start

    while remaining:
        # Search from here to every remaining order city, and
        # remember the cheapest leg we find.
        best_city = None
        best_leg = None
        for city in remaining:
            leg = search(here, city)       # one leg, chosen algorithm
            if best_leg is None or leg["cost"] < best_leg["cost"]:
                best_city = city
                best_leg = leg

        legs.append(best_leg)
        here = best_city

        # Every order city on this leg's path is now delivered,
        # including cities we only passed through.
        for city in best_leg["path"]:
            if city in remaining:
                remaining.remove(city)
                stops.append(city)

    result = join_legs(legs)
    result["stops"] = stops
    return result
