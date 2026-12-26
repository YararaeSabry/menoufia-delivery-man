# gui.py - Sara: graphical interface. Run: py -3.12 gui.py
# Drawing only; the searches live in bfs/dfs/ucs/greedy/astar.py.
import asyncio
import math
import pygame
from problem import CITIES, DESTINATIONS, ROADS, START, heuristic, plan_deliveries
from bfs import bfs
from dfs import dfs
from ucs import ucs
from greedy import greedy
from astar import astar

WIDTH, HEIGHT = 1280, 800
MAP = pygame.Rect(24, 84, 842, 688)
PANEL_X = 890
CREAM, MINT, WHITE = (255, 247, 232), (223, 243, 228), (255, 255, 255)
INK, GREY, PINK = (58, 64, 84), (150, 156, 170), (244, 114, 182)
GREEN, TEAL, PURPLE = (74, 190, 130), (45, 190, 190), (167, 139, 250)
ORANGE, YELLOW, ROAD = (251, 146, 60), (250, 204, 21), (203, 213, 225)
ALGORITHMS = {"BFS": bfs, "DFS": dfs, "UCS": ucs, "Greedy": greedy, "A*": astar}
SHORT = {"Shebin El-Kom": "Shebin", "Berket El-Sabaa": "Berket",
         "Sers El-Layan": "Sers", "El-Shohada": "Shohada",
         "El-Bagour": "Bagour", "Sadat City": "Sadat"}
FONTS = {}


def font(size, bold=False):
    if (size, bold) not in FONTS:
        FONTS[(size, bold)] = pygame.font.SysFont("arial", size, bold=bold)
    return FONTS[(size, bold)]


def text(surface, msg, pos, size=16, colour=INK, bold=False, center=False):
    img = font(size, bold).render(msg, True, colour)
    rect = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
    surface.blit(img, rect)


def wrap(msg, size, max_width):
    lines, current = [], ""
    for word in msg.split():
        test = (current + " " + word).strip()
        if font(size, True).size(test)[0] <= max_width:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def rect(surface, colour, box, width=0, radius=0):
    pygame.draw.rect(surface, colour, box, width, border_radius=radius)


def button(surface, box, label, selected=False, primary=False, size=15):
    bg, fg = (GREEN, WHITE) if primary else (PINK, WHITE) if selected else (WHITE, INK)
    rect(surface, bg, box, radius=6)
    if not (primary or selected):
        rect(surface, (232, 220, 205), box, 2, radius=6)
    text(surface, label, box.center, size, fg, bold=True, center=True)


def city_xy(city, box=MAP):
    x, y = CITIES[city]
    return box.x + x / 100 * box.w, box.y + y / 100 * box.h


def short_path(path):
    return " -> ".join(SHORT.get(city, city) for city in path)


def draw_package(surface, x, y, s=1.0):
    w, h, d = 34 * s, 28 * s, 10 * s
    pygame.draw.polygon(surface, (222, 184, 135),
                        [(x - w/2, y - h/2), (x - w/2 + d, y - h/2 - d),
                         (x + w/2 + d, y - h/2 - d), (x + w/2, y - h/2)])
    pygame.draw.polygon(surface, (176, 132, 88),
                        [(x + w/2, y - h/2), (x + w/2 + d, y - h/2 - d),
                         (x + w/2 + d, y + h/2 - d), (x + w/2, y + h/2)])
    rect(surface, (205, 164, 110), (x - w/2, y - h/2, w, h))
    rect(surface, (140, 102, 64), (x - w/2, y - h/2, w, h), 2)
    pygame.draw.line(surface, (250, 230, 190), (x, y - h/2), (x, y + h/2), 4)
    pygame.draw.line(surface, (250, 230, 190), (x - w/2, y), (x + w/2, y), 4)


