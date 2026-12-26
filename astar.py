# astar.py - Youssef Diaa: A* Search, f(n) = g(n) + h(n), optimal and guided.
import heapq
from problem import GRAPH, heuristic, path_cost


def astar(start, goal):
    counter = 0
    frontier = [(heuristic(start, goal), counter, 0, start)]  # (f, counter, g, city)
    parent = {start: None}
    best_g = {start: 0}
    explored = []
    while frontier:
        f, _, g, city = heapq.heappop(frontier)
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
                new_f = new_g + heuristic(neighbour, goal)  # f = g + h
                heapq.heappush(frontier, (new_f, counter, new_g, neighbour))
    path, city = [], goal
    while city is not None:
        path.append(city)
        city = parent[city]
    path.reverse()
    return {"path": path, "explored": explored,
            "cost": path_cost(path), "edges": len(path) - 1}
