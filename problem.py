# problem.py - Yara: the map and problem definition, shared by all algorithms.
import math
from itertools import permutations

START = "Shebin El-Kom"
CITIES = {
    "Shebin El-Kom": (58, 38), "Tala": (38, 18), "Berket El-Sabaa": (72, 20),
    "Quesna": (88, 42), "El-Bagour": (68, 64), "Sers El-Layan": (44, 58),
    "Menouf": (32, 62), "El-Shohada": (28, 34), "Ashmoun": (46, 88),
    "Sadat City": (7, 72),
}
ROADS = [  # (city, city, simulated km), both directions
    ("Shebin El-Kom", "Tala", 20), ("Shebin El-Kom", "Berket El-Sabaa", 15),
    ("Shebin El-Kom", "Quesna", 21), ("Shebin El-Kom", "El-Bagour", 18),
    ("Shebin El-Kom", "Sers El-Layan", 16), ("Shebin El-Kom", "El-Shohada", 19),
    ("Tala", "Berket El-Sabaa", 24), ("Tala", "El-Shohada", 13),
    ("Berket El-Sabaa", "Quesna", 19), ("Quesna", "El-Bagour", 21),
    ("El-Bagour", "Ashmoun", 23), ("Ashmoun", "Sadat City", 45),
    ("Sers El-Layan", "Menouf", 8), ("Sers El-Layan", "Ashmoun", 21),
    ("Menouf", "Ashmoun", 20), ("Menouf", "El-Shohada", 20),
    ("El-Shohada", "Sadat City", 34), ("Menouf", "Sadat City", 38),
]

GRAPH = {city: [] for city in CITIES}
for city_a, city_b, cost in ROADS:
    GRAPH[city_a].append((city_b, cost))
    GRAPH[city_b].append((city_a, cost))

DESTINATIONS = [city for city in CITIES if city != START]


def heuristic(city, goal):
    # h(n): straight-line distance, scaled to km. Never overestimates.
    x1, y1 = CITIES[city]
    x2, y2 = CITIES[goal]
    return round(0.62 * math.hypot(x2 - x1, y2 - y1), 1)


def road_cost(city_a, city_b):
    for neighbour, cost in GRAPH[city_a]:
        if neighbour == city_b:
            return cost
    return None


def path_cost(path):
    total = 0
    for i in range(len(path) - 1):
        total += road_cost(path[i], path[i + 1])
    return total


def join_legs(legs):
    full_path, full_explored, total, details = [], [], 0, []
    for leg in legs:
        full_explored += leg["explored"]
        total += leg["cost"]
        full_path = leg["path"] if not full_path else full_path + leg["path"][1:]
        first, last = leg["path"][0], leg["path"][-1]
        details.append({"from": first, "to": last, "path": leg["path"],
                        "cost": leg["cost"], "explored": leg["explored"],
                        "h_start": heuristic(first, last)})
    return {"path": full_path, "explored": full_explored, "cost": total,
            "edges": len(full_path) - 1, "legs": details}


def plan_deliveries(start, orders, search, try_all_orders=False):
    remaining = []
    for city in orders:
        if city != start and city not in remaining:
            remaining.append(city)
    if not remaining:
        return {"path": [start], "explored": [start], "cost": 0,
                "edges": 0, "stops": [], "legs": []}

    if try_all_orders and len(remaining) <= 6:  # A*: cheapest visiting order
        best = None
        tried = 0
        for order in permutations(remaining):
            tried += 1
            legs, here, total = [], start, 0
            for city in order:
                leg = search(here, city)
                legs.append(leg)
                total += leg["cost"]
                here = city
            if best is None or total < best[0]:
                best = (total, order, legs)
        result = join_legs(best[2])
        result["stops"] = list(best[1])
        result["orders_tried"] = tried
        return result

    legs, stops, here = [], [], start  # others: nearest remaining order first
    while remaining:
        best_city, best_leg = None, None
        for city in remaining:
            leg = search(here, city)
            if best_leg is None or leg["cost"] < best_leg["cost"]:
                best_city, best_leg = city, leg
        legs.append(best_leg)
        here = best_city
        for city in best_leg["path"]:
            if city in remaining:
                remaining.remove(city)
                stops.append(city)
    result = join_legs(legs)
    result["stops"] = stops
    return result
