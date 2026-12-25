# Menoufia Delivery Man — AI Principles Project

A delivery man starts at the main warehouse in **Shebin El-Kom** and must
deliver a package to another city in Menoufia Governorate. The user picks
the destination and one of five search algorithms, watches the algorithm
explore the map city by city, then watches the delivery man drive the final path.

Algorithms: **BFS, DFS, UCS** (uninformed / blind search) and
**Greedy Best-First, A\*** (informed / heuristic search).

## Team — who explains what

| Student | Part | File |
|---|---|---|
| Yara Sabry | Main problem, idea, problem definition | `problem.py` |
| Ibrahim | Breadth-First Search (BFS) | `bfs.py` |
| Yassin | Depth-First Search (DFS) | `dfs.py` |
| Abu Alaa | Uniform Cost Search (UCS) | `ucs.py` |
| Randa | Greedy Best-First Search | `greedy.py` |
| Youssef Diaa | A* Search | `astar.py` |
| Sara | Graphical interface and animation | `gui.py` |

Full Arabic discussion guide (line-by-line code explanation, traces,
presentation scripts and Q&A bank): `Menoufia_Delivery_Man_Discussion_Guide.pdf`.

**Multi-order mode:** the `Multi-order` toggle in the panel lets you pick several order cities instead of one destination. The goal becomes visiting every order city (no single final city). A* tries every visiting order (up to 6 orders) with A* legs, giving the fastest overall route; the other algorithms drive to the nearest remaining order first, leg by leg. See `plan_deliveries` in `problem.py`.

---

## 1. How to run

You need Python 3.9+ and Pygame. In a terminal, inside this folder:

```bash
pip install pygame
python gui.py
```

(On some systems use `pip3` / `python3`. On Windows, if `python` opens the
Microsoft Store, install Python from python.org and tick
"Add python.exe to PATH".)

There is **no main.py** — `gui.py` is the entry point, exactly as required.
All seven `.py` files must stay in the same folder.

### Controls

| Action | How |
|---|---|
| Choose destination / algorithm | Click the buttons in the right panel |
| Run the search animation | **Start Search** |
| Pause / resume the animation | **Pause** button or `Space` |
| Clear the result | **Reset** button or `R` |
| Compare all five algorithms | **Compare All 5** |
| Animation speed x1 / x2 | **Speed** button (top right) |
| Back to title screen / close table | `Esc` |

Map colours: gold = warehouse, red = destination, purple = city being
expanded now, teal = explored, orange = final path, white = unvisited.
The number on each road is its simulated distance in km (approximate,
editable in `problem.py`).

---

## 2. Architecture — how the seven files work together

```
                 problem.py
        (cities, roads, costs, heuristic,
         START, GRAPH, path_cost)
            ^    ^    ^    ^    ^
            |    |    |    |    |
          bfs  dfs  ucs greedy astar      <- each imports the SAME map
            \    \    |    /    /
                     gui.py               <- imports all six files,
              (Pygame window, animation,     draws, animates, compares
               delivery man, comparison table)
```

* The graph exists **once**, in `problem.py`. No algorithm duplicates it.
* Every algorithm has the same interface:
  `function(start, goal)` returns
  `{"path": [...], "explored": [...], "cost": km, "edges": n}`.
* Because of that shared interface, `gui.py` animates any algorithm with
  the same code: it highlights `explored` one city at a time, then drives
  the delivery man along `path`. The comparison table simply calls all five
  functions with the same start and destination — every number in the
  table is a real computed result, nothing is typed in by hand.

---

## 3. The problem definition (AI concepts)

| Concept | In this project |
|---|---|
| Agent | The delivery man |
| Initial state | Shebin El-Kom (main warehouse) |
| Goal state / goal test | Delivery man is in the chosen destination city |
| State space | The 10 cities (all states reachable from the start) |
| Actions | Drive along a road to a neighbouring city |
| Transition model | `GRAPH[city]` = list of (neighbour, road cost) |
| Path cost | Sum of road distances along the path, in simulated km |
| Frontier | Cities generated but not yet expanded (queue / stack / priority queue) |
| Explored set | Cities already expanded |
| Heuristic h(n) | Straight-line distance from n to the goal, scaled to km |
| g(n) | Real cost travelled from the start to n |
| f(n) | g(n) + h(n), used by A\* |

**Why is h(n) admissible?** A straight line is never longer than any road
route between the same two cities, so h(n) never overestimates the true
remaining cost. That is the condition A\* needs for optimality. Our h is
also *consistent*: for every road, |h(a) − h(b)| ≤ road cost (this was
checked for all roads and all goals).

**Uninformed vs informed:** BFS, DFS and UCS know nothing about where the
goal is — they only know the roads (and UCS also the costs). Greedy and
A\* additionally use h(n), an estimate of "how far is the goal from here",
to search in a promising direction instead of in every direction.

