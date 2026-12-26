# bfs.py - Ibrahim: Breadth-First Search, level by level, fewest roads.
from collections import deque
from problem import GRAPH, path_cost


def bfs(start, goal):
    frontier = deque([start])  # FIFO queue: oldest city first
    parent = {start: None}
    visited = {start}
    explored = []
    while frontier:
        city = frontier.popleft()
        explored.append(city)
        if city == goal:
            break
        for neighbour, road in GRAPH[city]:  # road cost ignored
            if neighbour not in visited:
                visited.add(neighbour)
                parent[neighbour] = city
                frontier.append(neighbour)
    path, city = [], goal
    while city is not None:
        path.append(city)
        city = parent[city]
    path.reverse()
    return {"path": path, "explored": explored,
            "cost": path_cost(path), "edges": len(path) - 1}
