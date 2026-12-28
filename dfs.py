# dfs.py - Depth-First Search: goes deep first, then backtracks. Not optimal.
from main import GRAPH, path_cost


def dfs(start, goal):
    frontier = [start]  # LIFO stack: last in, first out
    parent = {start: None}
    visited = {start}
    explored = []
    while frontier:
        city = frontier.pop()
        explored.append(city)
        if city == goal:
            break
        for neighbour, road in reversed(GRAPH[city]):  # cost ignored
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
