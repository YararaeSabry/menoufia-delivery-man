"""
gui.py - Sara: Graphical Interface (run this file)
-------------------------------------------------------
Menoufia Delivery Man - cute blocky (voxel) theme

A little blocky delivery man starts at the warehouse in
Shebin El-Kom. Choose a destination city and one of the five
search algorithms, watch the algorithm explore the map, then
watch him walk the final path and deliver the package.

This file has NO search logic. It imports the map from problem.py
and the five searches from bfs/dfs/ucs/greedy/astar.py. Every
search returns {"path", "explored", "cost", "edges"}, so one
animation code works for all five algorithms.

Run on a laptop:  py -3.12 gui.py
The main loop is `async` so the same file also runs as a website
in the browser (pygbag + GitHub Pages).

HOW TO EXPLAIN THIS FILE (it is long only because of drawing):
    Part 1  Colours and small helpers (text, buttons)
    Part 2  Drawing the delivery man and his parcel (squares only)
    Part 3  Drawing the map (roads, cities, labels, legend)
    Part 4  Screens: title, panel, compare table, details
    Part 5  State and actions: clicks, animation, main loop
The important logic is Part 5 + run_search(). Parts 2-4 are
just drawing what the state says; there is no search logic here.
"""

import asyncio
import math

import pygame

from problem import (CITIES, DESTINATIONS, ROADS, START, heuristic,
                     plan_deliveries)
from bfs import bfs
from dfs import dfs
from ucs import ucs
from greedy import greedy
from astar import astar

# ------------------------------------------------------------------
# PART 1 - Colours, layout and small helpers
# ------------------------------------------------------------------
WIDTH, HEIGHT = 1280, 800
MAP = pygame.Rect(24, 84, 842, 688)     # map area on the left
PANEL_X = 890                           # control panel on the right

CREAM = (255, 247, 232)     # window background
MINT = (223, 243, 228)      # map background
WHITE = (255, 255, 255)
INK = (58, 64, 84)          # text
GREY = (150, 156, 170)
PINK = (244, 114, 182)      # selected button / destination
GREEN = (74, 190, 130)      # start button / final path
TEAL = (45, 190, 190)       # explored cities
PURPLE = (167, 139, 250)    # city being expanded now
ORANGE = (251, 146, 60)     # final path
YELLOW = (250, 204, 21)     # warehouse / badge
ROAD = (203, 213, 225)

ALGORITHMS = {"BFS": bfs, "DFS": dfs, "UCS": ucs,
              "Greedy": greedy, "A*": astar}

# Short names so paths fit in the panel and the comparison table.
SHORT = {"Shebin El-Kom": "Shebin", "Berket El-Sabaa": "Berket",
         "Sers El-Layan": "Sers", "El-Shohada": "Shohada",
         "El-Bagour": "Bagour", "Sadat City": "Sadat"}

FONTS = {}


def font(size, bold=False):
    """Get (and cache) a font."""
    if (size, bold) not in FONTS:
        FONTS[(size, bold)] = pygame.font.SysFont("arial", size, bold=bold)
    return FONTS[(size, bold)]


def text(surface, msg, pos, size=16, colour=INK, bold=False, center=False):
    """Draw one line of text. pos is the centre if center=True."""
    img = font(size, bold).render(msg, True, colour)
    if center:
        rect = img.get_rect(center=pos)
    else:
        rect = img.get_rect(topleft=pos)
    surface.blit(img, rect)


def wrap(msg, size, max_width):
    """Split a long line into short lines that fit max_width."""
    lines = []
    current_line = ""
    for word in msg.split():
        test_line = (current_line + " " + word).strip()
        if font(size, True).size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            lines.append(current_line)
            current_line = word
    if current_line != "":
        lines.append(current_line)
    return lines


def button(surface, rect, label, selected=False, primary=False, size=15):
    """Draw one soft rounded button."""
    if primary:
        bg, fg = GREEN, WHITE       # main action button
    elif selected:
        bg, fg = PINK, WHITE        # currently chosen option
    else:
        bg, fg = WHITE, INK         # normal button
    pygame.draw.rect(surface, bg, rect, border_radius=6)
    if not (primary or selected):
        pygame.draw.rect(surface, (232, 220, 205), rect, 2, border_radius=6)
    text(surface, label, rect.center, size, fg, bold=True, center=True)


