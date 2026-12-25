"""
dfs.py - Yassin: Depth-First Search (DFS)

Simple idea: follow one direction as deep as possible.
Only backtrack when there is no new neighbour to try.

The frontier is a LIFO stack: last in, first out.
DFS is simple and uses little memory, but it does NOT guarantee
the shortest or cheapest path.
"""

from problem import GRAPH, path_cost


def dfs(start, goal):
    # Step 1: prepare the frontier and the bookkeeping.
    frontier = [start]          # LIFO stack of waiting cities
    parent = {start: None}      # parent[city] = city we came from
    visited = {start}           # cities already pushed on the stack
    explored = []               # cities in the order we expand them

    # Step 2: repeat until the stack is empty.
    while frontier:
        # Step 3: take the NEWEST city from the top of the stack.
        city = frontier.pop()
        explored.append(city)

        # Goal test: stop when we expand the goal city.
        if city == goal:
            break

        # Push neighbours in reverse order, so the first neighbour
        # in the list ends up on top and is explored first.
        # The road cost is not used: DFS only follows order.
        neighbours = GRAPH[city]
        for neighbour, road_cost in reversed(neighbours):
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
