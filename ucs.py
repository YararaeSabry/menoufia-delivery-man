# ucs.py - Uniform Cost Search: smallest g(n) first, optimal in km.
import heapq
from main import GRAPH, path_cost


def ucs(start, goal):
    counter = 0
    frontier = [(0, counter, start)]  # g(n) = cost from start to n
    parent = {start: None}
    best_g = {start: 0}
    explored = []
    while frontier:
        g, _, city = heapq.heappop(frontier)
        if city in explored:  # old, more expensive copy
            continue
        explored.append(city)
        if city == goal:
            break
        for neighbour, road in GRAPH[city]:
            new_g = g + road
            if neighbour not in best_g or new_g < best_g[neighbour]:
                best_g[neighbour] = new_g
                parent[neighbour] = city
                counter += 1
                heapq.heappush(frontier, (new_g, counter, neighbour))
    path, city = [], goal
    while city is not None:
        path.append(city)
        city = parent[city]
    path.reverse()
    return {"path": path, "explored": explored,
            "cost": path_cost(path), "edges": len(path) - 1}
