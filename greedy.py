# greedy.py - Randa: Greedy Best-First, smallest h(n) first, fast not optimal.
import heapq
from problem import GRAPH, heuristic, path_cost


def greedy(start, goal):
    counter = 0
    frontier = [(heuristic(start, goal), counter, start)]  # (h, counter, city)
    parent = {start: None}
    visited = {start}
    explored = []
    while frontier:
        h, _, city = heapq.heappop(frontier)
        explored.append(city)
        if city == goal:
            break
        for neighbour, road in GRAPH[city]:  # road cost and g ignored
            if neighbour not in visited:
                visited.add(neighbour)
                parent[neighbour] = city
                counter += 1
                heapq.heappush(frontier,
                               (heuristic(neighbour, goal), counter, neighbour))
    path, city = [], goal
    while city is not None:
        path.append(city)
        city = parent[city]
    path.reverse()
    return {"path": path, "explored": explored,
            "cost": path_cost(path), "edges": len(path) - 1}
