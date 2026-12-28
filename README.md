# Menoufia Delivery Man

A delivery man starts at the warehouse in **Shebin El-Kom** and must deliver
a parcel to one city in Menoufia. Five search algorithms find the route:
**BFS, DFS, UCS, Greedy Best-First, and A\***. The screen shows the map,
lights up the cities each algorithm explores, then walks the delivery man
along the final path.

## Files (7 Python files only)

| File | What it does |
|---|---|
| `main.py` | The problem and the start: cities, roads, heuristic `h(n)`, path cost, and `main()` that opens the screen. |
| `bfs.py` | Breadth-First Search — FIFO queue, level by level, fewest roads. |
| `dfs.py` | Depth-First Search — LIFO stack, goes deep first. |
| `ucs.py` | Uniform Cost Search — cheapest `g(n)` first, optimal cost. |
| `greedy.py` | Greedy Best-First — smallest `h(n)` first, fast, not optimal. |
| `astar.py` | A\* Search — smallest `f(n) = g(n) + h(n)` first, optimal and guided. |
| `gui.py` | The simple screen: map, city and algorithm buttons, animation. |

Plus `Menoufia_Delivery_Man_Code_Line_By_Line.pdf` (شرح الكود سطر بسطر)
and `Menoufia_Delivery_Man_Presentation.pptx`.

## Run it

No installs needed — Tkinter comes with Python.

```
py -3.12 main.py
```

Choose a destination city and an algorithm, then press **Start Search**.
The information box shows that method's path, distance, and explored
cities. **Reset** clears the result.

## التشغيل

مش محتاجة تثبّتي حاجة. افتحي التيرمينال جوه فولدر المشروع واكتبي
`py -3.12 main.py`، اختاري المدينة والخوارزمية، ودوسي **Start Search**.

## Demo numbers (Shebin El-Kom → Sadat City)

| Algorithm | Path | Distance | Roads | Explored |
|---|---|---:|---:|---:|
| BFS | Shebin → Shohada → Sadat | 53 km | 2 | 10 |
| DFS | Shebin → Bagour → Ashmoun → Sadat | 86 km | 3 | 7 |
| UCS | Shebin → Shohada → Sadat | 53 km | 2 | 10 |
| Greedy | Shebin → Sers → Menouf → Sadat | 62 km | 3 | 4 |
| A\* | Shebin → Shohada → Sadat | 53 km | 2 | 5 |

Road distances are simulated/approximate. The heuristic is the
straight-line distance scaled by 0.62, so it never overestimates and
A\* stays optimal. Multi-order delivery lives on the website version;
this desktop version delivers to one chosen city.
