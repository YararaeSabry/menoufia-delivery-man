# gui.py - The simple screen: map, buttons, and the delivery man.
import tkinter as tk
from main import CITIES, DESTINATIONS, ROADS, START
from bfs import bfs
from dfs import dfs
from ucs import ucs
from greedy import greedy
from astar import astar
ALGORITHMS = {"BFS": bfs, "DFS": dfs, "UCS": ucs, "Greedy": greedy, "A*": astar}
SHORT = {"Shebin El-Kom": "Shebin", "Berket El-Sabaa": "Berket", "Sers El-Layan": "Sers",
         "El-Shohada": "Shohada", "El-Bagour": "Bagour", "Sadat City": "Sadat"}
CREAM, MINT, WHITE, INK = "#fff7e8", "#dff3e4", "#ffffff", "#3a4054"
PINK, GREEN, TEAL, ORANGE, YELLOW = "#f472b6", "#4abe82", "#2dbebe", "#fb923c", "#facc15"
state = {"city": "Sadat City", "algo": "A*", "result": None, "step": 0}
buttons = {}
def xy(city):
    x, y = CITIES[city]
    return 45 + x * 7.1, 35 + y * 5.8
def make_buttons(panel, title, names, field):
    tk.Label(panel, text=title, bg=CREAM, fg=INK, font=("Arial", 15, "bold")).pack(anchor="w", pady=(10, 6))
    frame = tk.Frame(panel, bg=CREAM); frame.pack()
    for i, name in enumerate(names):
        btn = tk.Button(frame, text=SHORT.get(name, name), width=11, pady=5, relief="flat",
                        font=("Arial", 11, "bold"), command=lambda n=name: choose(field, n))
        btn.grid(row=i // 3, column=i % 3, padx=4, pady=3); buttons[(field, name)] = btn
def choose(field, name):
    state[field] = name; reset()
def reset():
    state["result"], state["step"] = None, 0; draw()
def start():
    state["result"] = ALGORITHMS[state["algo"]](START, state["city"]); state["step"] = 0; animate()
def animate():
    draw()  # one explored city, then one road, every 450 ms
    if state["step"] < len(state["result"]["explored"]) + len(state["result"]["path"]):
        state["step"] += 1; root.after(450, animate)
def draw_man(x, y, happy):
    # Cute Minecraft-style blocky man: big square head, square cap, parcel.
    skin, dark = "#ffcdab", "#20969b"
    parts = [("#3e4c6e", -15, 20, 12, 24), ("#3e4c6e", 3, 20, 12, 24), ("#463428", -18, 42, 17, 7),
             ("#463428", 1, 42, 17, 7), (TEAL, -21, -20, 42, 40), (dark, -32, -18, 11, 30),
             (dark, 21, -18, 11, 30), (YELLOW, -14, -11, 11, 9), (skin, -22, -62, 44, 42),
             (TEAL, -25, -70, 50, 12), (dark, 23, -64, 20, 6), ("#cda46e", 30, 0, 26, 26)]
    for colour, dx, dy, w, h in parts:
        canvas.create_rectangle(x + dx, y + dy, x + dx + w, y + dy + h, fill=colour, outline="")
    if happy:  # smiling eyes when he arrives
        for dx in (-14, 4):
            canvas.create_arc(x + dx, y - 50, x + dx + 10, y - 40, start=0, extent=180, style="arc", outline=INK, width=3)
        canvas.create_arc(x - 9, y - 42, x + 9, y - 27, start=200, extent=140, style="arc", outline=INK, width=3)
    else:
        for dx in (-12, 6):
            canvas.create_rectangle(x + dx, y - 48, x + dx + 6, y - 40, fill=INK, outline="")
        canvas.create_arc(x - 8, y - 42, x + 8, y - 30, start=200, extent=140, style="arc", outline=INK, width=2)
def draw():
    for (field, name), btn in buttons.items():
        chosen = state[field] == name
        btn.config(bg=PINK if chosen else WHITE, fg=WHITE if chosen else INK)
    canvas.delete("all")
    result, explored, path, man = state["result"], [], [], START
    if result:
        explored = result["explored"][:state["step"]]
        done = state["step"] - len(result["explored"])
        if done > 0: path, man = result["path"][:done + 1], result["path"][:done + 1][-1]
    for city_a, city_b, cost in ROADS:
        a, b = xy(city_a), xy(city_b)
        canvas.create_line(a, b, fill="#cbd5e1", width=6)
        canvas.create_text((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, text=str(cost), fill="#969caa", font=("Arial", 11, "bold"))
    if len(path) > 1: canvas.create_line([xy(c) for c in path], fill=ORANGE, width=7)
    for city in CITIES:
        x, y = xy(city)
        colour = PINK if city == state["city"] else YELLOW if city == START else TEAL if city in explored else WHITE
        canvas.create_rectangle(x - 16, y - 16, x + 16, y + 16, fill=colour, outline=INK, width=2)
        canvas.create_text(x, y + 30, text=SHORT.get(city, city), fill=INK, font=("Arial", 13, "bold"))
    delivered = bool(result) and man == state["city"] and bool(path)
    draw_man(*xy(man), happy=delivered)
    if delivered: canvas.create_text(400, 36, text="DELIVERED!", fill=GREEN, font=("Arial", 28, "bold"))
    lines = ["Algorithm: " + state["algo"], "Deliver to: " + state["city"], ""]
    if result:
        lines += ["Path: " + " -> ".join(SHORT.get(c, c) for c in result["path"]),
                  "Distance: %s km (%s roads)" % (result["cost"], result["edges"]),
                  "Explored: %s cities" % len(result["explored"])]
    else: lines += ["Choose a city and an algorithm,", "then press Start Search."]
    info.config(text="\n".join(lines))
def run():
    global root, canvas, info
    root = tk.Tk(); root.title("Menoufia Delivery Man"); root.configure(bg=CREAM); root.resizable(False, False)
    tk.Label(root, text="Menoufia Delivery Man", bg=CREAM, fg=INK, font=("Arial", 24, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", padx=20, pady=12)
    canvas = tk.Canvas(root, width=800, height=600, bg=MINT, highlightthickness=0)
    canvas.grid(row=1, column=0, padx=(20, 10), pady=(0, 20))
    panel = tk.Frame(root, bg=CREAM); panel.grid(row=1, column=1, sticky="n", padx=(0, 20))
    make_buttons(panel, "Deliver to", DESTINATIONS, "city"); make_buttons(panel, "Algorithm", ALGORITHMS, "algo")
    for label, command, bg, fg in [("Start Search", start, GREEN, WHITE), ("Reset", reset, WHITE, INK)]:
        tk.Button(panel, text=label, command=command, bg=bg, fg=fg, width=36, pady=7, relief="flat",
                  font=("Arial", 13, "bold")).pack(pady=(14, 6) if label == "Start Search" else 6)
    info = tk.Label(panel, bg=WHITE, fg=INK, justify="left", anchor="nw", font=("Arial", 11), width=36, height=15, padx=12, pady=10)
    info.pack(pady=(14, 0)); draw(); root.mainloop()
if __name__ == "__main__":
    run()