### The five algorithms in one table

| Algorithm | Frontier ordered by | Uses costs? | Uses h(n)? | Optimal? |
|---|---|---|---|---|
| BFS | FIFO queue (level by level) | No | No | Fewest roads only |
| DFS | LIFO stack (deep first) | No | No | No |
| UCS | g(n), cheapest so far | Yes | No | Yes, cheapest km |
| Greedy | h(n) only | No | Yes | No |
| A\* | f(n) = g(n) + h(n) | Yes | Yes | Yes, cheapest km |

---

## 4. Explanation for each student

### Student 1 — `problem.py` (Problem Definition)
* **Responsibility:** define the whole problem once: `CITIES` (map
  positions), `ROADS` (connections + simulated km), `START`,
  `DESTINATIONS`, the built `GRAPH` adjacency list, `heuristic()`,
  `road_cost()` and `path_cost()`.
* **How it works:** `GRAPH` is built by looping over `ROADS` and adding
  each road in both directions. `heuristic(city, goal)` is the Euclidean
  (straight-line) distance × 0.62 to convert map units to km.
* **Concepts:** initial state, goal, state space, actions, path cost,
  admissible heuristic.
* **Lines to know:** the `GRAPH` building loop; the `heuristic` formula
  and *why* it never overestimates; that changing one number in `ROADS`
  changes the whole project consistently.
* **Likely question:** "Are these real distances?" → Approximate simulated
  values, geographically sensible layout, clearly labelled, editable in
  one place.

### Student 2 — `bfs.py` (Breadth-First Search)
* **Responsibility:** `bfs(start, goal)` using a FIFO queue (`deque`).
* **How it works:** pop the oldest frontier city, add its unvisited
  neighbours to the back of the queue, remember each neighbour's parent.
  Cities are marked visited when *generated* so none enters twice. The
  path is rebuilt by walking `parent` links from goal back to start.
* **Concepts:** frontier, explored set, level-by-level expansion,
  completeness, optimality in number of edges for unweighted graphs.
* **Lines to know:** `frontier.popleft()` (FIFO = the whole idea);
  `_cost` is deliberately ignored.
* **Demo fact:** to Ashmoun, BFS returns Shebin → Bagour → Ashmoun
  (2 roads, 41 km) although Shebin → Sers → Ashmoun is also 2 roads but
  only 37 km. BFS cannot see the difference — it counts roads, not km.

### Student 3 — `dfs.py` (Depth-First Search)
* **Responsibility:** `dfs(start, goal)` using a LIFO stack (a list).
* **How it works:** identical skeleton to BFS, but `frontier.pop()` takes
  the *newest* city, so the search dives down one branch before
  backtracking. Neighbours are pushed in `reversed(...)` order so the
  first neighbour in `problem.ROADS` is explored first — this makes the
  trace match a hand simulation.
* **Concepts:** stack vs queue, depth-first expansion, low memory,
  no optimality guarantee.
* **Lines to know:** `frontier.pop()` vs BFS's `popleft()` — one word
  changes the whole behaviour; the `reversed` push.
* **Demo fact:** to Sadat City, DFS dives Shebin → Bagour → Ashmoun →
  Sadat = **86 km**, while the optimal route is 53 km.

### Student 4 — `ucs.py` (Uniform Cost Search)
* **Responsibility:** `ucs(start, goal)` using a priority queue
  (`heapq`) ordered by g(n).
* **How it works:** always expand the frontier city with the smallest
  total cost from the start. `best_g` remembers the cheapest known route
  to each city; a neighbour is only (re)added if the new route is
  cheaper. Old, more expensive copies left in the heap are skipped via
  `explored_set`. The goal test happens when the goal is *expanded*
  (popped), not when first generated — that is what guarantees optimality.
* **Concepts:** g(n), path cost, optimal search with positive costs,
  why UCS explores in all directions (it has no goal information).
* **Lines to know:** `new_g = g_cost + road`; the `best_g` comparison;
  the `(g, counter, city)` heap entries (counter = tie-breaker so the
  order is deterministic).
* **Demo fact:** to Sadat City UCS finds the optimal 53 km but explores
  all 10 cities doing it.

### Student 5 — `greedy.py` (Greedy Best-First Search)
* **Responsibility:** `greedy(start, goal)` using a priority queue
  ordered by h(n) only.
* **How it works:** always expand the city that *looks* closest to the
  goal in a straight line. Road costs are ignored (`_road`), and g(n) is
  never tracked — that is exactly why it can be fooled.
* **Concepts:** informed search, heuristic function, speed vs optimality
  trade-off.
