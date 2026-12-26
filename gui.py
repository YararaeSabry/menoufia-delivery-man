# gui.py - Sara: screen and animation only. Run: py -3.12 gui.py
import asyncio
import pygame
from problem import CITIES, DESTINATIONS, ROADS, START
from bfs import bfs
from dfs import dfs
from ucs import ucs
from greedy import greedy
from astar import astar
WIDTH, HEIGHT, PANEL_X, MAP = 1280, 800, 890, pygame.Rect(24, 84, 842, 688)
CREAM, MINT, WHITE, INK = (255,247,232), (223,243,228), (255,255,255), (58,64,84)
GREY, PINK, GREEN, TEAL, ORANGE, YELLOW, ROAD = ((150,156,170), (244,114,182),
    (74,190,130), (45,190,190), (251,146,60), (250,204,21), (203,213,225))
ALGORITHMS = {"BFS": bfs, "DFS": dfs, "UCS": ucs, "Greedy": greedy, "A*": astar}
SHORT = {"Shebin El-Kom":"Shebin", "Berket El-Sabaa":"Berket", "Sers El-Layan":"Sers",
         "El-Shohada":"Shohada", "El-Bagour":"Bagour", "Sadat City":"Sadat"}
FONTS = {}
def text(surface, msg, pos, size=16, colour=INK, center=False):
    if size not in FONTS:
        FONTS[size] = pygame.font.SysFont("arial", size, bold=True)
    img = FONTS[size].render(msg, True, colour)
    surface.blit(img, img.get_rect(center=pos) if center else img.get_rect(topleft=pos))
def button(surface, box, label, selected=False, primary=False):
    bg, fg = (GREEN, WHITE) if primary else (PINK, WHITE) if selected else (WHITE, INK)
    pygame.draw.rect(surface, bg, box, border_radius=6)
    text(surface, label, box.center, 15, fg, center=True)
def city_xy(city):
    x, y = CITIES[city]
    return MAP.x + x*MAP.w/100, MAP.y + y*MAP.h/100
def short_path(path):
    return " -> ".join(SHORT.get(city, city) for city in path)
def draw_man(surface, pos, flip):
    # Simple blocky man: a list of rectangles (colour, dx, dy, w, h).
    x, y = pos
    skin, dark = (255, 205, 170), (32, 150, 155)
    parts = [((62,76,110),-18,22,14,30), ((62,76,110),4,22,14,30), ((70,52,40),-22,50,20,8),
             ((70,52,40),2,50,20,8), (TEAL,-24,-22,48,46), (dark,-36,-20,12,34),
             (dark,24,-20,12,34), (skin,-36,12,12,12), (skin,24,12,12,12),
             (YELLOW,-16,-12,12,10), (skin,-24,-68,48,46), (TEAL,-27,-76,54,14),
             (dark,-52 if flip else 26,-64,26,7), (INK,-14,-50,7,10), (INK,7,-50,7,10),
             ((205,164,110),-63 if flip else 33,3,30,30)]  # legs, shoes, body..parcel
    for colour, dx, dy, w, h in parts:
        pygame.draw.rect(surface, colour, (x + dx, y + dy, w, h))
    pygame.draw.arc(surface, INK, (x - 10, y - 42, 20, 14), 3.5, 5.9, 3)  # smile
def draw_map(surface, state):
    pygame.draw.rect(surface, MINT, MAP, border_radius=12)
    result = state["result"]
    explored = result["explored"][:state["shown"]] if result and state["phase"] != "idle" else []
    for city_a, city_b, cost in ROADS:    # roads with their km
        a, b = city_xy(city_a), city_xy(city_b)
        pygame.draw.line(surface, ROAD, a, b, 7)
        text(surface, str(cost), ((a[0]+b[0])/2, (a[1]+b[1])/2), 13, GREY, True)
    if result and state["phase"] in ("moving", "done"):  # final path
        points = [city_xy(city) for city in result["path"]]
        pygame.draw.lines(surface, ORANGE, False, points, 8)
    for city in CITIES:                   # city squares and names
        x, y = city_xy(city)
        colour = PINK if city == state["destination"] else YELLOW if city == START \
            else TEAL if city in explored else WHITE
        box = pygame.Rect(x - 17, y - 17, 34, 34)
        pygame.draw.rect(surface, colour, box, border_radius=6)
        pygame.draw.rect(surface, INK, box, 2, border_radius=6)
        text(surface, SHORT.get(city, city), (x, y + 30), 15, INK, True)
    x, y = city_xy(START)                 # warehouse roof
    pygame.draw.polygon(surface, PINK, [(x-24, y-18), (x, y-38), (x+24, y-18)])
    x, y = city_xy(state["destination"])  # parcel at the destination
    pygame.draw.rect(surface, (205,164,110), (x+20, y-42, 24, 24))