def city_xy(city, rect=MAP):
    """Convert a city's 0-100 map position to screen pixels."""
    x, y = CITIES[city]
    return rect.x + x / 100 * rect.w, rect.y + y / 100 * rect.h


def short_path(path):
    """Path with short city names, e.g. 'Shebin -> Shohada -> Sadat'."""
    names = []
    for city in path:
        names.append(SHORT.get(city, city))
    return " -> ".join(names)


# ------------------------------------------------------------------
# PART 2 - Drawing the delivery man and his parcel
# (drawn only with squares, rectangles and polygons)
# ------------------------------------------------------------------
def draw_package(surface, x, y, s=1.0):
    """A little blocky parcel: front, top and side faces plus tape."""
    w, h, d = 34 * s, 28 * s, 10 * s     # width, height, depth
    # Top and side faces (lighter / darker) give the 3D block look.
    pygame.draw.polygon(surface, (222, 184, 135),
                        [(x - w / 2, y - h / 2), (x - w / 2 + d, y - h / 2 - d),
                         (x + w / 2 + d, y - h / 2 - d), (x + w / 2, y - h / 2)])
    pygame.draw.polygon(surface, (176, 132, 88),
                        [(x + w / 2, y - h / 2), (x + w / 2 + d, y - h / 2 - d),
                         (x + w / 2 + d, y + h / 2 - d), (x + w / 2, y + h / 2)])
    # Front face and tape cross.
    pygame.draw.rect(surface, (205, 164, 110),
                     (x - w / 2, y - h / 2, w, h))
    pygame.draw.rect(surface, (140, 102, 64),
                     (x - w / 2, y - h / 2, w, h), 2)
    pygame.draw.line(surface, (250, 230, 190), (x, y - h / 2), (x, y + h / 2), 4)
    pygame.draw.line(surface, (250, 230, 190), (x - w / 2, y), (x + w / 2, y), 4)


