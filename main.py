# main.py - The problem: cities, roads, heuristic h(n), and program start.
# Run: py -3.12 main.py
import math

START = "Shebin El-Kom"  # the warehouse
CITIES = {  # city: (x, y) place on the map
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

GRAPH = {city: [] for city in CITIES}  # city: [(neighbour, km), ...]
for city_a, city_b, cost in ROADS:
    GRAPH[city_a].append((city_b, cost))
    GRAPH[city_b].append((city_a, cost))

DESTINATIONS = [city for city in CITIES if city != START]


def heuristic(city, goal):
    # h(n) = 0.62 * sqrt((x2-x1)^2 + (y2-y1)^2): admissible, never overestimates.
    x1, y1 = CITIES[city]
    x2, y2 = CITIES[goal]
    return round(0.62 * math.hypot(x2 - x1, y2 - y1), 1)


def path_cost(path):  # total km = sum of the road costs in the path
    total = 0
    for i in range(len(path) - 1):
        for neighbour, cost in GRAPH[path[i]]:
            if neighbour == path[i + 1]:
                total += cost
    return total


def main():
    from gui import run  # imported here so gui can import the map above
    run()


if __name__ == "__main__":
    main()