def draw_delivery_man(surface, pos, flip=False, done=False, scale=1.0):
    img = pygame.Surface((220, 240), pygame.SRCALPHA)
    line, skin, skin_dark = (52, 64, 84), (255, 205, 170), (238, 184, 148)
    teal, dark_teal, hair = (45, 190, 190), (32, 150, 155), (96, 64, 44)
    pygame.draw.ellipse(img, (0, 0, 0, 40), (58, 222, 104, 14))
    draw_package(img, 52, 150, s=1.15)  # backpack
    parts = [  # (colour, box): legs, shoes, body, arms, hands, head, ear, hair, cap
        ((62, 76, 110), (76, 190, 24, 34)), ((62, 76, 110), (108, 190, 24, 34)),
        ((70, 52, 40), (68, 220, 36, 14)), ((70, 52, 40), (104, 220, 36, 14)),
        (teal, (66, 152, 74, 60)), (dark_teal, (42, 156, 20, 34)),
        (skin, (42, 188, 20, 18)), (dark_teal, (144, 156, 20, 32)),
        (skin, (144, 186, 20, 18)), (skin, (58, 58, 88, 82)),
        (skin, (46, 92, 12, 20)), (hair, (58, 58, 12, 34)),
        (hair, (134, 58, 12, 30)), (teal, (54, 54, 96, 16)),
        (dark_teal, (118, 66, 52, 10)),
    ]
    for colour, box in parts:
        rect(img, colour, box)
        rect(img, line, box, 3)
    for colour, points in [  # cube top/side faces: body, head, cap
            ((94, 215, 210), [(66, 152), (82, 138), (156, 138), (140, 152)]),
            (dark_teal, [(140, 152), (156, 138), (156, 198), (140, 212)]),
            (skin_dark, [(58, 58), (76, 40), (164, 40), (146, 58)]),
            (skin_dark, [(146, 58), (164, 40), (164, 122), (146, 140)]),
            (dark_teal, [(54, 62), (72, 38), (168, 38), (150, 62)])]:
        pygame.draw.polygon(img, colour, points)
    pygame.draw.lines(img, line, False,
                      [(58, 58), (76, 40), (164, 40), (164, 122), (146, 140)], 3)
    pygame.draw.line(img, line, (146, 58), (164, 40), 3)
    pygame.draw.line(img, dark_teal, (103, 152), (103, 212), 4)  # zipper
    rect(img, YELLOW, (76, 162, 18, 14))
    rect(img, line, (76, 162, 18, 14), 2)
    draw_package(img, 122, 190, s=0.62)
    draw_package(img, 178, 198, s=1.05)  # parcel in hand
    draw_package(img, 102, 62, s=0.42)   # cap logo
    if done:  # happy closed eyes
        for ex in (80, 112):
            pygame.draw.arc(img, line, (ex, 88, 18, 15), 3.3, 6.1, 4)
    else:
        for ex in (82, 114):
            rect(img, line, (ex, 88, 12, 17))
            rect(img, WHITE, (ex + 2, 90, 5, 6))
    pygame.draw.line(img, hair, (80, 82), (96, 80), 4)
    pygame.draw.line(img, hair, (112, 80), (128, 82), 4)
    rect(img, skin_dark, (100, 104, 10, 12))  # nose
    pygame.draw.arc(img, line, (88, 104, 34, 24), 3.5, 5.9, 4)  # smile
    rect(img, (251, 183, 205), (64, 112, 13, 9))   # cheeks
    rect(img, (251, 183, 205), (128, 112, 13, 9))
    size = (int(164 * scale), int(179 * scale))
    img = pygame.transform.smoothscale(img, size)
    if flip:
        img = pygame.transform.flip(img, True, False)
    surface.blit(img, (pos[0] - size[0] / 2, pos[1] - size[1] / 2))
    if done:
        for dx, dy in ((-62, -58), (58, -66), (-70, -6), (66, -14)):
            rect(surface, YELLOW, (pos[0] + dx, pos[1] + dy, 9, 9))