def draw_delivery_man(surface, pos, flip=False, done=False, scale=1.0):
    """The delivery man: a cute blocky (voxel-style) character.

    Everything is squares and flat faces - a cube head with a cap,
    a teal uniform, blocky arms and legs, a delivery backpack and
    a parcel in one hand. Drawn on a small canvas, then scaled
    down onto the map.
    """
    img = pygame.Surface((220, 240), pygame.SRCALPHA)
    line = (52, 64, 84)
    skin, skin_dark = (255, 205, 170), (238, 184, 148)
    teal, dark_teal = (45, 190, 190), (32, 150, 155)
    hair = (96, 64, 44)

    pygame.draw.ellipse(img, (0, 0, 0, 40), (58, 222, 104, 14))  # shadow

    # Delivery backpack peeking out behind his left shoulder.
    draw_package(img, 52, 150, s=1.15)

    # Legs (dark trousers) and blocky shoes.
    pygame.draw.rect(img, (62, 76, 110), (76, 190, 24, 34))
    pygame.draw.rect(img, (62, 76, 110), (108, 190, 24, 34))
    pygame.draw.rect(img, line, (76, 190, 24, 34), 3)
    pygame.draw.rect(img, line, (108, 190, 24, 34), 3)
    for fx in (68, 104):
        pygame.draw.rect(img, (70, 52, 40), (fx, 220, 36, 14))
        pygame.draw.rect(img, line, (fx, 220, 36, 14), 3)

    # Uniform body: top, side and front faces of the cube.
    pygame.draw.polygon(img, (94, 215, 210),
                        [(66, 152), (82, 138), (156, 138), (140, 152)])
    pygame.draw.polygon(img, dark_teal,
                        [(140, 152), (156, 138), (156, 198), (140, 212)])
    pygame.draw.rect(img, teal, (66, 152, 74, 60))
    pygame.draw.rect(img, line, (66, 152, 74, 60), 3)
    pygame.draw.line(img, dark_teal, (103, 152), (103, 212), 4)  # zipper
    pygame.draw.rect(img, YELLOW, (76, 162, 18, 14))             # badge
    pygame.draw.rect(img, line, (76, 162, 18, 14), 2)
    draw_package(img, 122, 190, s=0.62)                          # chest logo

    # Blocky arms with skin hands; right hand carries a parcel.
    pygame.draw.rect(img, dark_teal, (42, 156, 20, 34))
    pygame.draw.rect(img, line, (42, 156, 20, 34), 3)
    pygame.draw.rect(img, skin, (42, 188, 20, 18))
    pygame.draw.rect(img, line, (42, 188, 20, 18), 3)
    pygame.draw.rect(img, dark_teal, (144, 156, 20, 32))
    pygame.draw.rect(img, line, (144, 156, 20, 32), 3)
    pygame.draw.rect(img, skin, (144, 186, 20, 18))
    pygame.draw.rect(img, line, (144, 186, 20, 18), 3)
    draw_package(img, 178, 198, s=1.05)

    # Cube head: top, side and front faces.
    pygame.draw.polygon(img, skin_dark,
                        [(58, 58), (76, 40), (164, 40), (146, 58)])
    pygame.draw.polygon(img, skin_dark,
                        [(146, 58), (164, 40), (164, 122), (146, 140)])
    pygame.draw.rect(img, skin, (58, 58, 88, 82))
    pygame.draw.rect(img, line, (58, 58, 88, 82), 3)
    pygame.draw.lines(img, line, False,
                      [(58, 58), (76, 40), (164, 40), (164, 122),
                       (146, 140)], 3)
    pygame.draw.line(img, line, (146, 58), (164, 40), 3)
    pygame.draw.rect(img, skin, (46, 92, 12, 20))        # ear
    pygame.draw.rect(img, line, (46, 92, 12, 20), 3)

    # Hair at the sides and a teal delivery cap with a brim.
    pygame.draw.rect(img, hair, (58, 58, 12, 34))
    pygame.draw.rect(img, hair, (134, 58, 12, 30))
    pygame.draw.polygon(img, dark_teal,
                        [(54, 62), (72, 38), (168, 38), (150, 62)])
    pygame.draw.rect(img, teal, (54, 54, 96, 16))
    pygame.draw.rect(img, line, (54, 54, 96, 16), 3)
    pygame.draw.rect(img, dark_teal, (118, 66, 52, 10))  # cap brim
    pygame.draw.rect(img, line, (118, 66, 52, 10), 3)
    draw_package(img, 102, 62, s=0.42)                   # cap logo

    # Face: pixel eyes, eyebrows, nose, smile and pink cheeks.
    if done:    # happy closed eyes after a successful delivery
        for ex in (80, 112):
            pygame.draw.arc(img, line, (ex, 88, 18, 15), 3.3, 6.1, 4)
    else:
        for ex in (82, 114):
            pygame.draw.rect(img, line, (ex, 88, 12, 17))
            pygame.draw.rect(img, WHITE, (ex + 2, 90, 5, 6))
    pygame.draw.line(img, hair, (80, 82), (96, 80), 4)   # eyebrows
    pygame.draw.line(img, hair, (112, 80), (128, 82), 4)
    pygame.draw.rect(img, skin_dark, (100, 104, 10, 12))  # nose
    pygame.draw.arc(img, line, (88, 104, 34, 24), 3.5, 5.9, 4)  # smile
    pygame.draw.rect(img, (251, 183, 205), (64, 112, 13, 9))    # cheeks
    pygame.draw.rect(img, (251, 183, 205), (128, 112, 13, 9))

    size = (int(164 * scale), int(179 * scale))  # fit the map size
    img = pygame.transform.smoothscale(img, size)
    if flip:                                # mirror when walking left
        img = pygame.transform.flip(img, True, False)
    surface.blit(img, (pos[0] - size[0] / 2, pos[1] - size[1] / 2))

    if done:    # little square sparkles around the happy courier
        for dx, dy in ((-62, -58), (58, -66), (-70, -6), (66, -14)):
            pygame.draw.rect(surface, YELLOW,
                             (pos[0] + dx, pos[1] + dy, 9, 9))


