"""
ucs.py - Abu Alaa: Uniform Cost Search (UCS)

Simple idea: always expand the city that was cheapest to reach.

The frontier is a priority queue ordered by:
    g(n) = kilometres travelled from the start to n

The first time UCS expands the goal, the path is the cheapest
possible. The price: it may explore many cities, because it has
no idea in which direction the goal is.
"""

import heapq

from problem import GRAPH, path_cost


def ucs(start, goal):
    # Step 1: prepare the frontier and the bookkeeping.
    # Each frontier item is (g_cost, counter, city).
    # The counter only breaks ties: earlier items leave first.
    counter = 0
    frontier = [(0, counter, start)]
    parent = {start: None}      # parent[city] = city we came from
    best_g = {start: 0}         # cheapest known g for each city
    explored = []               # cities in the order we expand them
    explored_set = set()        # same cities, for a fast "done?" check

    # Step 2: repeat until the frontier is empty.
    while frontier:
        # Step 3: take the city with the SMALLEST g cost.
        g_cost, _counter, city = heapq.heappop(frontier)

        # Skip old copies: a city can be in the queue twice if we
        # later found a cheaper way to reach it.
        if city in explored_set:
            continue
        explored.append(city)
        explored_set.add(city)

        # Goal test: first expansion of the goal = cheapest path.
        if city == goal:
            break

        # Try every road out of this city.
        for neighbour, road_cost in GRAPH[city]:
            new_g = g_cost + road_cost

            # Keep this route only if it is the cheapest known
            # way to reach the neighbour.
            if neighbour not in best_g or new_g < best_g[neighbour]:
                best_g[neighbour] = new_g
                parent[neighbour] = city
                counter = counter + 1
                heapq.heappush(frontier, (new_g, counter, neighbour))

    # Step 4: rebuild the path. Follow parent links from the goal
    # back to the start, then reverse the list.
    path = []
    city = goal
    while city is not None:
        path.append(city)
        city = parent[city]
    path.reverse()

    # Step 5: return the result. The GUI uses this same dictionary
    # shape for all five algorithms.
    return {
        "path": path,                 # final route, start -> goal
        "explored": explored,         # cities in expansion order
        "cost": path_cost(path),      # total kilometres
        "edges": len(path) - 1,       # number of roads
    }
