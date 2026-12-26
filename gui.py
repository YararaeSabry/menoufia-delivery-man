# gui.py - Sara: the screen and animation. Run: py -3.12 gui.py
# Drawing and clicks only; the searches are in bfs/dfs/ucs/greedy/astar.py.
import asyncio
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
CREAM, MINT, WHITE, INK = (255,247,232), (223,243,228), (255,255,255), (58,64,84)
GREY, PINK, GREEN, TEAL = (150,156,170), (244,114,182), (74,190,130), (45,190,190)
PURPLE, ORANGE, YELLOW, ROAD = (167,139,250), (251,146,60), (250,204,21), (203,213,225)
ALGORITHMS = {"BFS": bfs, "DFS": dfs, "UCS": ucs, "Greedy": greedy, "A*": astar}
RULES = {"BFS": "FIFO queue: fewest roads", "DFS": "LIFO stack: go deep first",
         "UCS": "smallest g(n): cheapest so far",
         "Greedy": "smallest h(n): looks closest",
         "A*": "smallest f(n) = g(n) + h(n)"}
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
    box = img.get_rect(center=pos) if center else img.get_rect(topleft=pos)
    surface.blit(img, box)

def wrap(msg, max_width):
    lines, current = [], ""
    for word in msg.split():
        test = (current + " " + word).strip()
        if font(15, True).size(test)[0] <= max_width:
            current = test
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines

def button(surface, box, label, selected=False, primary=False):
    bg = GREEN if primary else PINK if selected else WHITE
    fg = WHITE if (primary or selected) else INK
    pygame.draw.rect(surface, bg, box, border_radius=6)
    if not (primary or selected):
        pygame.draw.rect(surface, (232, 220, 205), box, 2, border_radius=6)
    text(surface, label, box.center, 15, fg, bold=True, center=True)

def city_xy(city):
    x, y = CITIES[city]
    return MAP.x + x / 100 * MAP.w, MAP.y + y / 100 * MAP.h

def short_path(path):
    names = []
    for city in path:
        names.append(SHORT.get(city, city))
    return " -> ".join(names)