# ------------------------------------------------------------------
# The map
# ------------------------------------------------------------------
def draw_map(surface, rect, state):
    pygame.draw.rect(surface, WHITE, rect.inflate(8, 8), border_radius=6)
    pygame.draw.rect(surface, MINT, rect, border_radius=4)

    # Blocky grass: a checkerboard of two greens, like game blocks.
    surface.set_clip(rect)
    block = 44
    for row in range(rect.h // block + 1):
        for col in range(rect.w // block + 1):
            if (row + col) % 2 == 0:
                pygame.draw.rect(surface, (205, 238, 214),
                                 (rect.x + col * block,
                                  rect.y + row * block, block, block))
    # Blocky clouds (clusters of white squares).
    for cx, cy in ((0.14, 0.10), (0.72, 0.07), (0.45, 0.92)):
        bx, by = rect.x + cx * rect.w, rect.y + cy * rect.h
        for dx, dy, w in ((0, 10, 74), (16, 0, 46), (44, 12, 52)):
            pygame.draw.rect(surface, WHITE, (bx + dx, by + dy, w, 20))
    # Blocky trees: brown trunk, green cube canopy.
    for cx, cy in ((0.06, 0.30), (0.24, 0.62), (0.60, 0.08), (0.90, 0.30),
                   (0.88, 0.82), (0.30, 0.90), (0.58, 0.55)):
        tx, ty = rect.x + cx * rect.w, rect.y + cy * rect.h
        pygame.draw.rect(surface, (150, 105, 70), (tx - 4, ty + 12, 9, 16))
        pygame.draw.rect(surface, (74, 190, 130), (tx - 17, ty - 22, 34, 34))
        pygame.draw.rect(surface, (52, 160, 105), (tx - 17, ty - 22, 34, 12))
    surface.set_clip(None)

    # Roads: thick white lines with a dashed middle.
    for a, b, _cost in ROADS:
        pa, pb = city_xy(a, rect), city_xy(b, rect)
        pygame.draw.line(surface, WHITE, pa, pb, 18)
        length = math.hypot(pb[0] - pa[0], pb[1] - pa[1])
        for i in range(int(length // 24)):
            t1, t2 = i * 24 / length, (i * 24 + 11) / length
            pygame.draw.line(surface, ROAD,
                             (pa[0] + (pb[0] - pa[0]) * t1,
                              pa[1] + (pb[1] - pa[1]) * t1),
                             (pa[0] + (pb[0] - pa[0]) * t2,
                              pa[1] + (pb[1] - pa[1]) * t2), 3)

    # Final path in orange, shown after the search animation.
    result = state["result"]
    if result and state["phase"] in ("moving", "done"):
        points = [city_xy(c, rect) for c in result["path"]]
        if len(points) > 1:
            pygame.draw.lines(surface, ORANGE, False, points, 10)

    # Road cost labels (simulated km) in little white pills.
    for a, b, cost in ROADS:
        pa, pb = city_xy(a, rect), city_xy(b, rect)
        mx, my = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        pill = pygame.Rect(0, 0, 36, 22)
        pill.center = (mx, my)
        pygame.draw.rect(surface, WHITE, pill, border_radius=3)
        text(surface, str(cost), pill.center, 13, GREY, bold=True, center=True)

    # Which cities are explored / expanding / on the path right now?
    explored, current, on_path = set(), None, set()
    if result:
        explored = set(result["explored"][:state["explored_shown"]])
        if state["phase"] == "searching" and state["explored_shown"]:
            current = result["explored"][state["explored_shown"] - 1]
        if state["phase"] in ("moving", "done"):
            on_path = set(result["path"])

    # City dots and name labels.
    for city in CITIES:
        x, y = city_xy(city, rect)
        if city == START:
            colour, r = YELLOW, 21
        elif (city in state["orders"] if state["multi"]
              else city == state["destination"]):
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
        pygame.draw.rect(surface, colour, marker, border_radius=5)
        pygame.draw.rect(surface, WHITE, marker, 3, border_radius=5)
        if city == current:     # pulsing square ring while expanding
            ring = marker.inflate(14, 14)
            pygame.draw.rect(surface, PURPLE, ring, 3, border_radius=8)

        label = font(15, True).render(city, True, INK)
        pill = label.get_rect(center=(x, y + 37)).inflate(16, 8)
        if city in ("Tala", "Berket El-Sabaa", "Quesna", "El-Shohada"):
            pill.center = (x, y - 37)
        if city == "Sers El-Layan":     # avoid overlapping Menouf's label
            pill.center = (x + 60, y - 4)
        pill.x = max(rect.x + 4, min(pill.x, rect.right - pill.w - 4))
        pill.y = max(rect.y + 4, min(pill.y, rect.bottom - pill.h - 4))
        pygame.draw.rect(surface, WHITE, pill, border_radius=4)
        surface.blit(label, label.get_rect(center=pill.center))

    # Blocky warehouse (start) and a parcel at the destination.
    hx, hy = city_xy(START, rect)
    pygame.draw.rect(surface, WHITE, (hx - 30, hy - 64, 60, 40))
    pygame.draw.rect(surface, INK, (hx - 30, hy - 64, 60, 40), 2)
    pygame.draw.polygon(surface, PINK,
                        [(hx - 37, hy - 64), (hx + 37, hy - 64), (hx, hy - 90)])
    pygame.draw.rect(surface, TEAL, (hx - 10, hy - 46, 20, 22))   # door
    text(surface, "WAREHOUSE", (hx, hy - 102), 13, INK, bold=True, center=True)
    targets = state["orders"] if state["multi"] else [state["destination"]]
    for target in targets:
        cx, cy = city_xy(target, rect)
        draw_package(surface, cx + 36, cy - 40, s=1.1 if state["multi"] else 1.3)

    draw_man_on_map(surface, rect, state)

    if rect == MAP:     # legend only on the big map, not the title preview
        items = [(YELLOW, "Warehouse"),
                 (PINK, "Order" if state["multi"] else "Destination"),
                 (PURPLE, "Expanding"), (TEAL, "Explored"),
                 (ORANGE, "Final path"), (WHITE, "Unvisited")]
        x, y = rect.x + 18, rect.bottom - 24
        pygame.draw.rect(surface, WHITE, (rect.x + 8, y - 14, 660, 36),
                         border_radius=6)
        for colour, name in items:
            pygame.draw.rect(surface, colour, (x, y - 3, 15, 15),
                             border_radius=3)
            pygame.draw.rect(surface, ROAD, (x, y - 3, 15, 15), 2,
                             border_radius=3)
            text(surface, name, (x + 19, y - 4), 12, INK, bold=True)
            x += 30 + font(12, True).size(name)[0] + 10


def draw_man_on_map(surface, rect, state):
    """Draw the delivery man at his current position, facing his direction."""
    x = rect.x + state["man"][0] / 100 * rect.w + 48
    x = max(rect.x + 90, min(x, rect.right - 90))   # keep him on the map
    bob = 3 * abs(math.sin(state["time"] * 9)) if state["phase"] == "moving" else 0
    y = rect.y + state["man"][1] / 100 * rect.h - 38 - bob

    flip = False
    if state["phase"] == "moving":
        path = state["result"]["path"]
        a, b = CITIES[path[state["path_index"]]], CITIES[path[state["path_index"] + 1]]
        flip = b[0] < a[0]          # walking west: mirror him
    draw_delivery_man(surface, (x, y), flip=flip,
               done=state["phase"] == "done",
               scale=min(rect.w / MAP.w, rect.h / MAP.h))

    if state["phase"] == "searching":
        text(surface, "? ? ?", (x + 40, y - 104), 24, PURPLE,
             bold=True, center=True)
    if state["phase"] == "done":
        text(surface, "DELIVERED!", (x, y - 112), 19, (34, 150, 90),
             bold=True, center=True)


# ------------------------------------------------------------------
# PART 4a - Button positions on the panel
# ------------------------------------------------------------------
def destination_buttons():
    """One button per destination city, in a grid of 3 columns."""
    buttons = {}
    for i, city in enumerate(DESTINATIONS):
        column = i % 3
        row = i // 3
        x = PANEL_X + column * 122
        y = 148 + row * 44
        buttons[city] = pygame.Rect(x, y, 114, 38)
    return buttons


def algorithm_buttons():
    """Four algorithm buttons in 2 columns, A* wide underneath."""
    buttons = {}
    names = ["BFS", "DFS", "UCS", "Greedy"]
    for i, name in enumerate(names):
        column = i % 2
        row = i // 2
        x = PANEL_X + column * 184
        y = 328 + row * 46
        buttons[name] = pygame.Rect(x, y, 176, 38)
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


# ------------------------------------------------------------------
# PART 4b - Screens: title, simulation, panel, compare, details
# ------------------------------------------------------------------
def draw_title(surface, state):
    surface.fill(CREAM)
    text(surface, "Menoufia Delivery Man", (WIDTH // 2, 58), 46,
         INK, bold=True, center=True)
    text(surface, "AI Principles Project  -  BFS  |  DFS  |  UCS  |  "
                  "Greedy Best-First  |  A*",
         (WIDTH // 2, 108), 18, GREY, bold=True, center=True)
    draw_map(surface, pygame.Rect(240, 150, 800, 492), state)
    button(surface, TITLE_START, "Start Delivery", primary=True, size=20)
    text(surface, "Pick a destination and a search algorithm, then watch "
                  "the delivery man find his way and deliver the parcel.",
         (WIDTH // 2, 748), 16, GREY, center=True)


def status_text(state):
    """The message in the pill at the top, per animation phase."""
    if state["phase"] == "idle":
        if state["multi"]:
            return "Pick the order cities and an algorithm, then Start"
        return "Choose a destination and an algorithm, then Start"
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
    pygame.draw.rect(surface, GREEN if won else WHITE, pill, border_radius=4)
    text(surface, status_text(state), pill.center, 15,
         WHITE if won else INK, bold=True, center=True)

    draw_map(surface, MAP, state)
    draw_panel(surface, state)

    if state["phase"] == "done":
        banner = pygame.Rect(MAP.centerx - 250, MAP.y + 16, 500, 50)
        pygame.draw.rect(surface, INK, banner, border_radius=8)
        banner_text = (f"All {len(state['orders'])} orders delivered!"
                       if state["multi"]
                       else "Parcel delivered to " + state["destination"])
        text(surface, banner_text,
             banner.center, 18, WHITE,
             bold=True, center=True)


def draw_panel(surface, state):
    panel = pygame.Rect(PANEL_X - 8, 84, 376, 688)
    pygame.draw.rect(surface, WHITE, panel, border_radius=4)

    heading = "1. Delivery orders" if state["multi"] else "1. Destination"
    text(surface, heading, (PANEL_X, 106), 17, INK, bold=True)
    button(surface, MULTI_TOGGLE, "Multi-order", selected=state["multi"],
           size=13)
    for city, rect in destination_buttons().items():
        selected = (city in state["orders"] if state["multi"]
                    else city == state["destination"])
        button(surface, rect, city, selected=selected, size=12)

    text(surface, "2. Search algorithm", (PANEL_X, 302), 17, INK,
         bold=True)
    labels = {"Greedy": "Greedy Best-First", "A*": "A* Search"}
    for name, rect in algorithm_buttons().items():
        button(surface, rect, labels.get(name, name),
               selected=name == state["algorithm"], size=14)

    button(surface, ACTIONS["start"], "Start Search", primary=True)
    button(surface, ACTIONS["pause"], "Resume" if state["paused"] else "Pause")
    button(surface, ACTIONS["reset"], "Reset")
    button(surface, ACTIONS["compare"], "Compare All 5")

    # Information box.
    info = pygame.Rect(PANEL_X, 574, 360, 182)
    pygame.draw.rect(surface, CREAM, info, border_radius=8)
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
    lines = [("Algorithm:", state["algorithm"]),
             ("Deliver to:", deliver_to),
             ("Courier now:", man_now)]
    if result:
        if state["multi"]:
            lines += [("Visit order:",
                       short_path([START] + result.get("stops", [])))]
        else:
            lines += [("Path:", short_path(result["path"]))]
        lines += [("Distance:", f"{result['cost']} km ({result['edges']} roads)"),
                  ("Explored:", f"{len(result['explored'])} cities"),
                  ("Status:", "Delivered!" if state["phase"] == "done"
                   else "searching / driving...")]
    elif state["multi"]:
        lines += [("Tip:", "Click cities to add or remove orders. "
                           "A* tries every visiting order.")]
    else:
        lines += [("Tip:", "Sadat City shows the biggest difference "
                           "between the five algorithms.")]
    if result:
        button(surface, DETAILS_BUTTON, "Details", size=13)
    y = info.y + 12
    for label, value in lines:
        text(surface, label, (info.x + 14, y), 13, GREY, bold=True)
        parts = wrap(value, 13, 230)
        for j, part in enumerate(parts):
            text(surface, part, (info.x + 112, y + j * 16), 13, INK, bold=True)
        y += 16 * len(parts) + 4


def draw_compare(surface, state):
    """Table of all five algorithms on the same start and destination."""
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((58, 64, 84, 140))
    surface.blit(shade, (0, 0))
    box = pygame.Rect(120, 86, 1040, 628)
    pygame.draw.rect(surface, WHITE, box, border_radius=6)
    text(surface, "Algorithm Comparison", (box.centerx, box.y + 38), 28,
         INK, bold=True, center=True)
    subtitle = (f"{START} -> deliver {len(state['orders'])} orders: " +
                ", ".join(SHORT.get(c, c) for c in state["orders"])
                if state["multi"]
                else f"{START} (warehouse)  ->  {state['destination']}")
    text(surface, subtitle,
         (box.centerx, box.y + 72), 16, GREY, center=True)

    columns = [("Algorithm", 150), ("Final Path", 460), ("Cost", 100),
               ("Roads", 90), ("Explored", 110)]
    x, y = box.x + 40, box.y + 108
    pygame.draw.rect(surface, MINT, (x - 12, y - 9, 964, 40), border_radius=6)
    for title, width in columns:
        text(surface, title, (x, y), 15, INK, bold=True)
        x += width

    y += 54
    for i, (name, result) in enumerate(state["compare_results"]):
        if i % 2 == 0:
            pygame.draw.rect(surface, CREAM, (box.x + 28, y - 9, 964, 58),
                             border_radius=6)
        x = box.x + 40
        text(surface, name, (x, y + 8), 16, INK, bold=True)
        x += 150
        for j, part in enumerate(wrap(short_path(result["path"]), 15, 440)):
            text(surface, part, (x, y + j * 20), 15, INK)
        x += 460
        text(surface, f"{result['cost']} km", (x, y + 8), 15, INK, bold=True)
        x += 100
        text(surface, str(result["edges"]), (x, y + 8), 15, INK)
        x += 90
        text(surface, str(len(result["explored"])), (x, y + 8), 15, INK)
        y += 62

    notes = ["BFS minimises roads, not km.   DFS guarantees nothing.",
             "UCS is optimal but explores everywhere.   Greedy is fast but can be fooled.",
             "A* uses f(n) = g(n) + h(n): optimal, with far fewer explored cities."]
    for note in notes:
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
    """Calculation breakdown of the current result, leg by leg."""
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
        lines.append("Visit order: " +
                     short_path([START] + result.get("stops", [])))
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
        else:  # A*
            calc = (f"g = {leg['cost']} km, h(start of leg) = "
                    f"{leg['h_start']}, f at start = {leg['h_start']}, "
                    f"f at goal = g = {leg['cost']}")
        lines.append("    " + calc)
        lines.append("    explored: " +
                     ", ".join(SHORT.get(c, c) for c in leg["explored"]))
        g_so_far += leg["cost"]
    lines.append(f"TOTAL: {result['cost']} km, {result['edges']} roads, "
                 f"{len(result['explored'])} explored steps "
                 "(summed over legs).")
    return lines


def draw_details(surface, state):
    """Overlay with the chosen algorithm's calculations, leg by leg."""
    shade = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    shade.fill((58, 64, 84, 140))
    surface.blit(shade, (0, 0))
    box = pygame.Rect(90, 56, 1100, 688)
    pygame.draw.rect(surface, WHITE, box, border_radius=6)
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


# ------------------------------------------------------------------
# PART 5 - State and actions (the logic Sara explains)
# ------------------------------------------------------------------
def new_state():
    """All GUI state in one dictionary. Drawing reads it, clicks change it."""
    state = {}
    state["screen"] = "title"            # title / simulation
    state["destination"] = "Sadat City"  # single-order destination
    state["algorithm"] = "A*"            # chosen algorithm name
    state["phase"] = "idle"              # idle/searching/moving/done
    state["result"] = None               # result dict from the search
    state["explored_shown"] = 0          # explored cities revealed so far
    state["search_timer"] = 0.0          # time since last reveal
    state["path_index"] = 0              # road segment he is walking
    state["segment_progress"] = 0.0      # 0..1 along that segment
    state["man"] = CITIES[START]         # courier position (map units)
    state["paused"] = False
    state["time"] = 0.0                  # clock for idle animation
    state["multi"] = False               # multi-order mode on/off
    state["orders"] = ["Tala", "El-Bagour", "Sers El-Layan", "Menouf"]
    state["compare_open"] = False
    state["compare_results"] = []
    state["details_open"] = False
    return state


def reset(state):
    """Back to idle: keep the choices, clear the animation."""
    state["phase"] = "idle"
    state["result"] = None
    state["explored_shown"] = 0
    state["search_timer"] = 0.0
    state["path_index"] = 0
    state["segment_progress"] = 0.0
    state["man"] = CITIES[START]
    state["paused"] = False
    state["compare_open"] = False
    state["details_open"] = False


def run_search(state, name):
    """One destination, or a multi-order route with the same algorithm.

    In multi-order mode the goal is to visit every order city; there
    is no single final city. A* also tries every visiting order, so
    its route is the fastest overall. The other algorithms drive to
    the nearest remaining order first, leg by leg.
    """
    search_function = ALGORITHMS[name]
    if state["multi"]:
        # A* tries every visiting order; the others go nearest-first.
        try_all = (name == "A*")
        return plan_deliveries(START, state["orders"], search_function,
                               try_all_orders=try_all)
    return search_function(START, state["destination"])


def start_search(state):
    """Run the chosen algorithm, then animate: search, drive, deliver."""
    state["result"] = run_search(state, state["algorithm"])
    state["phase"] = "searching"     # animate explored, then walk path
    state["explored_shown"] = 0
    state["search_timer"] = 0.0
    state["path_index"] = 0
    state["segment_progress"] = 0.0
    state["man"] = CITIES[START]
    state["paused"] = False
    state["compare_open"] = False
    state["details_open"] = False


def compare_all(state):
    """Run all five algorithms on the same input, for the table."""
    results = []
    for name in ALGORITHMS:
        result = run_search(state, name)
        results.append((name, result))
    state["compare_results"] = results
    state["compare_open"] = True


def update(state, dt):
    """Advance the animation by dt seconds."""
    state["time"] += dt
    if state["paused"] or state["compare_open"] or state["details_open"]:
        return

    if state["phase"] == "searching":
        state["search_timer"] += dt
        if state["search_timer"] >= 0.55:       # reveal one city at a time
            state["search_timer"] = 0.0
            state["explored_shown"] += 1
            if state["explored_shown"] > len(state["result"]["explored"]):
                state["phase"] = "moving"

    elif state["phase"] == "moving":
        path = state["result"]["path"]
        a, b = CITIES[path[state["path_index"]]], CITIES[path[state["path_index"] + 1]]
        segment = math.hypot(b[0] - a[0], b[1] - a[1])
        state["segment_progress"] += dt * 15 / segment   # walking speed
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
    for city, rect in destination_buttons().items():
        if rect.collidepoint(pos):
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
    for name, rect in algorithm_buttons().items():
        if rect.collidepoint(pos):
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


# ------------------------------------------------------------------
# PART 5b - Main loop: events -> update -> draw, 60 times/second
# (async so the same file also runs in the browser)
# ------------------------------------------------------------------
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
        await asyncio.sleep(0)      # let the browser breathe

    pygame.quit()


if __name__ == "__main__":
    asyncio.run(main())
