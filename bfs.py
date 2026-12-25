"""
bfs.py - Ibrahim: Breadth-First Search (BFS)

Simple idea: explore level by level.
First all cities 1 road away, then 2 roads away, and so on.

The frontier is a FIFO queue: first in, first out.
BFS finds the path with the FEWEST ROADS.
It ignores kilometres, so the path is not always the cheapest.
"""

from collections import deque

from problem import GRAPH, path_cost


def bfs(start, goal):
    # Step 1: prepare the frontier and the bookkeeping.
    frontier = deque([start])   # FIFO queue of waiting cities
    parent = {start: None}      # parent[city] = city we came from
    visited = {start}           # cities already put in the queue
    explored = []               # cities in the order we expand them

    # Step 2: repeat until the queue is empty.
    while frontier:
        # Step 3: take the OLDEST city from the front of the queue.
        city = frontier.popleft()
        explored.append(city)

        # Goal test: stop when we expand the goal city.
        if city == goal:
            break

        # Add every new neighbour to the BACK of the queue.
        # The road cost is not used: BFS only counts roads.
        for neighbour, road_cost in GRAPH[city]:
            if neighbour not in visited:
                visited.add(neighbour)
                parent[neighbour] = city
                frontier.append(neighbour)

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
