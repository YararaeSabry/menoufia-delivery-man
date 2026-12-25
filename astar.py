"""
astar.py - Youssef Diaa: A* Search

Simple idea: expand the city with the best estimated WHOLE trip.

    f(n) = g(n) + h(n)
    g(n) = kilometres already travelled from the start to n
    h(n) = estimated kilometres from n to the goal

Our h is the straight-line distance, so it never overestimates
the real remaining cost (it is admissible). Therefore A* finds
the cheapest path like UCS, but explores fewer cities because
h guides it toward the goal.
"""

import heapq

from problem import GRAPH, heuristic, path_cost


def astar(start, goal):
    # Step 1: prepare the frontier and the bookkeeping.
    # Each frontier item is (f_value, counter, g_cost, city).
    # We keep g_cost in the item because we need it later to
    # calculate g for the neighbours. The counter breaks ties.
    counter = 0
    start_g = 0
    start_h = heuristic(start, goal)
    start_f = start_g + start_h         # f = g + h
    frontier = [(start_f, counter, start_g, start)]
    parent = {start: None}              # parent[city] = city we came from
    best_g = {start: 0}                 # cheapest known g for each city
    explored = []                       # cities in expansion order
    explored_set = set()                # same cities, fast "done?" check

    # Step 2: repeat until the frontier is empty.
    while frontier:
        # Step 3: take the city with the SMALLEST f value.
        _f, _counter, g_cost, city = heapq.heappop(frontier)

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
                new_h = heuristic(neighbour, goal)
                new_f = new_g + new_h   # f = g + h
                heapq.heappush(frontier, (new_f, counter, new_g, neighbour))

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