* **Lines to know:** the heap key is `heuristic(neighbour, goal)` and
  nothing else; compare with `astar.py` where the key is `new_g + h`.
* **Demo fact:** to Sadat City Greedy explores only 4 cities but returns
  Shebin → Sers → Menouf → Sadat = **62 km**, not the optimal 53 km,
  because Sers and Menouf *look* closer to Sadat in a straight line
  while the desert roads from them are expensive.

### Student 6 — `astar.py` (A\* Search)
* **Responsibility:** `astar(start, goal)` using a priority queue ordered
  by f(n) = g(n) + h(n).
* **How it works:** same skeleton as UCS (best_g, parent, skip stale heap
  entries), but the heap key is `new_f = new_g + heuristic(neighbour,
  goal)`. g keeps it honest about cost already spent; h guides it toward
  the goal. With an admissible, consistent heuristic the first time the
  goal is expanded, the path is optimal.
* **Concepts:** f = g + h, admissibility, consistency, informed optimal
  search; A\* with h = 0 becomes UCS, A\* ignoring g becomes Greedy.
* **Lines to know:** `new_f = new_g + heuristic(...)`; why the heap entry
  also stores `g_cost` (needed to compute neighbours' g when popped).
* **Demo fact:** to Sadat City A\* finds the same optimal 53 km as UCS
  but explores **5 cities instead of 10**.

### Student 7 — `gui.py` (Graphical Interface)
* **Responsibility:** everything visual: title screen, map drawing
  (fields, Nile branches, houses, trees, roads with cost labels, moving
  cars), warehouse, delivery man animation, control panel, information panel,
  search animation, comparison table, and `main()` — the entry point.
* **How it works:** a state dictionary holds the screen, chosen
  destination/algorithm, phase (`idle → searching → moving → done`),
  result and delivery man position. `start_search()` calls the chosen algorithm
  function and times it; `update(dt)` advances the animation (one
  explored city every 0.55 s, then the delivery man interpolates along each road
  of the path); `handle_click()` maps button rectangles to actions.
  Drawing is split into small functions: `draw_map`, `draw_roads`,
  `draw_cities`, `draw_delivery man`, `draw_panel`, `draw_compare`, …
* **Concepts:** separation of concerns — the GUI contains **no** search
  logic; it only visualises the shared result dictionary, so all five
  algorithms are animated and compared fairly on identical data.
* **Lines to know:** the `ALGORITHMS` dictionary (name → function);
  `start_search()`; the phase changes inside `update()`;
  `compare_all()` calling all five functions with the same inputs.
* **Likely question:** "How do you know the comparison is fair?" → Same
  `GRAPH`, same start, same destination, same result format; the table
  is filled from the functions' actual return values at click time.

---

## 5. Recommended live demo (2 minutes)

**Destination: Sadat City** — it separates all five algorithms clearly.
Use **Compare All 5** first, then animate Greedy and A\* individually.

| Algorithm | Path | Cost | Roads | Explored |
|---|---|---|---|---|
| BFS | Shebin → Shohada → Sadat | 53 km | 2 | 10 |
| DFS | Shebin → Bagour → Ashmoun → Sadat | 86 km | 3 | 7 |
| UCS | Shebin → Shohada → Sadat | 53 km | 2 | 10 |
| Greedy | Shebin → Sers → Menouf → Sadat | 62 km | 3 | 4 |
| A\* | Shebin → Shohada → Sadat | 53 km | 2 | 5 |

Talking points: BFS got the right cost *by luck* (it only minimised
roads — show Ashmoun, where BFS pays 41 km instead of 37 km). DFS went
deep and paid 86 km. UCS is optimal but explored everything. Greedy was
fastest (4 explored) but wrong (62 km). A\* is optimal *and* explored
half as much as UCS — that is the whole lesson of informed search.

Second quick demo — **Ashmoun**: BFS 41 km (8 explored), DFS 41 km,
UCS 37 km (9 explored), Greedy 37 km (3 explored), A\* 37 km (3 explored).
Greedy is optimal here: heuristics help when the straight line matches
the roads, and mislead when it does not (Sadat).

---

## 6. Presentation outline (10–12 slides)

1. **Title** — Menoufia Delivery Man, team members and their files.
2. **The problem** — delivery man, warehouse in Shebin El-Kom, deliver to a
   chosen city; we must *search* for a route.
3. **Problem definition** — initial state, goal test, state space
   (10 cities), actions (roads), path cost (km). Show the map.
4. **Search basics** — frontier vs explored set; the only difference
   between the algorithms is *which frontier city is expanded next*.
5. **Uninformed search** — BFS (FIFO, fewest roads), DFS (LIFO, deep
   first), UCS (lowest g, cheapest km). One slide each or combined with
   the queue/stack/priority-queue contrast.
6. **Heuristic** — h(n) = straight-line distance; admissible because a
   straight line never overestimates road distance.
7. **Informed search** — Greedy (h only: fast, can be fooled) vs
   A\* (f = g + h: guided and optimal).
8. **Live demo** — Sadat City comparison table (Section 5), then animate
   Greedy vs A\*.
9. **Results discussion** — optimality vs explored cities trade-off;
   BFS optimises roads not km (Ashmoun example).
10. **Project structure** — seven files, one student each, shared graph
    and shared result format diagram (Section 2).
11. **Conclusion** — what each algorithm is good for; A\* = UCS's
    guarantee with Greedy's guidance.
12. **Questions** — keep the GUI open on the comparison table.

---

## 7. Likely examiner questions (short answers)

* **Why does BFS not give the cheapest path here?** Because roads have
  different costs and BFS ignores them; it minimises the number of edges,
  which is only the same as cheapest when all edges cost the same.
* **When is BFS optimal?** In unweighted graphs (equal edge costs), for
  the path with fewest edges.
* **Why can DFS be so bad?** It commits to the first deep branch; the
  first path it finds to the goal may be a long detour. It is complete
  here because we track visited cities (finite graph), but not optimal.
* **UCS vs Dijkstra?** Essentially the same idea: expand by lowest g.
  UCS is the AI-search formulation (frontier, goal test on expansion).
* **Why goal-test on expansion, not generation, in UCS/A\*?** A city can
  first be *generated* via an expensive route and later via a cheaper
  one. When it is *expanded* (smallest g/f in the frontier), no cheaper
  route can still appear.
* **What if h overestimates?** A\* may return a suboptimal path — it
  becomes greedy-like. Admissibility is the guarantee's condition.
* **What is a consistent heuristic?** h(n) ≤ road cost + h(neighbour)
  for every road; f never decreases along a path, so a city never needs
  re-expanding. Ours is consistent (checked for all roads/goals).
* **Greedy vs A\* in one sentence?** Greedy orders the frontier by h
  only; A\* by g + h — A\* remembers what the trip already cost.
* **Time/space complexity?** BFS/DFS O(V + E); UCS/Greedy/A\* with a
  binary heap O(E log V). Here V = 10, E = 18, so all run in well under
  a millisecond — the animation is slowed down on purpose for teaching.
* **How would you add a city?** Add it to `CITIES` with a position and
  add its roads to `ROADS` in `problem.py`. Nothing else changes.
* **Why is `explored` sometimes different from the final `path`?**
  Explored = every city the algorithm expanded while searching; path =
  the parent chain from goal back to start. Searching looks at more
  cities than the final route uses — that difference *is* the cost of
  the search, which is why we compare explored counts.

---

## 8. Troubleshooting

* **`ModuleNotFoundError: No module named 'pygame'`** → run
  `pip install pygame` (same Python you run the project with).
* **`ModuleNotFoundError: No module named 'problem'`** → run
  `python gui.py` from inside the project folder, with all seven files
  together. Do not move `gui.py` out on its own.
* **Window too big/small** → the window is fixed at 1280×800; it fits
  most laptop screens. `WIDTH, HEIGHT` at the top of `gui.py` can be
  changed, but the panel layout constants assume 1280×800.
* **Want different distances?** Edit the numbers in `ROADS` in
  `problem.py` only — algorithms, animation and comparison update
  automatically. Keep costs positive.

---

## 9. Run it as a website on GitHub Pages

GitHub cannot run a desktop Pygame window directly, so the GUI is
converted to WebAssembly with **pygbag** and published as a static
website on **GitHub Pages**. The same `gui.py` is used — its main loop
is `async` with one `await asyncio.sleep(0)` per frame, which is what
lets it run in a browser; on a laptop it behaves exactly as before.
No `main.py` is added: the project is still the seven student files.

The workflow in `.github/workflows/deploy-pages.yml` does the build
automatically on every push to `main`. One-time setup:

1. Create a **public** repository on GitHub (e.g. `menoufia-delivery-delivery man`).
2. Upload all files from this folder to the repository root
   (including the `.github` folder).
3. In the repo: **Settings -> Pages -> Build and deployment ->
   Source: GitHub Actions**.
4. Open the **Actions** tab and wait for "Deploy website to GitHub
   Pages" to finish with a green tick (2-4 minutes).
5. The website is live at
   `https://<your-username>.github.io/menoufia-delivery-delivery man/`
   (first load takes a few seconds while the game downloads).

Note: use Python **3.11-3.13** for the desktop version. Very new
Python versions (3.14+) may not have a ready-made `pygame` wheel yet,
so `pip install pygame` tries to build it from source and fails.
On Windows with several Pythons installed, run for example
`py -3.12 -m pip install pygame` then `py -3.12 gui.py`.
