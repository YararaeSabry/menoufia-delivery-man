"""
greedy.py - Randa: Greedy Best-First Search

Simple idea: always expand the city that LOOKS closest to the goal.

The frontier is a priority queue ordered only by:
    h(n) = estimated kilometres from n to the goal

Greedy is fast and explores few cities, but it ignores the cost
already travelled, so it can be fooled and does NOT guarantee
the cheapest path.
"""

import heapq

from problem import GRAPH, heuristic, path_cost


def greedy(start, goal):
    # Step 1: prepare the frontier and the bookkeeping.
    # Each frontier item is (h_value, counter, city).
    # The counter only breaks ties: earlier items leave first.
    counter = 0
    start_h = heuristic(start, goal)
    frontier = [(start_h, counter, start)]
    parent = {start: None}      # parent[city] = city we came from
    visited = {start}           # cities already put in the frontier
    explored = []               # cities in the order we expand them

    # Step 2: repeat until the frontier is empty.
    while frontier:
        # Step 3: take the city with the SMALLEST h value.
        _h, _counter, city = heapq.heappop(frontier)
        explored.append(city)

        # Goal test: stop when we expand the goal city.
        if city == goal:
            break

        # Add every new neighbour with its h value.
        # The road cost is not used: only h matters here.
        for neighbour, road_cost in GRAPH[city]:
            if neighbour not in visited:
                visited.add(neighbour)
                parent[neighbour] = city
                counter = counter + 1
                neighbour_h = heuristic(neighbour, goal)
                heapq.heappush(frontier, (neighbour_h, counter, neighbour))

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