def grid_buttons(names, top):
    return {name: pygame.Rect(PANEL_X + (i%2)*184, top + (i//2)*42, 176, 36)
            for i, name in enumerate(names)}
ACTIONS = {"start": pygame.Rect(PANEL_X, 528, 176, 42), "reset": pygame.Rect(PANEL_X+184, 528, 176, 42),
           "compare": pygame.Rect(PANEL_X, 578, 360, 42)}
CLOSE = pygame.Rect(WIDTH//2 - 90, 676, 180, 42)
def status_text(state):
    return {"searching": "Exploring cities...", "moving": "Delivering...",
            "done": "Delivery completed!"}.get(state["phase"], "Choose a city and an algorithm")
def draw_screen(surface, state):
    surface.fill(CREAM)
    text(surface, "Menoufia Delivery Man", (24, 22), 32)
    text(surface, status_text(state), (560, 30), 20, GREEN)
    draw_map(surface, state); draw_man(surface, state["man_pos"], state["flip"])
    if state["phase"] == "done":
        text(surface, "DELIVERED!", (MAP.centerx, MAP.y + 36), 34, GREEN, True)
    groups = [("Destination", DESTINATIONS, 138, state["destination"]),
              ("Algorithm", ALGORITHMS, 396, state["algorithm"])]
    for title, names, top, chosen in groups:
        text(surface, title, (PANEL_X, top - 38), 18)
        for name, box in grid_buttons(names, top).items():
            button(surface, box, SHORT.get(name, name), name == chosen)
    for name, label in [("start","Start Search"), ("reset","Reset"), ("compare","Compare All 5")]:
        button(surface, ACTIONS[name], label, primary=(name == "start"))
    box = pygame.Rect(PANEL_X, 636, 360, 140)  # information box
    pygame.draw.rect(surface, WHITE, box, border_radius=8)
    lines = ["Algorithm: " + state["algorithm"], "Deliver to: " + state["destination"]]
    result = state["result"]
    if result and state["phase"] != "idle":
        lines += ["Path: " + short_path(result["path"]),
                  "Distance: %s km (%s roads)" % (result["cost"], result["edges"]),
                  "Explored: %s cities" % len(result["explored"])]
    lines.append("Status: " + status_text(state))
    y = box.y + 10
    for line in lines:
        size = 15
        while size > 10 and len(line) * size * 0.55 > 340: size -= 1  # fit long paths
        text(surface, line, (box.x + 12, y), size); y += 20
    if state["compare"]: draw_compare(surface, state)
def draw_compare(surface, state):
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA); shade.fill((58,64,84,120))
    surface.blit(shade, (0, 0))
    box = pygame.Rect(190, 90, 900, 560)
    pygame.draw.rect(surface, WHITE, box, border_radius=12)
    text(surface, "All 5 algorithms to " + state["destination"], (WIDTH//2, 128), 26, INK, True)
    y = 190
    for name, result in state["compare"].items():
        cells = [(name,40), (short_path(result["path"]),170), ("%s km" % result["cost"],700),
                 (str(len(result["explored"])) + " explored",780)]
        for msg, dx in cells:
            text(surface, msg, (box.x + dx, y), 15)
        y += 56
    button(surface, CLOSE, "Close", primary=True)
def new_state():
    return {"destination":"Sadat City", "algorithm":"A*", "phase":"idle", "result":None, "shown":0,
            "timer":0, "path_index":0, "progress":0, "man_pos":city_xy(START), "flip":False, "compare":None}
def reset(state):
    keep = state["destination"], state["algorithm"]; state.update(new_state())
    state["destination"], state["algorithm"] = keep
def start_search(state):
    reset(state)  # one call to the chosen algorithm: returns path/explored/cost
    state["result"] = ALGORITHMS[state["algorithm"]](START, state["destination"])
    state["phase"] = "searching"
def compare_all(state):
    state["compare"] = {}
    for name in ALGORITHMS:
        state["compare"][name] = ALGORITHMS[name](START, state["destination"])
def update(state, dt):
    result = state["result"]
    if state["phase"] == "searching":     # light up explored cities
        state["timer"] += dt
        if state["timer"] >= 0.55:
            state["timer"], state["shown"] = 0, state["shown"] + 1
            if state["shown"] >= len(result["explored"]):
                state["phase"] = "moving"
    elif state["phase"] == "moving":      # walk along the final path
        path = result["path"]
        if state["path_index"] >= len(path) - 1:
            state["phase"] = "done"; return
        a, b = city_xy(path[state["path_index"]]), city_xy(path[state["path_index"]+1])
        state["flip"] = b[0] < a[0]
        state["progress"] += dt / 0.8     # 0.8 seconds per road
        p = min(state["progress"], 1)
        state["man_pos"] = (a[0] + (b[0]-a[0])*p, a[1] + (b[1]-a[1])*p)
        if state["progress"] >= 1:
            state["progress"], state["path_index"] = 0, state["path_index"] + 1
def handle_click(state, pos):
    if state["compare"]:
        if CLOSE.collidepoint(pos): state["compare"] = None
        return
    choices = [("destination", DESTINATIONS, 138), ("algorithm", ALGORITHMS, 396)]
    for field, names, top in choices:
        for name, box in grid_buttons(names, top).items():
            if box.collidepoint(pos):
                state[field] = name
                reset(state)
                return
    for name, action in [("start", start_search), ("reset", reset), ("compare", compare_all)]:
        if ACTIONS[name].collidepoint(pos):
            action(state)
async def main():
    pygame.init(); screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Menoufia Delivery Man - AI Search")
    clock, state, running = pygame.time.Clock(), new_state(), True
    while running:
        dt = clock.tick(60) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            elif event.type == pygame.MOUSEBUTTONDOWN: handle_click(state, event.pos)
        update(state, dt); draw_screen(screen, state); pygame.display.flip()
        await asyncio.sleep(0)
if __name__ == "__main__":
    asyncio.run(main())