def draw_parcel(surface, x, y, size=26):
    box = pygame.Rect(x - size // 2, y - size // 2, size, size)
    pygame.draw.rect(surface, (205, 164, 110), box)
    pygame.draw.rect(surface, (140, 102, 64), box, 2)
    pygame.draw.line(surface, (250, 230, 190), (x, box.top), (x, box.bottom), 3)
    pygame.draw.line(surface, (250, 230, 190), (box.left, y), (box.right, y), 3)

def draw_man(surface, pos, flip=False, scale=1.0):
    # Simple blocky man: legs, body, head, cap, parcel. All rectangles.
    x, y = pos
    s = scale
    def box(colour, dx, dy, w, h):
        pygame.draw.rect(surface, colour,
                         (x + dx * s, y + dy * s, w * s, h * s))
    pygame.draw.ellipse(surface, (0, 0, 0, 40),
                        (x - 30 * s, y + 52 * s, 60 * s, 10 * s))
    box((62, 76, 110), -18, 22, 14, 30); box((62, 76, 110), 4, 22, 14, 30)  # legs
    box((70, 52, 40), -22, 50, 20, 8); box((70, 52, 40), 2, 50, 20, 8)  # shoes
    box(TEAL, -24, -22, 48, 46)                  # uniform body
    box((32, 150, 155), -36, -20, 12, 34); box((32, 150, 155), 24, -20, 12, 34)  # arms
    box((255, 205, 170), -36, 12, 12, 12); box((255, 205, 170), 24, 12, 12, 12)  # hands
    box(YELLOW, -16, -12, 12, 10)                # badge
    box((255, 205, 170), -24, -68, 48, 46)       # head
    box(TEAL, -27, -76, 54, 14)                  # cap
    if flip:
        box((32, 150, 155), -52, -64, 26, 7)     # cap brim
        draw_parcel(surface, x - 48 * s, y + 18 * s, int(30 * s))
    else:
        box((32, 150, 155), 26, -64, 26, 7)
        draw_parcel(surface, x + 48 * s, y + 18 * s, int(30 * s))
    box(INK, -14, -50, 7, 10); box(INK, 7, -50, 7, 10)  # eyes
    pygame.draw.arc(surface, INK,
                    (x - 10 * s, y - 42 * s, 20 * s, 14 * s), 3.5, 5.9, 3)

def draw_map(surface, state):
    pygame.draw.rect(surface, MINT, MAP, border_radius=12)
    result = state["result"]
    explored = []
    if result and state["phase"] != "idle":
        explored = result["explored"][:state["shown"]]
    for city_a, city_b, cost in ROADS:           # roads + km
        a, b = city_xy(city_a), city_xy(city_b)
        pygame.draw.line(surface, ROAD, a, b, 7)
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        text(surface, str(cost), mid, 13, GREY, bold=True, center=True)
    if result and state["phase"] in ("moving", "done"):  # final path
        points = [city_xy(city) for city in result["path"]]
        if len(points) > 1:
            pygame.draw.lines(surface, ORANGE, False, points, 8)
    for city in CITIES:                          # city squares + labels
        x, y = city_xy(city)
        colour = YELLOW if city == START else TEAL if city in explored else WHITE
        if city in (state["orders"] if state["multi"] else [state["destination"]]):
            colour = PINK
        box = pygame.Rect(x - 17, y - 17, 34, 34)
        pygame.draw.rect(surface, colour, box, border_radius=6)
        pygame.draw.rect(surface, INK, box, 2, border_radius=6)
        text(surface, SHORT.get(city, city), (x, y + 30), 15, INK,
             bold=True, center=True)
    if explored and state["phase"] == "searching":  # city expanding now
        x, y = city_xy(explored[-1])
        pygame.draw.rect(surface, PURPLE, (x - 25, y - 25, 50, 50), 5,
                         border_radius=8)
    x, y = city_xy(START)                        # warehouse roof
    pygame.draw.polygon(surface, PINK, [(x - 24, y - 18), (x, y - 38),
                                        (x + 24, y - 18)])
    targets = state["orders"] if state["multi"] else [state["destination"]]
    for city in targets:                         # parcel at each target
        x, y = city_xy(city)
        draw_parcel(surface, x + 30, y - 26, 26)

def grid_buttons(names, top):
    buttons = {}
    for i, name in enumerate(names):
        col, row = i % 2, i // 2
        buttons[name] = pygame.Rect(PANEL_X + col * 184, top + row * 42, 176, 36)
    return buttons


ACTIONS = {"start": pygame.Rect(PANEL_X, 528, 176, 42),
           "pause": pygame.Rect(PANEL_X + 184, 528, 176, 42),
           "reset": pygame.Rect(PANEL_X, 578, 176, 42),
           "compare": pygame.Rect(PANEL_X + 184, 578, 176, 42)}
MULTI_TOGGLE = pygame.Rect(PANEL_X + 232, 96, 128, 32)
DETAILS_BUTTON = pygame.Rect(PANEL_X + 260, 646, 100, 28)
TITLE_START = pygame.Rect(WIDTH // 2 - 150, 676, 300, 56)
CLOSE = pygame.Rect(WIDTH // 2 - 90, 676, 180, 42)

def status_text(state):
    if state["paused"]:
        return "Paused"
    return {"searching": "Exploring cities...", "moving": "Delivering...",
            "done": "Delivery completed!"}.get(
                state["phase"], "Choose a city and an algorithm")

def draw_panel(surface, state):
    text(surface, "Destination", (PANEL_X, 100), 18, INK, bold=True)
    button(surface, MULTI_TOGGLE, "Multi-order", selected=state["multi"])
    for city, box in grid_buttons(DESTINATIONS, 138).items():
        selected = city in state["orders"] if state["multi"] else city == state["destination"]
        button(surface, box, SHORT.get(city, city), selected=selected)
    text(surface, "Algorithm", (PANEL_X, 362), 18, INK, bold=True)
    for name, box in grid_buttons(ALGORITHMS, 396).items():
        button(surface, box, name, selected=name == state["algorithm"])
    button(surface, ACTIONS["start"], "Start Search", primary=True)
    button(surface, ACTIONS["pause"], "Resume" if state["paused"] else "Pause")
    button(surface, ACTIONS["reset"], "Reset")
    button(surface, ACTIONS["compare"], "Compare All 5")
    box = pygame.Rect(PANEL_X, 636, 360, 140)    # information box
    pygame.draw.rect(surface, WHITE, box, border_radius=8)
    button(surface, DETAILS_BUTTON, "Details")
    lines = ["Algorithm: " + state["algorithm"]]
    if state["multi"]:
        lines.append("Orders: " + ", ".join(
            SHORT.get(c, c) for c in state["orders"]))
    else:
        lines.append("Deliver to: " + state["destination"])
    result = state["result"]
    if result and state["phase"] != "idle":
        lines.append("Path: " + short_path(result["path"]))
        lines.append("Distance: %s km (%s roads)"
                     % (result["cost"], result["edges"]))
        lines.append("Explored: %s cities" % len(result["explored"]))
    lines.append("Status: " + status_text(state))
    y = box.y + 10
    for line in lines:
        for part in wrap(line, 340):
            text(surface, part, (box.x + 12, y), 15, INK, bold=True)
            y += 20

def draw_title(surface, state):
    surface.fill(CREAM)
    text(surface, "Menoufia Delivery Man", (WIDTH // 2, 38), 40, INK,
         bold=True, center=True)
    text(surface, "AI Principles Project - BFS | DFS | UCS | Greedy | A*",
         (WIDTH // 2, 70), 17, GREY, bold=True, center=True)
    draw_map(surface, state)
    draw_man(surface, (1080, 420), scale=2.2)
    text(surface, "Pick a city and an algorithm,", (1080, 580), 17, INK, bold=True, center=True)
    text(surface, "watch him deliver the parcel.", (1080, 606), 17, INK, bold=True, center=True)
    button(surface, TITLE_START, "Start Delivery", primary=True)

def draw_simulation(surface, state):
    surface.fill(CREAM)
    text(surface, "Menoufia Delivery Man", (24, 22), 32, INK, bold=True)
    text(surface, status_text(state), (560, 30), 20, GREEN, bold=True)
    draw_map(surface, state)
    draw_panel(surface, state)
    draw_man(surface, state["man_pos"], flip=state["flip"])
    if state["phase"] == "done":
        text(surface, "DELIVERED!", (MAP.centerx, MAP.y + 36), 34, GREEN,
             bold=True, center=True)
    if state["compare"]:
        draw_compare(surface, state)
    if state["details"]:
        draw_details(surface, state)

def overlay(surface, title):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((58, 64, 84, 120))
    surface.blit(shade, (0, 0))
    box = pygame.Rect(190, 90, 900, 560)
    pygame.draw.rect(surface, WHITE, box, border_radius=12)
    text(surface, title, (WIDTH // 2, 128), 26, INK, bold=True, center=True)
    button(surface, CLOSE, "Close", primary=True)
    return box

def draw_compare(surface, state):
    title = "All 5 algorithms" + (" - multi-order" if state["multi"]
                                  else " to " + state["destination"])
    box = overlay(surface, title)
    columns = [("Algorithm", 40), ("Path", 170), ("Cost", 640),
               ("Roads", 720), ("Explored", 800)]
    for label, dx in columns:
        text(surface, label, (box.x + dx, 168), 16, GREY, bold=True)
    y = 205
    for name, result in state["compare"].items():
        text(surface, name, (box.x + 40, y), 16, INK, bold=True)
        text(surface, short_path(result["path"]), (box.x + 170, y), 15, INK)
        text(surface, "%s km" % result["cost"], (box.x + 640, y), 16, INK)
        text(surface, str(result["edges"]), (box.x + 720, y), 16, INK)
        text(surface, str(len(result["explored"])), (box.x + 800, y), 16, INK)
        y += 52

def draw_details(surface, state):
    result = state["result"]
    box = overlay(surface, "Details - " + state["algorithm"])
    lines = ["Rule: " + RULES[state["algorithm"]]]
    if state["multi"]:
        lines.append("Goal: deliver every order, finish at the last one.")
        lines.append("Visit order: " + " -> ".join(
            SHORT.get(c, c) for c in result["stops"]))
        if "orders_tried" in result:
            lines.append("A* tried %s visiting orders, kept the cheapest."
                         % result["orders_tried"])
        legs = result["legs"]
    else:
        goal = state["destination"]
        lines.append("h(start) = %s km (straight-line estimate)"
                     % heuristic(START, goal))
        legs = [{"from": START, "to": goal, "path": result["path"],
                 "cost": result["cost"], "explored": result["explored"]}]
    for i, leg in enumerate(legs, 1):
        lines.append("Leg %s: %s" % (i, short_path(leg["path"])))
        lines.append("   cost %s km, explored %s cities"
                     % (leg["cost"], len(leg["explored"])))
    lines.append("Total: %s km, %s roads, %s explored steps"
                 % (result["cost"], result["edges"], len(result["explored"])))
    y = 172
    for line in lines:
        for part in wrap(line, 840):
            text(surface, part, (box.x + 36, y), 16, INK, bold=True)
            y += 24

def new_state():
    return {"screen": "title", "destination": "Sadat City", "algorithm": "A*",
            "multi": False, "orders": ["Tala", "El-Bagour", "Sers El-Layan",
                                       "Menouf"],
            "phase": "idle", "result": None, "shown": 0, "timer": 0,
            "path_index": 0, "progress": 0, "man_pos": city_xy(START),
            "flip": False, "paused": False, "compare": None, "details": False}

def reset(state):
    state.update({"phase": "idle", "result": None, "shown": 0, "timer": 0,
                  "path_index": 0, "progress": 0, "man_pos": city_xy(START),
                  "paused": False, "compare": None, "details": False})

def run_search(state, name):
    # One call to the chosen algorithm; multi-order uses plan_deliveries.
    if state["multi"]:
        return plan_deliveries(START, state["orders"], ALGORITHMS[name],
                               try_all_orders=(name == "A*"))
    return ALGORITHMS[name](START, state["destination"])

def start_search(state):
    reset(state)
    state["result"] = run_search(state, state["algorithm"])
    state["phase"] = "searching"

def compare_all(state):
    state["compare"] = {}
    for name in ALGORITHMS:
        state["compare"][name] = run_search(state, name)

def update(state, dt):
    if state["paused"] or state["screen"] != "sim":
        return
    result = state["result"]
    if state["phase"] == "searching":            # reveal explored cities
        state["timer"] += dt
        if state["timer"] >= 0.55:
            state["timer"] = 0
            state["shown"] += 1
            if state["shown"] >= len(result["explored"]):
                state["phase"] = "moving"
    elif state["phase"] == "moving":             # walk along the path
        path = result["path"]
        if state["path_index"] >= len(path) - 1:
            state["phase"] = "done"
            return
        a = city_xy(path[state["path_index"]])
        b = city_xy(path[state["path_index"] + 1])
        state["flip"] = b[0] < a[0]
        state["progress"] += dt / 0.8            # 0.8 seconds per road
        p = min(state["progress"], 1)
        state["man_pos"] = (a[0] + (b[0] - a[0]) * p,
                            a[1] + (b[1] - a[1]) * p)
        if state["progress"] >= 1:
            state["progress"] = 0
            state["path_index"] += 1

def handle_click(state, pos):
    if state["screen"] == "title":
        if TITLE_START.collidepoint(pos):
            state["screen"] = "sim"
        return
    if state["compare"] or state["details"]:
        if CLOSE.collidepoint(pos):
            state["compare"] = None
            state["details"] = False
        return
    if MULTI_TOGGLE.collidepoint(pos):
        state["multi"] = not state["multi"]
        reset(state)
        return
    for city, box in grid_buttons(DESTINATIONS, 138).items():
        if box.collidepoint(pos):
            if state["multi"]:
                if city in state["orders"]:
                    state["orders"].remove(city)
                else:
                    state["orders"].append(city)
            else:
                state["destination"] = city
            reset(state)
            return
    for name, box in grid_buttons(ALGORITHMS, 396).items():
        if box.collidepoint(pos):
            state["algorithm"] = name
            reset(state)
            return
    if ACTIONS["start"].collidepoint(pos):
        start_search(state)
    elif ACTIONS["pause"].collidepoint(pos):
        state["paused"] = not state["paused"]
    elif ACTIONS["reset"].collidepoint(pos):
        reset(state)
    elif ACTIONS["compare"].collidepoint(pos):
        compare_all(state)
    elif DETAILS_BUTTON.collidepoint(pos) and state["result"]:
        state["details"] = True


async def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Menoufia Delivery Man - AI Search")
    clock = pygame.time.Clock()
    state = new_state()
    running = True
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                handle_click(state, event.pos)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    state["compare"] = None
                    state["details"] = False
                elif event.key == pygame.K_SPACE:
                    state["paused"] = not state["paused"]
                elif event.key == pygame.K_r:
                    reset(state)
        update(state, dt)
        if state["screen"] == "title":
            draw_title(screen, state)
        else:
            draw_simulation(screen, state)
        pygame.display.flip()
        await asyncio.sleep(0)


if __name__ == "__main__":
    asyncio.run(main())