def draw_map(surface, box, state):
    rect(surface, WHITE, box.inflate(8, 8), radius=6)
    rect(surface, MINT, box, radius=4)
    surface.set_clip(box)
    for row in range(box.h // 44 + 1):  # blocky grass checkerboard
        for col in range(box.w // 44 + 1):
            if (row + col) % 2 == 0:
                rect(surface, (205, 238, 214),
                     (box.x + col * 44, box.y + row * 44, 44, 44))
    for cx, cy in ((0.14, 0.10), (0.72, 0.07), (0.45, 0.92)):  # clouds
        bx, by = box.x + cx * box.w, box.y + cy * box.h
        for dx, dy, w in ((0, 10, 74), (16, 0, 46), (44, 12, 52)):
            rect(surface, WHITE, (bx + dx, by + dy, w, 20))
    for cx, cy in ((0.06, 0.30), (0.24, 0.62), (0.60, 0.08), (0.90, 0.30),
                   (0.88, 0.82), (0.30, 0.90), (0.58, 0.55)):  # trees
        tx, ty = box.x + cx * box.w, box.y + cy * box.h
        rect(surface, (150, 105, 70), (tx - 4, ty + 12, 9, 16))
        rect(surface, (74, 190, 130), (tx - 17, ty - 22, 34, 34))
        rect(surface, (52, 160, 105), (tx - 17, ty - 22, 34, 12))
    surface.set_clip(None)

    for a, b, cost in ROADS:  # roads with dashed middle
        pa, pb = city_xy(a, box), city_xy(b, box)
        pygame.draw.line(surface, WHITE, pa, pb, 18)
        length = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        for i in range(int(length // 24)):
            t1, t2 = i * 24 / length, (i * 24 + 11) / length
            pygame.draw.line(surface, ROAD,
                             (pa[0] + (pb[0] - pa[0]) * t1, pa[1] + (pb[1] - pa[1]) * t1),
                             (pa[0] + (pb[0] - pa[0]) * t2, pa[1] + (pb[1] - pa[1]) * t2), 3)

    result = state["result"]
    if result and state["phase"] in ("moving", "done"):
        points = [city_xy(c, box) for c in result["path"]]
        if len(points) > 1:
            pygame.draw.lines(surface, ORANGE, False, points, 10)

    for a, b, cost in ROADS:  # road cost pills
        pa, pb = city_xy(a, box), city_xy(b, box)
        pill = pygame.Rect(0, 0, 36, 22)
        pill.center = ((pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2)
        rect(surface, WHITE, pill, radius=3)
        text(surface, str(cost), pill.center, 13, GREY, bold=True, center=True)

    explored, current, on_path = set(), None, set()
    if result:
        explored = set(result["explored"][:state["explored_shown"]])
        if state["phase"] == "searching" and state["explored_shown"]:
            current = result["explored"][state["explored_shown"] - 1]
        if state["phase"] in ("moving", "done"):
            on_path = set(result["path"])

    for city in CITIES:
        x, y = city_xy(city, box)
        is_target = city in state["orders"] if state["multi"] else city == state["destination"]
        if city == START:
            colour, r = YELLOW, 21
        elif is_target:
            colour, r = PINK, 21
        elif city == current:
            colour, r = PURPLE, 23
        elif city in on_path:
            colour, r = ORANGE, 19
        elif city in explored:
            colour, r = TEAL, 19
        else:
            colour, r = WHITE, 18
        marker = pygame.Rect(x - r, y - r, 2 * r, 2 * r)
        rect(surface, colour, marker, radius=5)
        rect(surface, WHITE, marker, 3, radius=5)
        if city == current:
            rect(surface, PURPLE, marker.inflate(14, 14), 3, radius=8)
        label = font(15, True).render(city, True, INK)
        pill = label.get_rect(center=(x, y + 37)).inflate(16, 8)
        if city in ("Tala", "Berket El-Sabaa", "Quesna", "El-Shohada"):
            pill.center = (x, y - 37)
        if city == "Sers El-Layan":
            pill.center = (x + 60, y - 4)
        pill.x = max(box.x + 4, min(pill.x, box.right - pill.w - 4))
        pill.y = max(box.y + 4, min(pill.y, box.bottom - pill.h - 4))
        rect(surface, WHITE, pill, radius=4)
        surface.blit(label, label.get_rect(center=pill.center))

    hx, hy = city_xy(START, box)  # warehouse
    rect(surface, WHITE, (hx - 30, hy - 64, 60, 40))
    rect(surface, INK, (hx - 30, hy - 64, 60, 40), 2)
    pygame.draw.polygon(surface, PINK,
                        [(hx - 37, hy - 64), (hx + 37, hy - 64), (hx, hy - 90)])
    rect(surface, TEAL, (hx - 10, hy - 46, 20, 22))
    text(surface, "WAREHOUSE", (hx, hy - 102), 13, INK, bold=True, center=True)
    for target in state["orders"] if state["multi"] else [state["destination"]]:
        cx, cy = city_xy(target, box)
        draw_package(surface, cx + 36, cy - 40, s=1.1 if state["multi"] else 1.3)

    draw_man_on_map(surface, box, state)
    if box == MAP:  # legend
        items = [(YELLOW, "Warehouse"),
                 (PINK, "Order" if state["multi"] else "Destination"),
                 (PURPLE, "Expanding"), (TEAL, "Explored"),
                 (ORANGE, "Final path"), (WHITE, "Unvisited")]
        x, y = box.x + 18, box.bottom - 24
        rect(surface, WHITE, (box.x + 8, y - 14, 660, 36), radius=6)
        for colour, name in items:
            rect(surface, colour, (x, y - 3, 15, 15), radius=3)
            rect(surface, ROAD, (x, y - 3, 15, 15), 2, radius=3)
            text(surface, name, (x + 19, y - 4), 12, INK, bold=True)
            x += 30 + font(12, True).size(name)[0] + 10


def draw_man_on_map(surface, box, state):
    x = box.x + state["man"][0] / 100 * box.w + 48
    x = max(box.x + 90, min(x, box.right - 90))
    bob = 3 * abs(math.sin(state["time"] * 9)) if state["phase"] == "moving" else 0
    y = box.y + state["man"][1] / 100 * box.h - 38 - bob
    flip = False
    if state["phase"] == "moving":
        path = state["result"]["path"]
        a, b = CITIES[path[state["path_index"]]], CITIES[path[state["path_index"] + 1]]
        flip = b[0] < a[0]
    draw_delivery_man(surface, (x, y), flip=flip, done=state["phase"] == "done",
                      scale=min(box.w / MAP.w, box.h / MAP.h))
    if state["phase"] == "searching":
        text(surface, "? ? ?", (x + 40, y - 104), 24, PURPLE, bold=True, center=True)
    if state["phase"] == "done":
        text(surface, "DELIVERED!", (x, y - 112), 19, (34, 150, 90),
             bold=True, center=True)


def destination_buttons():
    buttons = {}
    for i, city in enumerate(DESTINATIONS):
        buttons[city] = pygame.Rect(PANEL_X + (i % 3) * 122, 148 + (i // 3) * 44, 114, 38)
    return buttons


def algorithm_buttons():
    buttons = {}
    for i, name in enumerate(["BFS", "DFS", "UCS", "Greedy"]):
        buttons[name] = pygame.Rect(PANEL_X + (i % 2) * 184, 328 + (i // 2) * 46, 176, 38)
    buttons["A*"] = pygame.Rect(PANEL_X, 420, 360, 38)
    return buttons


ACTIONS = {"start": pygame.Rect(PANEL_X, 466, 176, 42),
           "pause": pygame.Rect(PANEL_X + 184, 466, 176, 42),
           "reset": pygame.Rect(PANEL_X, 516, 176, 42),
           "compare": pygame.Rect(PANEL_X + 184, 516, 176, 42)}
TITLE_START = pygame.Rect(WIDTH // 2 - 150, 668, 300, 56)
COMPARE_CLOSE = pygame.Rect(WIDTH // 2 - 90, 648, 180, 42)
MULTI_TOGGLE = pygame.Rect(PANEL_X + 232, 100, 128, 30)
DETAILS_BUTTON = pygame.Rect(PANEL_X + 248, 582, 100, 26)
DETAILS_CLOSE = pygame.Rect(WIDTH // 2 - 90, 700, 180, 42)


def draw_title(surface, state):
    surface.fill(CREAM)
    text(surface, "Menoufia Delivery Man", (WIDTH // 2, 58), 46, INK,
         bold=True, center=True)
    text(surface, "AI Principles Project  -  BFS  |  DFS  |  UCS  |  "
                  "Greedy Best-First  |  A*",
         (WIDTH // 2, 108), 18, GREY, bold=True, center=True)
    draw_map(surface, pygame.Rect(240, 150, 800, 492), state)
    button(surface, TITLE_START, "Start Delivery", primary=True, size=20)
    text(surface, "Pick a destination and a search algorithm, then watch "
                  "the delivery man find his way and deliver the parcel.",
         (WIDTH // 2, 748), 16, GREY, center=True)


def status_text(state):
    if state["phase"] == "idle":
        return ("Pick the order cities and an algorithm, then Start" if state["multi"]
                else "Choose a destination and an algorithm, then Start")
    if state["phase"] == "searching":
        return "Searching... watch the explored cities"
    if state["phase"] == "moving":
        return "Path found - he is delivering the parcel"
    return "Delivery completed!"


def draw_simulation(surface, state):
    surface.fill(CREAM)
    text(surface, "Delivery Man", (24, 22), 28, INK, bold=True)
    pill = pygame.Rect(400, 20, 480, 40)
    won = state["phase"] == "done"
    rect(surface, GREEN if won else WHITE, pill, radius=4)
    text(surface, status_text(state), pill.center, 15,
         WHITE if won else INK, bold=True, center=True)
    draw_map(surface, MAP, state)
    draw_panel(surface, state)
    if won:
        banner = pygame.Rect(MAP.centerx - 250, MAP.y + 16, 500, 50)
        rect(surface, INK, banner, radius=8)
        banner_text = (f"All {len(state['orders'])} orders delivered!"
                       if state["multi"]
                       else "Parcel delivered to " + state["destination"])
        text(surface, banner_text, banner.center, 18, WHITE, bold=True, center=True)


def draw_panel(surface, state):
    rect(surface, WHITE, pygame.Rect(PANEL_X - 8, 84, 376, 688), radius=4)
    text(surface, "1. Delivery orders" if state["multi"] else "1. Destination",
         (PANEL_X, 106), 17, INK, bold=True)
    button(surface, MULTI_TOGGLE, "Multi-order", selected=state["multi"], size=13)
    for city, box in destination_buttons().items():
        selected = city in state["orders"] if state["multi"] else city == state["destination"]
        button(surface, box, city, selected=selected, size=12)
    text(surface, "2. Search algorithm", (PANEL_X, 302), 17, INK, bold=True)
    labels = {"Greedy": "Greedy Best-First", "A*": "A* Search"}
    for name, box in algorithm_buttons().items():
        button(surface, box, labels.get(name, name),
               selected=name == state["algorithm"], size=14)
    button(surface, ACTIONS["start"], "Start Search", primary=True)
    button(surface, ACTIONS["pause"], "Resume" if state["paused"] else "Pause")
    button(surface, ACTIONS["reset"], "Reset")
    button(surface, ACTIONS["compare"], "Compare All 5")

    info = pygame.Rect(PANEL_X, 574, 360, 182)
    rect(surface, CREAM, info, radius=8)
    result = state["result"]
    if state["phase"] == "moving":
        man_now = "Driving to " + result["path"][state["path_index"] + 1]
    elif state["phase"] == "done":
        man_now = ("All orders delivered" if state["multi"]
                   else state["destination"] + " (delivered)")
    else:
        man_now = START + " (warehouse)"
    deliver_to = (f"{len(state['orders'])} orders: " +
                  ", ".join(SHORT.get(c, c) for c in state["orders"])
                  if state["multi"] else state["destination"])
    lines = [("Algorithm:", state["algorithm"]), ("Deliver to:", deliver_to),
             ("Courier now:", man_now)]
    if result:
        lines.append(("Visit order:", short_path([START] + result.get("stops", [])))
                     if state["multi"] else ("Path:", short_path(result["path"])))
        lines += [("Distance:", f"{result['cost']} km ({result['edges']} roads)"),
                  ("Explored:", f"{len(result['explored'])} cities"),
                  ("Status:", "Delivered!" if state["phase"] == "done"
                   else "searching / driving...")]
        button(surface, DETAILS_BUTTON, "Details", size=13)
    elif state["multi"]:
        lines.append(("Tip:", "Click cities to add or remove orders. "
                              "A* tries every visiting order."))
    else:
        lines.append(("Tip:", "Sadat City shows the biggest difference "
                              "between the five algorithms."))
    y = info.y + 12
    for label, value in lines:
        text(surface, label, (info.x + 14, y), 13, GREY, bold=True)
        parts = wrap(value, 13, 230)
        for j, part in enumerate(parts):
            text(surface, part, (info.x + 112, y + j * 16), 13, INK, bold=True)
        y += 16 * len(parts) + 4


def overlay(surface, box):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((58, 64, 84, 140))
    surface.blit(shade, (0, 0))
    rect(surface, WHITE, box, radius=6)


def draw_compare(surface, state):
    box = pygame.Rect(120, 86, 1040, 628)
    overlay(surface, box)
    text(surface, "Algorithm Comparison", (box.centerx, box.y + 38), 28,
         INK, bold=True, center=True)
    subtitle = (f"{START} -> deliver {len(state['orders'])} orders: " +
                ", ".join(SHORT.get(c, c) for c in state["orders"])
                if state["multi"]
                else f"{START} (warehouse)  ->  {state['destination']}")
    text(surface, subtitle, (box.centerx, box.y + 72), 16, GREY, center=True)
    columns = [("Algorithm", 150), ("Final Path", 460), ("Cost", 100),
               ("Roads", 90), ("Explored", 110)]
    x, y = box.x + 40, box.y + 108
    rect(surface, MINT, (x - 12, y - 9, 964, 40), radius=6)
    for title, width in columns:
        text(surface, title, (x, y), 15, INK, bold=True)
        x += width
    y += 54
    for i, (name, result) in enumerate(state["compare_results"]):
        if i % 2 == 0:
            rect(surface, CREAM, (box.x + 28, y - 9, 964, 58), radius=6)
        x = box.x + 40
        text(surface, name, (x, y + 8), 16, INK, bold=True)
        for j, part in enumerate(wrap(short_path(result["path"]), 15, 440)):
            text(surface, part, (x + 150, y + j * 20), 15, INK)
        text(surface, f"{result['cost']} km", (x + 610, y + 8), 15, INK, bold=True)
        text(surface, str(result["edges"]), (x + 710, y + 8), 15, INK)
        text(surface, str(len(result["explored"])), (x + 800, y + 8), 15, INK)
        y += 62
    for note in ["BFS minimises roads, not km.   DFS guarantees nothing.",
                 "UCS is optimal but explores everywhere.   Greedy is fast but can be fooled.",
                 "A* uses f(n) = g(n) + h(n): optimal, with far fewer explored cities."]:
        text(surface, note, (box.centerx, y + 10), 14, GREY, center=True)
        y += 25
    button(surface, COMPARE_CLOSE, "Close", primary=True)


ALGORITHM_NOTES = {
    "BFS": "FIFO queue: oldest city first. Minimises roads, ignores km.",
    "DFS": "LIFO stack: newest city first, goes deep, then backtracks.",
    "UCS": "Priority queue by g(n): cheapest travelled cost first.",
    "Greedy": "Priority queue by h(n) only: looks closest to the goal.",
    "A*": "Priority queue by f(n) = g(n) + h(n): travelled + estimated.",
}


def detail_lines(state):
    result, name = state["result"], state["algorithm"]
    if not result:
        return []
    legs = result.get("legs") or [{
        "from": START, "to": state["destination"], "path": result["path"],
        "cost": result["cost"], "explored": result["explored"],
        "h_start": heuristic(START, state["destination"])}]
    lines = [ALGORITHM_NOTES[name]]
    if state["multi"]:
        lines.append("Goal: deliver every order city; finish anywhere.")
        if result.get("orders_tried"):
            lines.append(f"A* tried all {result['orders_tried']} visiting "
                         "orders and kept the cheapest total route.")
        else:
            lines.append("Visiting order: nearest remaining order first, "
                         "each leg searched with " + name + ".")
        lines.append("Visit order: " + short_path([START] + result.get("stops", [])))
    g_so_far = 0
    for i, leg in enumerate(legs, 1):
        lines.append(f"Leg {i}: {SHORT.get(leg['from'], leg['from'])} -> "
                     f"{SHORT.get(leg['to'], leg['to'])}   "
                     f"route {short_path(leg['path'])}")
        if name == "BFS":
            calc = (f"roads = {len(leg['path']) - 1} (what BFS minimises), "
                    f"real cost = {leg['cost']} km (ignored while searching)")
        elif name == "DFS":
            calc = (f"stack pop order below, real cost = {leg['cost']} km "
                    "(ignored while searching)")
        elif name == "UCS":
            calc = (f"g: {g_so_far} -> {g_so_far + leg['cost']} km "
                    f"(+{leg['cost']} this leg)")
        elif name == "Greedy":
            calc = (f"h(start of leg) = {leg['h_start']}, h(goal) = 0, "
                    f"real cost = {leg['cost']} km (ignored while searching)")
        else:
            calc = (f"g = {leg['cost']} km, h(start of leg) = {leg['h_start']}, "
                    f"f at start = {leg['h_start']}, f at goal = g = {leg['cost']}")
        lines.append("    " + calc)
        lines.append("    explored: " +
                     ", ".join(SHORT.get(c, c) for c in leg["explored"]))
        g_so_far += leg["cost"]
    lines.append(f"TOTAL: {result['cost']} km, {result['edges']} roads, "
                 f"{len(result['explored'])} explored steps (summed over legs).")
    return lines


def draw_details(surface, state):
    box = pygame.Rect(90, 56, 1100, 688)
    overlay(surface, box)
    text(surface, f"{state['algorithm']} - route and calculations",
         (box.centerx, box.y + 36), 27, INK, bold=True, center=True)
    y = box.y + 76
    for line in detail_lines(state):
        for part in wrap(line, 15, 1010):
            if y > box.bottom - 70:
                break
            text(surface, part, (box.x + 40, y), 15, INK)
            y += 23
        y += 5
    button(surface, DETAILS_CLOSE, "Close", primary=True)


def new_state():
    return {"screen": "title", "destination": "Sadat City", "algorithm": "A*",
            "phase": "idle", "result": None, "explored_shown": 0,
            "search_timer": 0.0, "path_index": 0, "segment_progress": 0.0,
            "man": CITIES[START], "paused": False, "time": 0.0,
            "multi": False,
            "orders": ["Tala", "El-Bagour", "Sers El-Layan", "Menouf"],
            "compare_open": False, "compare_results": [], "details_open": False}


def reset(state):
    state.update(phase="idle", result=None, explored_shown=0, search_timer=0.0,
                 path_index=0, segment_progress=0.0, man=CITIES[START],
                 paused=False, compare_open=False, details_open=False)


def run_search(state, name):
    search = ALGORITHMS[name]
    if state["multi"]:  # A* tries every visiting order, others nearest-first
        return plan_deliveries(START, state["orders"], search,
                               try_all_orders=(name == "A*"))
    return search(START, state["destination"])


def start_search(state):
    reset(state)
    state["result"] = run_search(state, state["algorithm"])
    state["phase"] = "searching"


def compare_all(state):
    state["compare_results"] = [(name, run_search(state, name)) for name in ALGORITHMS]
    state["compare_open"] = True


def update(state, dt):
    state["time"] += dt
    if state["paused"] or state["compare_open"] or state["details_open"]:
        return
    if state["phase"] == "searching":
        state["search_timer"] += dt
        if state["search_timer"] >= 0.55:  # reveal one explored city at a time
            state["search_timer"] = 0.0
            state["explored_shown"] += 1
            if state["explored_shown"] > len(state["result"]["explored"]):
                state["phase"] = "moving"
    elif state["phase"] == "moving":
        path = state["result"]["path"]
        a = CITIES[path[state["path_index"]]]
        b = CITIES[path[state["path_index"] + 1]]
        segment = math.hypot(b[0] - a[0], b[1] - a[1])
        state["segment_progress"] += dt * 15 / segment
        t = min(state["segment_progress"], 1.0)
        state["man"] = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if state["segment_progress"] >= 1.0:
            state["path_index"] += 1
            state["segment_progress"] = 0.0
            if state["path_index"] >= len(path) - 1:
                state["man"] = CITIES[path[-1]]
                state["phase"] = "done"


def handle_click(state, pos):
    if state["details_open"]:
        if DETAILS_CLOSE.collidepoint(pos):
            state["details_open"] = False
        return
    if state["compare_open"]:
        if COMPARE_CLOSE.collidepoint(pos):
            state["compare_open"] = False
        return
    if state["screen"] == "title":
        if TITLE_START.collidepoint(pos):
            state["screen"] = "simulation"
        return
    if MULTI_TOGGLE.collidepoint(pos):
        state["multi"] = not state["multi"]
        reset(state)
        return
    for city, box in destination_buttons().items():
        if box.collidepoint(pos):
            if state["multi"]:
                if city in state["orders"]:
                    if len(state["orders"]) > 1:
                        state["orders"].remove(city)
                else:
                    state["orders"].append(city)
            else:
                state["destination"] = city
            reset(state)
            return
    for name, box in algorithm_buttons().items():
        if box.collidepoint(pos):
            state["algorithm"] = name
            reset(state)
            return
    if state["result"] and DETAILS_BUTTON.collidepoint(pos):
        state["details_open"] = True
    elif ACTIONS["start"].collidepoint(pos):
        start_search(state)
    elif ACTIONS["pause"].collidepoint(pos):
        if state["phase"] in ("searching", "moving"):
            state["paused"] = not state["paused"]
    elif ACTIONS["reset"].collidepoint(pos):
        reset(state)
    elif ACTIONS["compare"].collidepoint(pos):
        compare_all(state)


async def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Menoufia Delivery Man - AI Search")
    clock = pygame.time.Clock()
    state = new_state()
    running = True
    while running:
        dt = min(clock.tick(60) / 1000, 0.05)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                handle_click(state, event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if state["details_open"]:
                        state["details_open"] = False
                    elif state["compare_open"]:
                        state["compare_open"] = False
                    elif state["screen"] == "simulation":
                        state["screen"] = "title"
                    else:
                        running = False
                elif event.key == pygame.K_SPACE:
                    if state["phase"] in ("searching", "moving"):
                        state["paused"] = not state["paused"]
                elif event.key == pygame.K_r:
                    reset(state)
        update(state, dt)
        if state["screen"] == "title":
            draw_title(screen, state)
        else:
            draw_simulation(screen, state)
            if state["compare_open"]:
                draw_compare(screen, state)
            if state["details_open"]:
                draw_details(screen, state)
        pygame.display.flip()
        await asyncio.sleep(0)
    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
