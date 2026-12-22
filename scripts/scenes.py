"""scenes: a library of ready cut-aways for the ideas people explain most often.

    python scenes.py                                      list the scenes
    python scenes.py supply_chain                         render one, annotated, in the default colour
    python scenes.py supply_chain teal light modern clean any colour, variant and type set; clean = no words
    python scenes.py all [colour] [variant]               every scene into ./out/scenes/
    python scenes.py bank fa                              in Persian (right to left) or Spanish (es)

Each scene is a function of t (seconds into the loop), so it is also a seamless loop, and carries its own words
(a question, an answer line and three labels, written to the voice guide). Use one as it is, change the words with
build(name, words={...}), or copy its draw function as the start of a new picture.
"""

import functools
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from components import *
from kit import C, T

BASE = 960  # ground line of every scene
TEXT = [(40, 40, 760, 230), (40, 400, 440, 1000), (1520, 260, 1900, 1000)]  # kept free of twinkles
L1, L2, R1, R2 = (72, 440), (72, 720), (1580, 360), (1580, 680)
ZY = BASE + 30  # scenes are enlarged about (960, ZY)  # label slots
SCENES = {}


def scene(title, answer, labels, alt, centre=(960, 600), lit=(960, 700, 420), focus=(420, 260, 1500, 990), zoom=1.1):
    """Register a draw(p) -> (svg, anchors) function. labels = [(slot, anchor key, title, text)]."""

    def reg(fn):
        SCENES[fn.__name__] = dict(
            draw=fn, title=title, answer=answer, labels=labels, alt=alt, centre=centre, lit=lit, focus=focus, zoom=zoom
        )
        return fn

    return reg


def building(x, w, floors, roof=None, n=3, tints=None, base=BASE):
    """Cut-away building standing on `base`. floors = heights, ground floor first.
    Returns (svg, rooms, inner) with rooms[i] = (x0, floor_y, width, height) and inner = (x, y, w, h) of the cavity."""
    t = 14
    H = sum(floors) + 2 * t
    top = base - H
    s = [shell(x, top, w, H)]
    x0, w0 = x + t, w - 2 * t
    rooms, y = [], base - t
    tints = tints or ["ROOM"] * len(floors)
    for h, tint in zip(floors, tints):
        s.append(room(x0, y - h, w0, h, tint))
        rooms.append((x0, y, w0, h))
        y -= h
    s += [slab(rx, fy, rw) for rx, fy, rw, _ in rooms[1:]]
    if roof == "saw":
        s.append(sawtooth_roof(x, top, w, n))
    elif roof == "gable":
        s.append(gable(x, top, w))
    elif roof == "flat":
        s.append(rrect(x - 6, top - 10, w + 12, 12, 2, T.V400, f'stroke="{T.IN900}" stroke-width="2"'))
    return "".join(s), rooms, (x0, top + t, w0, H - 2 * t)


def zoomer(z):
    """Map a point of the drawing to the canvas after the scene's enlargement."""
    return lambda pt: (960 + (pt[0] - 960) * z, ZY + (pt[1] - ZY) * z)


def lightmask(rect, op=0.8):
    """Multiply the light mask over a cavity so rooms fall off away from the scene's one light."""
    x, y, w, h = rect
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#litmask)" style="mix-blend-mode:multiply" opacity="{op}"/>'


def ground(x0, x1, y=BASE):
    return plinth(x0, y, x1 - x0)


def stand(x, y, w=90, h=60, kind="bars", p=0.0):
    """Free-standing display on a post, its foot on y."""
    return line((x + w / 2, y), (x + w / 2, y - 40), T.L200, 2.4) + screen(x, y - 40 - h, w, h, kind, p)


def wire(pts, kind, p, cycles=20, gap=14, w=4):
    return cable(pts, w) + flow(pts, kind, p, cycles, gap=gap)


# =====================================================================================================
# the library
# =====================================================================================================
@scene(
    ["How does a parcel reach", "your door?"],
    "Made, stored, then driven: every hand-off is a lit link.",
    [
        (L1, "factory", "The factory", "Parts become products on the line, checked before they leave."),
        (R1, "store", "The warehouse", "Stock waits on the shelves until an order calls it out."),
        (R2, "van", "The last mile", "The shortest trip and the dearest: one van, many doors."),
    ],
    "Cut-away of a factory and a warehouse, with a van carrying a lit parcel along a road to a house.",
    lit=(930, 820, 380),
)
def supply_chain(p):
    s = [ground(440, 1500)]
    fac, fr, _ = building(460, 260, [150, 124], "saw", 3, ["ROOM_WARM", "ROOM"])
    wh, wr, wi = building(760, 250, [230], "gable", tints=["ROOM_COOL"])
    s += [fac, wh]
    (x0, fy, _, _), (x1, fy1, _, _) = fr
    s += [conveyor(x0 + 10, fy - 26, 200), crate(x0 + 40, fy - 26), crate(x0 + 100, fy - 26), crate(x0 + 160, fy - 26)]
    s += [machine(x0 + 150, fy - 40, 50, 60), standing(x0 + 20, fy, 1, reach=(x0 + 40, fy - 36))]
    s += [pendant_lamp(x0 + 60, fy - 150, 30), pendant_lamp(x0 + 170, fy - 150, 30)]
    s += [
        desk(x1 + 20, fy1),
        seated(x1 + 44, fy1 - 14),
        cabinet(x1 + 110, fy1),
        standing(x1 + 180, fy1, -1, reach=(x1 + 150, fy1 - 30)),
    ]
    s += [screen(x1 + 140, fy1 - 100, 60, 40, "bars", p)]
    X, F0, W, _ = wr[0]
    s += [shelf(X + 10, F0, 66, 150, 5, seed=2), shelf(X + 86, F0, 66, 150, 5, seed=5, lit=0.25)]
    s += [ladder(X + 150, F0 - 150, F0), standing(X + 196, F0, -1, carry=True), pendant_lamp(X + 110, F0 - 230, 40, 60)]
    s += [lightmask(wi)]
    s += [road(1030, BASE - 14, 330), truck(1190, BASE - 14, 0.9), house(1384, BASE, 96, 66)]
    s += [flow([(700, BASE - 30), (800, BASE - 30)], "energy", p, 12, gap=12)]
    s += [flow([(1000, BASE - 22), (1300, BASE - 22), (1400, BASE - 22)], "energy", p, 20, gap=14)]
    return "".join(s), dict(factory=(x0 + 100, fy - 60), store=(X + 90, F0 - 120), van=(1190, BASE - 60))


@scene(
    ["Where does a dashboard's", "number come from?"],
    "Records flow in, get cleaned, stored and counted, then shown.",
    [
        (L1, "src", "The sources", "Shops, homes and machines each write down what just happened."),
        (R1, "proc", "The cleaning hall", "Duplicates go, gaps are flagged, and every record gets a time."),
        (R2, "dash", "The dashboard", "One number, kept fresh, with the trail behind it."),
    ],
    "Homes and a shop send glowing records along pipes into a hall of servers, then a store, then a big screen.",
    lit=(910, 760, 380),
)
def data_pipeline(p):
    s = [ground(440, 1500)]
    s += [house(470, BASE, 90, 60), house(470, BASE - 140, 90, 60, lit=False)]
    s += [plinth(460, BASE - 140, 110, 10)]
    hall, hr, hi = building(700, 330, [140, 130], "flat", tints=["ROOM_COOL", "ROOM"])
    s += [hall]
    (x0, f0, _, _), (x1, f1, _, _) = hr
    s += [server_rack(x0 + 14 + i * 62, f0, 50, 110, 6, p, seed=i) for i in range(3)]
    s += [machine(x0 + 210, f0, 60, 70), standing(x0 + 196, f0, 1, reach=(x0 + 214, f0 - 40))]
    s += [desk(x1 + 30, f1), seated(x1 + 54, f1 - 14), desk(x1 + 140, f1), seated(x1 + 164, f1 - 14)]
    s += [screen(x1 + 200, f1 - 100, 70, 46, "line", p), pendant_lamp(x1 + 120, f1 - 130, 30)]
    s += [lightmask(hi)]
    st, sr, _ = building(1060, 160, [200], "gable", tints=["ROOM_DEEP"])
    X, F0, _, _ = sr[0]
    s += [st, shelf(X + 8, F0, 56, 130, 4, seed=7), shelf(X + 70, F0, 56, 130, 4, seed=8, lit=0.3)]
    s += [stand(1300, BASE, 150, 96, "bars", p), standing(1474, BASE, -1, reach=(1450, BASE - 100))]
    s += [wire([(560, BASE - 30), (650, BASE - 30), (650, BASE - 60), (714, BASE - 60)], "info", p)]
    s += [wire([(560, BASE - 170), (650, BASE - 170), (650, BASE - 200), (714, BASE - 200)], "info", p)]
    s += [wire([(1016, BASE - 60), (1074, BASE - 60)], "info", p, 8)]
    s += [wire([(1206, BASE - 80), (1250, BASE - 80), (1250, BASE - 140), (1300, BASE - 140)], "info", p, 10)]
    return "".join(s), dict(src=(520, BASE - 50), proc=(x0 + 100, f0 - 80), dash=(1375, BASE - 150))


@scene(
    ["How does a data centre", "stay cool?"],
    "Cold water carries the servers' heat up and out through the roof.",
    [
        (L1, "racks", "The server halls", "Rows of machines turn power into answers, and into heat."),
        (R1, "roof", "The chillers", "Warm water rises, gives its heat to the night air and falls again."),
        (R2, "ctl", "The control room", "Two people watch a thousand numbers, mostly temperature."),
    ],
    "Cut-away data centre with rows of server racks, coolant pipes looping to chillers on the roof and a lit control room.",
    lit=(1140, 860, 420),
)
def data_centre(p):
    s = [ground(440, 1500)]
    b, rr, inner = building(500, 780, [150, 150], "flat", tints=["ROOM_COOL", "ROOM_COOL"])
    s += [b]
    (x0, f0, w0, _), (x1, f1, _, _) = rr
    s += [wall(x0 + 540, f0 - 150, 150), room(x0 + 543, f0 - 150, w0 - 543, 150, "ROOM_WARM")]
    for k, (yy, nr) in enumerate(((f1, 8), (f0, 7))):
        s += [server_rack(x0 + 20 + i * 64, yy, 50, 116, 7, p, seed=i + 9 * k) for i in range(nr)]
    s += [standing(x0 + 300, f1, 1, reach=(x0 + 316, f1 - 60)), standing(x0 + 168, f0, -1, carry=True)]
    s += [desk(x0 + 600, f0, 80), seated(x0 + 630, f0 - 14), screen(x0 + 580, f0 - 110, 60, 40, "line", p)]
    s += [screen(x0 + 650, f0 - 110, 60, 40, "bars", p), clock(x0 + 700, f0 - 132, 11, p)]
    s += [pendant_lamp(x0 + 640, f0 - 150, 26)]
    top = inner[1] - 14
    s += [tank(560 + i * 130, top - 10, 70, 60, 0.6) for i in range(5)]
    s += [rrect(540, top - 12, 660, 6, 2, T.IN700)]
    pipe_pts = [(620, top - 10), (620, f1 - 130), (1150, f1 - 130), (1150, top - 10)]
    s += [
        pipe([(530, f0 - 20), (530, top - 30), (600, top - 30)], 8),
        flow([(530, f0 - 20), (530, top - 30), (600, top - 30)], "water", p, 16, gap=16),
    ]
    s += [flow(pipe_pts, "water", p, 30, gap=18)]
    s += [flow([(x0 + 45 + i * 128, f1 - 120), (x0 + 45 + i * 128, top - 6)], "energy", p, 6, gap=12) for i in range(4)]
    s += [lightmask(inner, 0.7)]
    s += [pylon(1400, BASE, 190), battery(1330, BASE - 120, 34, 110, 0.75, 5)]
    s += [cable([(1343, BASE - 160 + 3), (1300, BASE - 120), (1280, BASE - 60)], 2)]
    return "".join(s), dict(racks=(x0 + 200, f1 - 60), roof=(820, top - 50), ctl=(x0 + 640, f0 - 60))


@scene(
    ["How does power reach", "a home?"],
    "Made far away, stepped down, then shared street by street.",
    [
        (L1, "farm", "The wind and sun farm", "Free fuel, uneven hours: the output rises and falls with the weather."),
        (R1, "line", "The high-voltage line", "High voltage loses less on the long run across the country."),
        (R2, "sub", "The substation", "Steps the voltage down and keeps a battery for the evening peak."),
    ],
    "Wind turbines and solar panels feed glowing power lines over pylons to a substation and a street of lit homes.",
    lit=(1180, 860, 360),
)
def power_grid(p):
    s = [ground(440, 1500)]
    s += [turbine(480 + i * 90, BASE, 210 - i * 20, p, 1) for i in range(3)]
    s += [solar_panel(470, BASE, 70), solar_panel(560, BASE, 70)]
    a, b = 820, 1020
    for x in (a, b):
        s.append(pylon(x, BASE, 230))
    ty = BASE - 230 * 0.86
    span1 = curve((700, BASE - 120), (a - 69, ty), 30)
    span2 = curve((a + 69, ty), (b - 69, ty), 40)
    span3 = curve((b + 69, ty), (1130, BASE - 150), 30)
    for sp in (span1, span2, span3):
        s += [
            path(P(sp, False), "none", f'stroke="{T.CABLE_DARK}" stroke-width="3"'),
            flow(sp, "energy", p, 12, gap=14),
        ]
    sub, sr, si = building(1120, 160, [150], "flat", tints=["ROOM_WARM"])
    X, F0, _, _ = sr[0]
    s += [
        sub,
        machine(X + 10, F0, 60, 80),
        battery(X + 86, F0 - 110, 36, 108, 0.6, 5),
        standing(X + 76, F0, -1, reach=(X + 60, F0 - 50)),
    ]
    s += [lightmask(si, 0.7)]
    s += [house(1310 + i * 64, BASE, 54, 44, lit=i != 1) for i in range(3)]
    s += [wire([(1266, BASE - 30), (1300, BASE - 30), (1300, BASE - 6), (1500, BASE - 6)], "energy", p, 16)]
    return "".join(s), dict(farm=(560, BASE - 200), line=(920, ty + 30), sub=(X + 60, F0 - 70))


@scene(
    ["What happens when you", "open a web page?"],
    "Your request crosses the network to a server, and the page comes back.",
    [
        (L1, "you", "You", "One click sends a short request: which page, in which language."),
        (R1, "net", "The exchange", "Routers pass the request on, hop by hop, in a few thousandths of a second."),
        (R2, "srv", "The server", "Finds the page, packs it up and sends it back the same way."),
    ],
    "A person at a lit desk at home, cables through an exchange building to a server hall, with information flowing both ways.",
    lit=(560, 860, 300),
)
def internet(p):
    s = [ground(440, 1500)]
    hm, hr, hi = building(460, 200, [130], "gable", tints=["ROOM_WARM"])
    X, F0, _, _ = hr[0]
    s += [hm, desk(X + 30, F0, 70), seated(X + 56, F0 - 14), screen(X + 70, F0 - 86, 50, 34, "bars", p)]
    s += [pendant_lamp(X + 70, F0 - 130, 26), cabinet(X + 130, F0)]
    s += [lightmask(hi, 0.7)]
    ex, er, _ = building(830, 200, [170], "flat", tints=["ROOM"])
    X2, F2, _, _ = er[0]
    s += [ex, server_rack(X2 + 14, F2, 46, 120, 7, p, 3), server_rack(X2 + 70, F2, 46, 120, 7, p, 4)]
    s += [standing(X2 + 140, F2, -1, reach=(X2 + 120, F2 - 50))]
    sv, sr, _ = building(1180, 300, [120, 120], "flat", tints=["ROOM_COOL", "ROOM_COOL"])
    (X3, F3, _, _), (X4, F4, _, _) = sr
    s += [sv] + [server_rack(X3 + 10 + i * 64, F3, 50, 100, 6, p, i) for i in range(4)]
    s += [server_rack(X4 + 10 + i * 64, F4, 50, 100, 6, p, i + 4) for i in range(4)]
    out = [(660, F0 - 40), (750, F0 - 40), (750, F2 - 130), (844, F2 - 130)]
    back = [(844, F2 - 100), (770, F2 - 100), (770, F0 - 20), (660, F0 - 20)]
    out2 = [(1030, F2 - 130), (1194, F2 - 130)]
    back2 = [(1194, F2 - 100), (1030, F2 - 100)]
    for pts in (out, out2):
        s += [wire(pts, "info", p, 14)]
    for pts in (back, back2):
        s += [cable(pts, 3), flow(pts, "energy", p, 14, gap=14)]
    return "".join(s), dict(you=(X + 56, F0 - 50), net=(X2 + 60, F2 - 140), srv=(X3 + 150, F3 - 60))


@scene(
    ["Who does what on", "a team?"],
    "Leads set direction, makers build, and support keeps it running.",
    [
        (L1, "lead", "The leads", "Decide what matters this month, and what can wait."),
        (L2, "make", "The makers", "Turn the plan into finished work, one piece at a time."),
        (R2, "help", "The support crew", "Tools, supplies and answers, so nobody waits."),
    ],
    "A three-storey cut-away office: leads at a board on top, makers at benches in the middle, support staff below.",
    lit=(960, 700, 380),
)
def org_team(p):
    s = [ground(560, 1360)]
    b, rr, inner = building(600, 720, [130, 130, 130], "saw", 6, ["ROOM", "ROOM_WARM", "ROOM_DEEP"])
    s += [b]
    (x0, f0, w0, _), (x1, f1, _, _), (x2, f2, _, _) = rr
    s += [wall(x0 + 600, f0 - 390 + 10, 380)]
    s += [stand(x2 + 30, f2, 110, 64, "line", p), standing(x2 + 160, f2, -1, reach=(x2 + 136, f2 - 76))]
    s += [desk(x2 + 220, f2, 80), seated(x2 + 250, f2 - 14), desk(x2 + 340, f2, 80), seated(x2 + 370, f2 - 14, -1)]
    s += [pendant_lamp(x2 + 260, f2 - 130, 28), pendant_lamp(x2 + 470, f2 - 130, 28), clock(x2 + 530, f2 - 90, 13, p)]
    s += [machine(x1 + 20, f1, 64, 74), standing(x1 + 100, f1, -1, reach=(x1 + 80, f1 - 40))]
    s += [
        desk(x1 + 160, f1, 80),
        seated(x1 + 190, f1 - 14),
        machine(x1 + 300, f1, 60, 66),
        standing(x1 + 380, f1, -1, reach=(x1 + 360, f1 - 36)),
    ]
    s += [
        desk(x1 + 430, f1, 80),
        seated(x1 + 460, f1 - 14),
        pendant_lamp(x1 + 200, f1 - 130, 28),
        pendant_lamp(x1 + 420, f1 - 130, 28),
    ]
    s += [cabinet(x0 + 20, f0), cabinet(x0 + 54, f0), shelf(x0 + 100, f0, 90, 100, 3, seed=4)]
    s += [
        standing(x0 + 230, f0, 1, carry=True),
        standing(x0 + 300, f0, -1),
        crate(x0 + 360, f0, 18),
        crate(x0 + 382, f0, 18),
    ]
    s += [ladder(x0 + 440, f0 - 120, f0), standing(x0 + 500, f0, -1, reach=(x0 + 470, f0 - 60))]
    lift = x0 + 640
    s += [rrect(lift - 20, f2 - 120, 40, 380, 0, T.IN800, 'opacity="0.6"'), ladder(lift - 8, f2 - 120, f0)]
    s += [flow([(lift - 26, f2 - 100), (lift - 26, f0 - 10)], "info", p, 20, gap=16)]
    s += [flow([(lift + 26, f0 - 10), (lift + 26, f2 - 100)], "energy", p, 20, gap=16)]
    s += [lightmask(inner, 0.75)]
    return "".join(s), dict(lead=(x2 + 90, f2 - 90), make=(x1 + 52, f1 - 60), help=(x0 + 460, f0 - 80))


@scene(
    ["Why do most visitors", "never buy?"],
    "Each step asks a little more, and only a few go all the way.",
    [
        (L1, "look", "The visitors", "Many arrive, look around and leave. That is normal."),
        (R1, "try", "The interested", "Fewer stay to read, compare and ask a question."),
        (R2, "buy", "The buyers", "A handful say yes. Small gains here count the most."),
    ],
    "A building of four floors that narrows downward like a funnel: crowds on top, one buyer carrying a lit parcel at the bottom.",
    centre=(960, 620),
    lit=(960, 900, 260),
)
def sales_funnel(p):
    s = [ground(820, 1100)]
    tiers = [(780, 120, 9), (560, 116, 6), (360, 112, 3), (190, 120, 1)]
    y = BASE
    boxes = []
    for w, h, _ in reversed(tiers):
        boxes.insert(0, (960 - w / 2, y - h, w, h))
        y -= h
    for i, ((x, top, w, h), (_, _, n)) in enumerate(zip(boxes, tiers)):
        s.append(shell(x, top, w, h, 0, 12, ["ROOM", "ROOM", "ROOM_WARM", "ROOM_WARM"][i]))
        fy = top + h - 12
        for k in range(n):
            fx = x + 40 + (w - 80) * (k + 0.5) / n
            if i == 3:
                s += [pendant_lamp(960, top + 12, 26, 60), standing(fx, fy, 1, carry=True)]
            elif i == 2:
                s += [desk(fx - 30, fy, 56), seated(fx - 6, fy - 14, 1 if k % 2 else -1)]
            else:
                s += [standing(fx, fy, 1 if (k + i) % 2 else -1, reach=(fx + 14, fy - 30) if k % 3 == 0 else None)]
        if i < 3:
            s += [screen(x + w - 90, top + 22, 54, 36, "bars", p)] if i == 0 else []
            s += [flow([(960, fy - 6), (960, fy + 30)], "energy", p, 4, gap=12)]
    x0, top0, w0, _ = boxes[0]
    s += [standing(x0 - 30, top0 + 108, -1), standing(x0 - 80, top0 + 108, -1), standing(x0 + w0 + 40, top0 + 108, 1)]
    s += [plinth(x0 - 110, top0 + 108, 110, 8), plinth(x0 + w0, top0 + 108, 110, 8)]
    s += [glow(960, BASE - 60, 220, 120, op=0.7)]
    return "".join(s), {
        "look": (x0 + 120, top0 + 60),
        "try": (boxes[1][0] + boxes[1][2] - 60, boxes[1][1] + 60),
        "buy": (960, BASE - 50),
    }


@scene(
    ["How does a lab turn", "questions into results?"],
    "Observe, test and write it down, then check it all again.",
    [
        (L1, "dome", "The observatory", "Every result starts as something someone noticed."),
        (L2, "bench", "The bench", "Tests change one thing at a time and keep the rest still."),
        (R2, "lib", "The library", "Results are written up, filed and read by the next team."),
    ],
    "A domed laboratory in cut-away: an orrery under the dome, benches and machines below, and a library on the ground floor.",
    centre=(960, 560),
    lit=(960, 400, 420),
)
def research_lab(p):
    s = [ground(560, 1360)]
    b, rr, inner = building(620, 680, [140, 140], tints=["ROOM_DEEP", "ROOM_COOL"])
    top = inner[1] - 14
    s += [dome(960, top, 330, 230, 5, 16, True, 160), b]
    s += [orrery(960, top - 70, 90, p), standing(840, top, 1, reach=(870, top - 60)), standing(1080, top, -1)]
    (x0, f0, _, _), (x1, f1, _, _) = rr
    s += [
        machine(x1 + 20, f1, 64, 76),
        desk(x1 + 120, f1, 80),
        seated(x1 + 150, f1 - 14),
        screen(x1 + 210, f1 - 104, 60, 40, "line", p),
    ]
    s += [
        machine(x1 + 330, f1, 56, 64),
        standing(x1 + 410, f1, -1, reach=(x1 + 380, f1 - 40)),
        desk(x1 + 460, f1, 80),
        seated(x1 + 490, f1 - 14, -1),
    ]
    s += [pendant_lamp(x1 + 160, f1 - 140, 30), pendant_lamp(x1 + 470, f1 - 140, 30)]
    s += [shelf(x0 + 14 + i * 84, f0, 76, 110, 4, "books", seed=i, lit=0.08) for i in range(3)]
    s += [
        ladder(x0 + 260, f0 - 110, f0),
        desk(x0 + 330, f0, 90),
        seated(x0 + 362, f0 - 14),
        stand(x0 + 460, f0, 120, 70, "bars", p),
    ]
    s += [standing(x0 + 600, f0, -1, reach=(x0 + 570, f0 - 80))]
    s += [
        flow([(960, top - 20), (960, f1 - 110)], "info", p, 10, gap=16),
        flow([(x1 + 520, f1 - 40), (x1 + 520, f0 - 20), (x0 + 420, f0 - 20)], "info", p, 14, gap=16),
    ]
    s += [lightmask(inner, 0.7)]
    return "".join(s), dict(dome=(900, top - 120), bench=(x1 + 52, f1 - 60), lib=(x0 + 520, f0 - 90))


@scene(
    ["How does a model learn", "from examples?"],
    "It guesses, measures the miss and adjusts, millions of times.",
    [
        (L1, "data", "The examples", "Labelled cases, each one a question with its answer."),
        (R1, "core", "The model", "Guesses an answer and compares it with the right one."),
        (R2, "loss", "The score", "The miss shrinks with each pass until it stops improving."),
    ],
    "Shelves of examples ride a conveyor into a hall of servers around a glowing core, with a falling error line on a screen.",
    centre=(1000, 600),
    lit=(1000, 700, 400),
)
def model_training(p):
    s = [ground(440, 1500)]
    wh, wr, _ = building(460, 220, [210], "gable", tints=["ROOM_DEEP"])
    X, F0, _, _ = wr[0]
    s += [wh, shelf(X + 10, F0, 80, 150, 5, seed=11, lit=0.3), shelf(X + 96, F0, 80, 150, 5, seed=12, lit=0.3)]
    hall, hr, hi = building(740, 520, [300], "flat", tints=["ROOM_COOL"])
    X2, F2, W2, _ = hr[0]
    s += [hall, conveyor(680, F0 - 20, 140)] + [crate(690 + i * 34 + 34 * (p * 4 % 1), F0 - 20, 14) for i in range(3)]
    s += [server_rack(X2 + 14 + i * 58, F2, 48, 124, 7, p, i) for i in range(2)]
    s += [server_rack(X2 + W2 - 62 - i * 58, F2, 48, 124, 7, p, i + 5) for i in range(2)]
    s += [
        thinking_core(1000, F2 - 150, 70, p),
        standing(930, F2, 1, reach=(948, F2 - 90)),
        standing(1070, F2, -1, reach=(1052, F2 - 90)),
    ]
    s += [lightmask(hi, 0.65)]
    s += [stand(1300, BASE, 150, 96, "line", p), standing(1480, BASE, -1, reach=(1456, BASE - 100))]
    loop = [(1375, BASE - 140), (1375, F2 - 330), (1000, F2 - 330), (1000, F2 - 224)]
    s += [cable(loop, 2), flow(loop, "info", p, 30, gap=16)]
    return "".join(s), dict(data=(X + 90, F0 - 100), core=(1040, F2 - 180), loss=(1375, BASE - 180))


@scene(
    ["How does clean water", "reach a tap?"],
    "Rain fills the reservoir; it is cleaned, stored high, then piped home.",
    [
        (L1, "res", "The reservoir", "Rain and rivers fill it. The level is watched every hour."),
        (R1, "tower", "The water tower", "Height is pressure: the tower pushes water uphill to every tap."),
        (R2, "plant", "The treatment plant", "Settles, filters and disinfects, then tests what leaves."),
    ],
    "Rain falls on a reservoir; water flows through a treatment plant, up a water tower and down to houses.",
    lit=(900, 860, 320),
)
def water_supply(p):
    s = [ground(440, 1500)]
    s += [cloud(560, 520, 1.0, p, rain=True, bolt=False)]
    s += [
        rrect(462, BASE - 64, 200, 64, 2, T.B600, f'stroke="{T.IN900}" stroke-width="1.5" opacity="0.85"'),
        rrect(450, BASE - 80, 12, 80, 2, T.IN700, f'stroke="{T.IN900}" stroke-width="1.5"'),
        path(
            P([(662, BASE - 80), (690, BASE - 80), (706, BASE), (662, BASE)]),
            "url(#metalh)",
            f'stroke="{T.IN900}" stroke-width="2"',
        ),
    ]
    s += [
        line(
            (480 + i * 44, BASE - 50 + 14 * (i % 2)),
            (510 + i * 44, BASE - 50 + 14 * (i % 2)),
            T.B200,
            1.6,
            'opacity="0.7"',
        )
        for i in range(4)
    ]
    pl, pr, pi = building(760, 300, [170], "flat", tints=["ROOM_COOL"])
    X, F0, _, _ = pr[0]
    s += [pl, tank(X + 14, F0, 70, 110, 0.8), tank(X + 100, F0, 70, 110, 0.5), machine(X + 190, F0, 60, 70)]
    s += [standing(X + 266, F0, -1, reach=(X + 240, F0 - 50)), pendant_lamp(X + 140, F0 - 170, 30)]
    s += [lightmask(pi, 0.7)]
    tx = 1180
    s += [
        line((tx + 8, BASE), (tx + 18, BASE - 220), T.L200, 3),
        line((tx + 72, BASE), (tx + 62, BASE - 220), T.L200, 3),
    ]
    s += [
        line((tx + 12, BASE - 70), (tx + 68, BASE - 150), T.L200, 1.4),
        line((tx + 68, BASE - 70), (tx + 12, BASE - 150), T.L200, 1.4),
    ]
    s += [tank(tx, BASE - 220, 80, 100, 0.65), ladder(tx + 34, BASE - 220, BASE)]
    s += [house(1300, BASE, 70, 50), house(1400, BASE, 70, 50, lit=False)]
    w = lambda pts: pipe(pts, 7) + flow(pts, "water", p, 20, gap=16)
    s += [
        w([(706, BASE - 20), (774, BASE - 20)]),
        w([(1046, BASE - 30), (1120, BASE - 30), (1120, BASE - 300), (1200, BASE - 300), (1200, BASE - 320)]),
    ]
    s += [w([(1240, BASE - 230), (1240, BASE - 260), (1290, BASE - 260), (1290, BASE - 10), (1480, BASE - 10)])]
    return "".join(s), dict(res=(560, BASE - 40), tower=(tx + 40, BASE - 280), plant=(X + 100, F0 - 80))


@scene(
    ["What keeps a hospital", "running at night?"],
    "Wards rest while the lab, the desk and the ambulance bay stay awake.",
    [
        (L1, "ward", "The ward", "Quiet, but never unwatched: a nurse walks the beds every hour."),
        (L2, "lab", "The lab", "Samples arrive all night; results go back within the hour."),
        (R2, "bay", "The ambulance bay", "The doors that never close, with a team ready inside."),
    ],
    "A three-storey hospital in cut-away: a ward of beds on top, a lab in the middle, an ambulance bay and front desk below.",
    lit=(1000, 760, 380),
)
def hospital(p):
    s = [ground(500, 1460)]
    b, rr, inner = building(560, 760, [140, 130, 130], "flat", tints=["ROOM", "ROOM_COOL", "ROOM_WARM"])
    (x0, f0, w0, _), (x1, f1, _, _), (x2, f2, _, _) = rr
    s += [b]
    s += [bed(x2 + 30 + i * 120, f2, 84) for i in range(4)] + [standing(x2 + 520, f2, -1, reach=(x2 + 496, f2 - 34))]
    s += [
        pendant_lamp(x2 + 140, f2 - 130, 26),
        pendant_lamp(x2 + 380, f2 - 130, 26),
        screen(x2 + 600, f2 - 100, 56, 38, "line", p),
    ]
    s += [
        machine(x1 + 30, f1, 60, 70),
        desk(x1 + 130, f1, 80),
        seated(x1 + 160, f1 - 14),
        screen(x1 + 210, f1 - 100, 56, 38, "bars", p),
    ]
    s += [
        machine(x1 + 320, f1, 56, 64),
        standing(x1 + 400, f1, -1, reach=(x1 + 376, f1 - 40)),
        cabinet(x1 + 460, f1),
        cabinet(x1 + 494, f1),
    ]
    s += [pendant_lamp(x1 + 200, f1 - 120, 28), clock(x1 + 600, f1 - 80, 13, p)]
    s += [wall(x0 + 360, f0 - 130, 130), desk(x0 + 40, f0, 120), seated(x0 + 80, f0 - 14), standing(x0 + 190, f0, -1)]
    s += [
        truck(x0 + 520, f0, 1.0, -1),
        standing(x0 + 420, f0, 1, reach=(x0 + 446, f0 - 30)),
        standing(x0 + 640, f0, -1, carry=True),
    ]
    s += [pendant_lamp(x0 + 520, f0 - 130, 30, 70)]
    s += [lightmask(inner, 0.7)]
    return "".join(s), dict(ward=(x2 + 72, f2 - 30), lab=(x1 + 60, f1 - 50), bay=(x0 + 520, f0 - 60))


@scene(
    ["What makes a school", "work?"],
    "Teachers, books and time together, every single day.",
    [
        (L1, "class", "The classroom", "One teacher, thirty questions, and a board that keeps up."),
        (R1, "lib", "The library", "A quiet room where the reading happens."),
        (R2, "yard", "The yard", "Where half the learning happens, at break."),
    ],
    "A school in cut-away: a classroom of pupils facing a teacher, a library upstairs, and a yard with trees outside.",
    lit=(860, 840, 360),
)
def school(p):
    s = [ground(440, 1500)]
    b, rr, inner = building(500, 700, [150, 130], "saw", 7, ["ROOM_WARM", "ROOM_DEEP"])
    (x0, f0, w0, _), (x1, f1, _, _) = rr
    s += [b, stand(x0 + 20, f0, 120, 70, "bars", p), standing(x0 + 170, f0, -1, reach=(x0 + 140, f0 - 90))]
    for row in range(2):
        for k in range(4):
            dx = x0 + 230 + k * 100 + row * 40
            s += [desk(dx, f0, 56), seated(dx + 18, f0 - 14, -1)]
    s += [pendant_lamp(x0 + 300, f0 - 150, 30), pendant_lamp(x0 + 520, f0 - 150, 30), clock(x0 + 640, f0 - 110, 13, p)]
    s += [shelf(x1 + 14 + i * 90, f1, 82, 110, 4, "books", seed=20 + i, lit=0.08) for i in range(4)]
    s += [
        desk(x1 + 400, f1, 90),
        seated(x1 + 430, f1 - 14),
        seated(x1 + 470, f1 - 14, -1),
        ladder(x1 + 520, f1 - 110, f1),
    ]
    s += [standing(x1 + 600, f1, -1, reach=(x1 + 570, f1 - 70)), pendant_lamp(x1 + 440, f1 - 130, 28)]
    s += [lightmask(inner, 0.7)]
    s += [
        tree(1260, BASE, 1.2, 3),
        tree(1430, BASE, 1.0, 4),
        standing(1320, BASE, 1),
        standing(1356, BASE, -1, reach=(1340, BASE - 30)),
    ]
    s += [standing(1480, BASE, -1), string_lights((1220, BASE - 150), (1440, BASE - 150), 30, 6, p)]
    return "".join(s), {"class": (x0 + 90, f0 - 90), "lib": (x1 + 180, f1 - 70), "yard": (1340, BASE - 60)}


@scene(
    ["Where does your", "deposit go?"],
    "Most is lent to homes and firms; a little stays in the vault.",
    [
        (L1, "dep", "The saver", "Pays in, and can take it out again tomorrow."),
        (R2, "loan", "The borrowers", "A home and a workshop, paying it back over years."),
        (R1, "vault", "The vault", "Only a slice is kept here, enough for a normal week."),
    ],
    "A cut-away bank: money flows in from a saver's house, out to a home and a workshop, and a small reserve in the vault.",
    lit=(960, 780, 360),
)
def bank(p):
    s = [ground(440, 1500)]
    s += [house(470, BASE, 90, 60), standing(600, BASE, 1, carry=True)]
    b, rr, inner = building(720, 480, [140, 150], "gable", tints=["ROOM_DEEP", "ROOM_WARM"])
    (x0, f0, w0, _), (x1, f1, _, _) = rr
    s += [b, arcade(x1 + 10, f1, w0 - 20, 8, 100, lit=False)]
    s += [desk(x1 + 60, f1, 90), seated(x1 + 90, f1 - 14, -1), desk(x1 + 260, f1, 90), seated(x1 + 290, f1 - 14, -1)]
    s += [standing(x1 + 30, f1, 1, reach=(x1 + 56, f1 - 30)), standing(x1 + 230, f1, 1, reach=(x1 + 256, f1 - 30))]
    s += [pendant_lamp(x1 + 110, f1 - 150, 30), pendant_lamp(x1 + 310, f1 - 150, 30)]
    s += [battery(x0 + 40, f0 - 120, 50, 116, 0.25, 6), cabinet(x0 + 120, f0), cabinet(x0 + 154, f0)]
    s += [crate(x0 + 200, f0, 18), crate(x0 + 222, f0, 18), standing(x0 + 300, f0, -1, reach=(x0 + 270, f0 - 30))]
    s += [lightmask(inner, 0.7)]
    s += [house(1290, BASE, 80, 56)]
    wk, wkr, _ = building(1380, 120, [90], "saw", 2, tints=["ROOM_WARM"])
    X, F0, _, _ = wkr[0]
    s += [wk, machine(X + 10, F0, 40, 50), standing(X + 70, F0, -1, reach=(X + 50, F0 - 30))]
    s += [flow([(560, BASE - 20), (734, BASE - 20)], "energy", p, 12, gap=12)]
    s += [flow([(1186, f1 - 40), (1250, f1 - 40), (1250, BASE - 30), (1290, BASE - 30)], "energy", p, 16, gap=12)]
    s += [flow([(1186, f1 - 70), (1440, f1 - 70), (1440, F0 - 130)], "energy", p, 18, gap=12)]
    return "".join(s), dict(dep=(520, BASE - 50), loan=(1330, BASE - 70), vault=(x0 + 64, f0 - 60))


@scene(
    ["How does a support", "ticket get solved?"],
    "Logged at the front, answered by an agent, escalated only when needed.",
    [
        (L1, "in", "The customers", "Write in when something breaks, mostly at nine and at two."),
        (R2, "desk", "The front line", "Answers most tickets on the first reply."),
        (R1, "eng", "The engineers", "Take the few hard ones, and fix the cause, not the case."),
    ],
    "An office in cut-away: tickets ride a conveyor to agents at desks, and a few climb to engineers at server racks upstairs.",
    lit=(1000, 860, 380),
)
def support_desk(p):
    s = [ground(440, 1500)]
    s += [house(470, BASE, 80, 56), house(470, BASE - 150, 80, 56, lit=False), plinth(460, BASE - 150, 100, 10)]
    b, rr, inner = building(660, 760, [150, 150], "flat", tints=["ROOM_WARM", "ROOM_COOL"])
    (x0, f0, w0, _), (x1, f1, _, _) = rr
    s += [b, conveyor(x0 + 10, f0 - 30, 160)] + [
        crate(x0 + 20 + i * 40 + 40 * (p * 6 % 1), f0 - 30, 14) for i in range(3)
    ]
    for k in range(4):
        dx = x0 + 220 + k * 110
        s += [
            desk(dx, f0, 70),
            seated(dx + 24, f0 - 14),
            screen(dx + 10, f0 - 96, 46, 30, "bars" if k % 2 else "line", p),
        ]
    s += [pendant_lamp(x0 + 300, f0 - 150, 28), pendant_lamp(x0 + 520, f0 - 150, 28), clock(x0 + 680, f0 - 110, 13, p)]
    s += [ladder(x0 + 690, f0 - 150, f0)]
    s += [server_rack(x1 + 20 + i * 62, f1, 50, 116, 7, p, i) for i in range(3)]
    s += [standing(x1 + 220, f1, -1, reach=(x1 + 190, f1 - 60)), desk(x1 + 300, f1, 80), seated(x1 + 330, f1 - 14)]
    s += [desk(x1 + 440, f1, 80), seated(x1 + 470, f1 - 14, -1), pendant_lamp(x1 + 400, f1 - 140, 28)]
    s += [lightmask(inner, 0.7)]
    s += [
        flow([(560, BASE - 30), (674, BASE - 30)], "info", p, 10, gap=14),
        flow([(560, BASE - 180), (620, BASE - 180), (620, BASE - 40)], "info", p, 12, gap=14),
    ]
    s += [flow([(x0 + 676, f0 - 20), (x0 + 676, f1 - 60)], "info", p, 10, gap=14)]
    return "".join(s), {"in": (510, BASE - 50), "desk": (x0 + 250, f0 - 60), "eng": (x1 + 110, f1 - 80)}


@scene(
    ["How does a story", "reach print?"],
    "Reported, edited, printed and delivered before breakfast.",
    [
        (L1, "wire", "The reporters", "Bring the facts in by phone, wire and notebook."),
        (R1, "ed", "The newsroom", "Editors check every name and number twice."),
        (R2, "press", "The press hall", "Thousands of copies an hour, bundled for the vans."),
    ],
    "A newspaper building in cut-away: a dish brings stories to editors upstairs, a press prints below, and a van drives off.",
    lit=(940, 700, 380),
)
def newsroom(p):
    s = [ground(440, 1500)]
    s += [dish(520, BASE, 1.1, 1), standing(600, BASE, 1, reach=(620, BASE - 30))]
    b, rr, inner = building(680, 560, [150, 140], "saw", 5, ["ROOM", "ROOM_WARM"])
    (x0, f0, w0, _), (x1, f1, _, _) = rr
    s += [b]
    for k in range(4):
        dx = x1 + 20 + k * 126
        s += [
            desk(dx, f1, 74),
            seated(dx + 26, f1 - 14, 1 if k % 2 else -1),
            screen(dx + 14, f1 - 100, 46, 30, "line" if k % 2 else "bars", p),
        ]
    s += [pendant_lamp(x1 + 130, f1 - 140, 28), pendant_lamp(x1 + 380, f1 - 140, 28), clock(x1 + 500, f1 - 110, 13, p)]
    s += [machine(x0 + 20, f0, 80, 100), machine(x0 + 110, f0, 80, 100), conveyor(x0 + 200, f0 - 30, 200)]
    s += [crate(x0 + 220 + i * 50 + 50 * (p * 4 % 1), f0 - 30, 16) for i in range(3)]
    s += [standing(x0 + 440, f0, -1, carry=True), standing(x0 + 490, f0, -1, reach=(x0 + 470, f0 - 40))]
    s += [lightmask(inner, 0.7)]
    s += [road(1260, BASE - 14, 240), truck(1380, BASE - 14, 0.9)]
    s += [sight((560, BASE - 140), (x1 + 40, f1 - 80), 0.25)]
    s += [
        flow([(x1 + 520, f1 - 20), (x1 + 520, f0 - 60)], "info", p, 10, gap=14),
        flow([(1226, BASE - 30), (1320, BASE - 30)], "energy", p, 8, gap=12),
    ]
    return "".join(s), dict(wire=(560, BASE - 100), ed=(x1 + 300, f1 - 70), press=(x0 + 150, f0 - 70))


@scene(
    ["What sits behind a", "shop shelf?"],
    "A stock room, a loading dock and a count at closing time.",
    [
        (L1, "shop", "The shop floor", "Full shelves, short queues, and the bestsellers at eye level."),
        (R1, "office", "The office", "Counts what sold today and orders tomorrow's stock."),
        (R2, "dock", "The loading dock", "Deliveries arrive before opening, while the aisles are empty."),
    ],
    "A shop in cut-away: customers at shelves in front, a stock room behind, an office upstairs and a van at the loading dock.",
    lit=(800, 860, 360),
)
def retail_store(p):
    s = [ground(440, 1500)]
    b, rr, inner = building(500, 760, [160, 120], "flat", tints=["ROOM_WARM", "ROOM"])
    (x0, f0, w0, _), (x1, f1, _, _) = rr
    s += [b, wall(x0 + 440, f0 - 160, 160)]
    s += [shelf(x0 + 20 + i * 100, f0, 80, 110, 4, seed=30 + i, lit=0.2) for i in range(3)]
    s += [
        standing(x0 + 330, f0, -1, reach=(x0 + 290, f0 - 60)),
        standing(x0 + 360, f0, 1, carry=True),
        desk(x0 + 380, f0, 50),
    ]
    s += [pendant_lamp(x0 + 140, f0 - 160, 30), pendant_lamp(x0 + 340, f0 - 160, 30)]
    s += [shelf(x0 + 460 + i * 84, f0, 76, 130, 5, seed=40 + i, lit=0.1) for i in range(2)]
    s += [standing(x0 + 650, f0, -1, carry=True), crate(x0 + 680, f0, 18), crate(x0 + 700, f0, 18)]
    s += [
        desk(x1 + 160, f1, 90),
        seated(x1 + 190, f1 - 14),
        screen(x1 + 260, f1 - 96, 70, 44, "bars", p),
        cabinet(x1 + 30, f1),
        cabinet(x1 + 64, f1),
    ]
    s += [clock(x1 + 400, f1 - 70, 13, p), pendant_lamp(x1 + 230, f1 - 120, 26)]
    s += [lightmask(inner, 0.7)]
    s += [road(1280, BASE - 14, 220), truck(1350, BASE - 14, 0.9, -1), standing(1450, BASE - 14, -1, carry=True)]
    s += [flow([(1290, BASE - 30), (1250, BASE - 30)], "energy", p, 4, gap=12)]
    return "".join(s), dict(shop=(x0 + 120, f0 - 70), office=(x1 + 300, f1 - 70), dock=(1350, BASE - 70))


@scene(
    ["How does food get from", "field to plate?"],
    "Grown, packed, driven and cooked, often within a week.",
    [
        (L1, "farm", "The orchard", "Picked by hand when ripe, a few rows each day."),
        (R1, "pack", "The packing barn", "Sorted by size, boxed and chilled before noon."),
        (R2, "kitchen", "The kitchen", "Cooked tonight for people who will never see the field."),
    ],
    "An orchard, a packing barn, a van on the road and a lit restaurant kitchen with diners at a table.",
    lit=(1330, 860, 300),
)
def farm_to_table(p):
    s = [ground(440, 1500)]
    s += [tree(490 + i * 70, BASE, 1.15, i + 5) for i in range(3)] + [standing(680, BASE, -1, carry=True)]
    bn, br, _ = building(720, 260, [170], "gable", tints=["ROOM_COOL"])
    X, F0, _, _ = br[0]
    s += [bn, conveyor(X + 10, F0 - 30, 140)] + [crate(X + 20 + i * 36, F0 - 30, 16) for i in range(4)]
    s += [standing(X + 170, F0, -1, reach=(X + 150, F0 - 40)), crate(X + 190, F0, 18), crate(X + 190, F0 - 18, 18)]
    s += [pendant_lamp(X + 110, F0 - 170, 34)]
    s += [road(1000, BASE - 14, 240), truck(1110, BASE - 14, 0.9)]
    rs, rr, ri = building(1250, 240, [150], "gable", tints=["ROOM_WARM"])
    X2, F2, _, _ = rr[0]
    s += [rs, machine(X2 + 10, F2, 56, 60), standing(X2 + 80, F2, -1, reach=(X2 + 60, F2 - 40))]
    s += [
        desk(X2 + 110, F2, 80),
        seated(X2 + 104, F2 - 14, 1),
        seated(X2 + 196, F2 - 14, -1),
        pendant_lamp(X2 + 150, F2 - 150, 30, 60),
    ]
    s += [lightmask(ri, 0.7)]
    s += [
        flow([(680, BASE - 30), (734, BASE - 30)], "energy", p, 6, gap=12),
        flow([(966, BASE - 30), (1040, BASE - 30)], "energy", p, 6, gap=12),
    ]
    s += [flow([(1180, BASE - 30), (1264, BASE - 30)], "energy", p, 6, gap=12)]
    return "".join(s), dict(farm=(540, BASE - 110), pack=(X + 80, F0 - 80), kitchen=(X2 + 150, F2 - 50))


@scene(
    ["How does a knowledge base", "answer a question?"],
    "Everything is filed once, so anyone can find it fast.",
    [
        (L1, "shelves", "The stacks", "Each answer lives in one place, with a clear name."),
        (R1, "light", "The index", "A single light over the catalogue: where everything is."),
        (R2, "reader", "The reader", "Asks once, and is pointed straight to the right shelf."),
    ],
    "A domed reading room in cut-away: shelves on curved galleries, a shaft of light from the oculus onto a reader's desk.",
    centre=(960, 560),
    lit=(960, 600, 460),
    focus=(420, 190, 1500, 990),
)
def knowledge_base(p):
    s = [ground(540, 1380)]
    s += [dome(960, 520, 420, 300, 6, 18, True, 420)]
    s += [rrect(560, 520, 800, BASE - 520, 0, T.ROOM_DEEP, f'stroke="{T.IN900}" stroke-width="2.5"')]
    for k, yy in enumerate((680, 830)):
        s += [shelf(580 + i * 98, yy - 10, 88, 130, 4, "books", seed=k * 9 + i, lit=0.06) for i in range(8)]
        s += [gallery_ring(960, yy - 10, 400, 22, 10, 30)]
    s += [shelf(580 + i * 98, BASE, 88, 110, 3, "books", seed=50 + i, lit=0.06) for i in (0, 1, 6, 7)]
    s += [
        ladder(770, 680 - 10, 830 - 10),
        standing(800, 820, 1, reach=(820, 760)),
        standing(1150, 670, -1, reach=(1130, 600)),
    ]
    s += [
        desk(910, BASE, 100),
        seated(940, BASE - 14),
        seated(990, BASE - 14, -1),
        lantern(960, 600, 0.5, p, glow_r=2.4),
    ]
    s += [line((960, 520 - 290), (960, 600), T.IN900, 1.6)]
    s += [flow([(1200, 820), (1060, 870), (1000, BASE - 40)], "info", p, 12, gap=14)]
    s += [lightmask((560, 520, 800, BASE - 520), 0.7)]
    return "".join(s), dict(shelves=(640, 760), light=(960, 640), reader=(970, BASE - 40))


@scene(
    ["How is a network", "defended?"],
    "Watch every gate, check every visitor, and keep the vault apart.",
    [
        (L1, "tower", "The watchtower", "Sees every door at once and logs who comes and goes."),
        (R1, "storm", "The attack", "Most never reach the wall; the gate stops the rest."),
        (R2, "gate", "The gate", "Every visitor shows a pass, every time, even the familiar ones."),
    ],
    "A walled compound at night: a lit watchtower with sight lines over a server building, a guarded gate and a storm outside.",
    lit=(700, 640, 380),
)
def network_defence(p):
    s = [ground(440, 1500)]
    s += [rrect(500, BASE - 44, 716, 44, 2, T.IN700, f'stroke="{T.IN900}" stroke-width="1.6"')]
    s += [lantern_tower(640, BASE, 90, 3, 110)]
    b, rr, inner = building(800, 360, [130, 120], "flat", tints=["ROOM_COOL", "ROOM_DEEP"])
    (x0, f0, _, _), (x1, f1, _, _) = rr
    s += [b] + [server_rack(x1 + 14 + i * 60, f1, 48, 100, 6, p, i) for i in range(5)]
    s += [
        battery(x0 + 20, f0 - 110, 44, 104, 0.8, 5),
        cabinet(x0 + 90, f0),
        desk(x0 + 150, f0, 80),
        seated(x0 + 180, f0 - 14),
        screen(x0 + 220, f0 - 96, 54, 36, "line", p),
    ]
    s += [lightmask(inner, 0.6)]
    for x in (500, 1200):
        s += [rrect(x, BASE - 90, 16, 90, 2, T.IN700, f'stroke="{T.IN900}" stroke-width="1.6"')]
    s += [rrect(1216, BASE - 70, 60, 8, 2, T.L200), standing(1240, BASE, 1, reach=(1262, BASE - 30))]
    s += [standing(1330, BASE, -1), standing(1380, BASE, -1), standing(1430, BASE, -1, carry=True)]
    s += [cloud(1380, 470, 0.9, p, rain=True, bolt=True, seed=3)]
    s += [sight((660, BASE - 300), (1250, BASE - 60), 0.22), sight((620, BASE - 300), (1330, 560), 0.18)]
    return "".join(s), dict(tower=(640, BASE - 200), storm=(1380, 470), gate=(1240, BASE - 50))


@scene(
    ["What is the cloud,", "really?"],
    "Someone else's computers, rented by the minute.",
    [
        (L1, "users", "You and your apps", "Save a photo or run a report, and it travels up."),
        (R1, "cloud", "The cloud", "A friendly name for a long, plain building far away."),
        (R2, "dc", "The data centre", "Racks of shared machines, cooled, powered and guarded."),
    ],
    "A big soft cloud with a beam of light dropping from it into a cut-away building full of server racks, linked to homes and offices.",
    centre=(960, 560),
    lit=(1000, 800, 380),
    focus=(420, 190, 1500, 990),
)
def cloud_computing(p):
    s = [ground(440, 1500)]
    s += [cloud(1000, 400, 2.2, p, rain=False, bolt=False, seed=6)]
    s += [tractor_beam(1000, 470, 300, 160, 420, p)]
    b, rr, inner = building(780, 440, [110, 110], "flat", tints=["ROOM_COOL", "ROOM_COOL"])
    (x0, f0, _, _), (x1, f1, _, _) = rr
    s += [b] + [server_rack(x0 + 12 + i * 58, f0, 46, 96, 6, p, i) for i in range(7)]
    s += [server_rack(x1 + 12 + i * 58, f1, 46, 96, 6, p, i + 7) for i in range(7)]
    s += [standing(x1 + 200, f1, 1, reach=(x1 + 226, f1 - 50))]
    s += [lightmask(inner, 0.6)]
    s += [
        house(470, BASE, 80, 56),
        house(580, BASE, 80, 56, lit=False),
        house(1300, BASE, 80, 56),
        house(1410, BASE, 80, 56),
    ]
    s += [flow(curve((520, BASE - 90), (880, 430), -120), "info", p, 20, gap=16)]
    s += [flow(curve((1120, 430), (1450, BASE - 90), -120), "info", p, 20, gap=16)]
    return "".join(s), dict(users=(520, BASE - 50), cloud=(1100, 360), dc=(x0 + 300, f0 - 60))


@scene(
    ["How does a team stay", "in step from home?"],
    "Shared tools carry the work, and a short daily call carries the rest.",
    [
        (L1, "home", "The home desks", "Four rooms, four time zones, one shared plan."),
        (R1, "hub", "The shared hub", "Files, chat and the plan live here, not in anyone's inbox."),
        (R2, "call", "The daily call", "Fifteen minutes: done, next, and anything in the way."),
    ],
    "Four small lit homes, each with a person at a desk, linked by flowing lines to a central hub on a hill.",
    lit=(960, 680, 300),
)
def remote_team(p):
    s = [ground(440, 1500)]
    spots = [(470, BASE), (660, BASE - 200), (1140, BASE - 200), (1330, BASE)]
    for i, (hx, hy) in enumerate(spots):
        if hy != BASE:
            s.append(plinth(hx - 20, hy, 220, 10))
        hb, hr, hi = building(hx, 180, [100], "gable", tints=["ROOM_WARM"], base=hy)
        X, F0, _, _ = hr[0]
        s += [
            hb,
            desk(X + 30, F0, 60),
            seated(X + 54, F0 - 14, 1 if i < 2 else -1),
            screen(X + 92, F0 - 80, 46, 30, "line", p),
        ]
        s += [pendant_lamp(X + 60, F0 - 100, 20), clock(X + 20, F0 - 70, 9, p)]
    hub, hr, hi = building(880, 160, [120], "flat", tints=["ROOM_COOL"])
    X, F0, _, _ = hr[0]
    s += [
        hub,
        server_rack(X + 10, F0, 46, 96, 6, p, 2),
        server_rack(X + 66, F0, 46, 96, 6, p, 3),
        lantern(960, 640, 0.5, p, glow_r=3.0),
    ]
    s += [line((960, 560), (960, 640), T.IN900, 1.6)]
    for hx, hy in spots:
        a = (hx + 90, hy - 80)
        pts = curve(a, (960, F0 - 60), -40)
        s += [flow(pts, "info", p, 14, gap=16)]
    return "".join(s), dict(home=(560, BASE - 60), hub=(960, F0 - 60), call=(960, 700))


@scene(
    ["Where does a bottle go", "after the bin?"],
    "Collected, sorted, melted and made again: a loop, not a line.",
    [
        (L1, "home", "The kitchen bin", "The loop starts with one rinse and the right lid."),
        (R1, "sort", "The sorting plant", "Belts, magnets and sharp eyes split glass, metal and plastic."),
        (R2, "make", "The factory", "Melts the sorted stuff and makes the next bottle."),
    ],
    "A loop of glowing dots: a house, a van, a sorting plant, a factory and a shop, then back to the house.",
    lit=(900, 860, 340),
)
def recycling(p):
    s = [ground(440, 1500)]
    s += [house(470, BASE, 90, 60), truck(640, BASE, 0.85, 1)]
    pl, pr, pi = building(740, 320, [160], "flat", tints=["ROOM_COOL"])
    X, F0, _, _ = pr[0]
    s += [pl, conveyor(X + 10, F0 - 40, 260)] + [
        crate(X + 20 + i * 44 + 44 * (p * 6 % 1), F0 - 40, 14) for i in range(5)
    ]
    s += [
        standing(X + 60, F0 - 54, 1, reach=(X + 80, F0 - 70)),
        standing(X + 180, F0 - 54, -1, reach=(X + 160, F0 - 70)),
        machine(X + 220, F0 - 54, 50, 60),
    ]
    s += [pendant_lamp(X + 140, F0 - 160, 30)]
    s += [lightmask(pi, 0.7)]
    fc, fr, _ = building(1100, 200, [130], "saw", 3, ["ROOM_WARM"])
    X2, F2, _, _ = fr[0]
    s += [
        fc,
        machine(X2 + 20, F2, 60, 70),
        standing(X2 + 100, F2, -1, reach=(X2 + 80, F2 - 40)),
        crate(X2 + 130, F2, 18),
    ]
    s += [house(1340, BASE, 80, 60), shelf(1440, BASE, 50, 70, 3, seed=9, lit=0.4)]
    loop = (
        [(520, BASE - 30), (1460, BASE - 30), (1490, BASE - 120)]
        + curve((1490, BASE - 120), (470, BASE - 120), -260)[1:]
        + [(520, BASE - 30)]
    )
    s += [flow(loop, "energy", p, 60, gap=16)]
    return "".join(s), dict(home=(510, BASE - 50), sort=(X + 140, F0 - 80), make=(X2 + 60, F2 - 60))


@scene(
    ["How does a small team", "become a company?"],
    "One room, then one floor, then a building, each lit by the last.",
    [
        (L1, "garage", "The garage", "Two people, one idea and a borrowed lamp."),
        (R1, "chart", "The team", "Headcount by year: slow, slow, then all at once."),
        (R2, "tower", "The company", "Four floors, and the same lamp hanging in the lobby."),
    ],
    "A garage with two people, a small office and a four-storey building in a row, growing left to right under a bar chart.",
    lit=(560, 860, 320),
)
def startup_growth(p):
    s = [ground(440, 1500)]
    g, gr, gi = building(470, 180, [110], "gable", tints=["ROOM_WARM"])
    X, F0, _, _ = gr[0]
    s += [
        g,
        desk(X + 20, F0, 70),
        seated(X + 44, F0 - 14),
        standing(X + 120, F0, -1, reach=(X + 100, F0 - 30)),
        pendant_lamp(X + 76, F0 - 110, 24, 60),
    ]
    s += [lightmask(gi, 0.6)]
    o, orr, _ = building(780, 220, [110, 110], "flat")
    (X1, F1, _, _), (X2, F2, _, _) = orr
    s += [o] + [desk(X1 + 20 + i * 64, F1, 50) + seated(X1 + 40 + i * 64, F1 - 14) for i in range(3)]
    s += [desk(X2 + 20 + i * 64, F2, 50) + seated(X2 + 40 + i * 64, F2 - 14, -1) for i in range(3)]
    tw, tr, _ = building(1150, 300, [100, 100, 100, 100], "flat", tints=["ROOM_WARM", "ROOM", "ROOM", "ROOM"])
    s.append(tw)
    for k, (Xk, Fk, _, _) in enumerate(tr):
        s += [
            desk(Xk + 20 + i * 60, Fk, 46) + seated(Xk + 38 + i * 60, Fk - 14, 1 if i % 2 else -1)
            for i in range(4 if k else 2)
        ]
    s += [pendant_lamp(tr[0][0] + 200, tr[0][1] - 100, 20, 50), standing(tr[0][0] + 160, tr[0][1], 1)]
    s += [bars(820, 470, 300, 120, [2, 9, 60], say("years", ["Year 1", "Year 3", "Year 6"]), highlight=2)]
    s += [
        flow([(660, BASE - 30), (790, BASE - 30)], "energy", p, 10, gap=14),
        flow([(1010, BASE - 30), (1160, BASE - 30)], "energy", p, 10, gap=14),
    ]
    return "".join(s), dict(garage=(X + 60, F0 - 60), chart=(1010, 420), tower=(1300, tr[3][1] - 60))


@scene(
    ["How does mission control", "talk to a ship?"],
    "A dish sends the signal; the ship answers minutes later.",
    [
        (L1, "room", "The control room", "Rows of consoles, one big screen, nobody talking over anyone."),
        (R1, "ship", "The ship", "Hears the call late and answers later still: light takes time."),
        (R2, "dish", "The dish", "Aims at one point in the sky and listens for a whisper."),
    ],
    "A mission control room of consoles facing a big screen, a dish outside, and a dotted signal arcing up to a ship.",
    lit=(820, 820, 380),
    focus=(420, 190, 1500, 990),
)
def mission_control(p):
    s = [ground(440, 1500)]
    b, rr, inner = building(500, 600, [180], "flat", tints=["ROOM_DEEP"])
    X, F0, W, _ = rr[0]
    s += [b, rrect(X + 20, F0 - 170, 220, 110, 6, T.IN900, f'stroke="{T.L200}" stroke-width="1.4"')]
    s += [screen(X + 30, F0 - 160, 96, 90, "line", p), screen(X + 134, F0 - 160, 96, 90, "bars", p)]
    for k in range(4):
        s += [desk(X + 270 + k * 74, F0, 56), seated(X + 300 + k * 74, F0 - 14, -1)]
    s += [
        standing(X + 250, F0, -1, reach=(X + 226, F0 - 70)),
        pendant_lamp(X + 380, F0 - 180, 30),
        clock(X + 520, F0 - 140, 14, p),
    ]
    s += [lightmask(inner, 0.7)]
    s += [dish(1200, BASE, 1.6, 1), standing(1290, BASE, -1)]
    hull, cav = saucer(1380, 380, 120, 34)
    s += [hull, standing(1360, 380, 1, alien=True), standing(1400, 380, -1, alien=True)]
    s += [sight((1270, BASE - 172), (1360, 440), 0.25)]
    s += [
        cable([(1100, BASE - 30), (1176, BASE - 30)], 3),
        flow([(1100, BASE - 30), (1176, BASE - 30)], "info", p, 8, gap=14),
    ]
    return "".join(s), dict(room=(X + 130, F0 - 110), ship=(1380, 360), dish=(1250, BASE - 120))


def vial(x, y, h=16):
    """Small glass dose standing on y: a capped vial with a lit fill."""
    return (
        rrect(x, y - h, 7, h, 2, T.MIST, 'opacity="0.5"')
        + rrect(x + 1, y - h * 0.6, 5, h * 0.6 - 1, 1.5, T.W200)
        + (rrect(x - 0.5, y - h - 4, 8, 5, 1.5, T.IN700))
    )


@scene(
    ["How does an AI agent", "get a task done?"],
    "It plans the steps, sends helpers to its tools and gathers what comes back.",
    [
        (L1, "plan", "The planner", "Breaks the task into steps and decides which tool each one needs."),
        (R1, "tools", "The tool rooms", "Search, code and files: each does one job and reports what it found."),
        (R2, "board", "The board", "Results pile up here until the task is done, or the plan changes."),
    ],
    "A planner at a lit desk sends runners into a tower of tool rooms for search, code and files, and their results gather on a board.",
    lit=(600, 820, 320),
)
def ai_agent(p):
    s = [ground(440, 1500)]
    hm, hr, hi = building(460, 240, [150], "gable", tints=["ROOM_WARM"])
    X, F0, _, _ = hr[0]
    s += [hm, desk(X + 50, F0, 90), seated(X + 84, F0 - 14), thinking_core(X + 100, F0 - 90, 22, p)]
    s += [pendant_lamp(X + 40, F0 - 150, 30, 50), cabinet(X + 160, F0)]
    s += [lightmask(hi, 0.6)]
    tw, tr, ti = building(800, 360, [130, 130, 130], "flat", tints=["ROOM", "ROOM_COOL", "ROOM_DEEP"])
    (x0, f0, _, _), (x1, f1, _, _), (x2, f2, _, _) = tr
    s += [tw]
    s += [shelf(x2 + 20 + i * 80, f2, 70, 100, 4, "books", seed=60 + i, lit=0.1) for i in range(3)]
    s += [standing(x2 + 270, f2, -1, reach=(x2 + 240, f2 - 60)), pendant_lamp(x2 + 140, f2 - 130, 26)]
    s += [desk(x1 + 30 + k * 100, f1, 70) + seated(x1 + 56 + k * 100, f1 - 14) for k in range(3)]
    s += [screen(x1 + 40 + k * 100, f1 - 100, 46, 30, "line" if k % 2 else "bars", p) for k in range(3)]
    s += [cabinet(x0 + 20 + i * 34, f0) for i in range(4)] + [standing(x0 + 180, f0, -1, reach=(x0 + 150, f0 - 40))]
    s += [standing(x0 + 250, f0, 1, carry=True), crate(x0 + 290, f0, 16)]
    s += [ladder(x0 + 314, f2 - 120, f0)]
    s += [lightmask(ti, 0.65)]
    s += [stand(1240, BASE, 200, 150, "bars", p)]
    s += [board(1250, BASE - 182, 180, 130, 5, 3, 0.55, p)]
    s += [standing(1470, BASE, -1, reach=(1440, BASE - 110))]
    for k, fy in enumerate((f2, f1, f0)):
        s += [
            wire(
                [(X + 200, F0 - 120 + k * 40), (760, F0 - 120 + k * 40), (760, fy - 60), (814, fy - 60)], "info", p, 12
            )
        ]
    s += [cable([(1146, f1 - 60), (1200, f1 - 60), (1200, BASE - 120), (1250, BASE - 120)], 3)]
    s += [flow([(1146, f1 - 60), (1200, f1 - 60), (1200, BASE - 120), (1250, BASE - 120)], "energy", p, 12, gap=14)]
    return "".join(s), dict(plan=(X + 100, F0 - 90), tools=(x2 + 120, f2 - 70), board=(1340, BASE - 150))


@scene(
    ["What happens when you", "ask a chatbot a question?"],
    "Your question is read, looked up, drafted into an answer and checked.",
    [
        (L1, "ask", "Your question", "Typed at home, then cut into small pieces the model can read."),
        (R1, "check", "The checking desk", "A last look under the lamp: does the answer fit the question?"),
        (R2, "shelves", "The shelves", "Patterns learned from a great deal of text, searched in a moment."),
    ],
    "A cut-away tower: a question rides in at the bottom, climbs past shelves and drafting desks, and is checked at a lit desk on top.",
    centre=(960, 560),
    lit=(980, 470, 340),
)
def chatbot(p):
    s = [ground(440, 1500)]
    hm, hr, hi = building(470, 200, [120], "gable", tints=["ROOM_WARM"])
    X, F0, _, _ = hr[0]
    s += [hm, desk(X + 30, F0, 80), seated(X + 60, F0 - 14), screen(X + 90, F0 - 92, 50, 34, "line", p)]
    s += [pendant_lamp(X + 60, F0 - 120, 24), lightmask(hi, 0.6)]
    tw, tr, ti = building(780, 400, [120, 120, 120, 120], "flat", tints=["ROOM", "ROOM_DEEP", "ROOM", "ROOM_WARM"])
    (x0, f0, _, _), (x1, f1, _, _), (x2, f2, _, _), (x3, f3, _, _) = tr
    s += [tw, conveyor(x0 + 10, f0 - 26, 150)] + [
        crate(x0 + 20 + i * 36 + 36 * (p * 4 % 1), f0 - 26, 12) for i in range(3)
    ]
    s += [desk(x0 + 200, f0, 70), seated(x0 + 226, f0 - 14), standing(x0 + 320, f0, -1, reach=(x0 + 296, f0 - 40))]
    s += [shelf(x1 + 14 + i * 74, f1, 66, 104, 4, "books", seed=70 + i, lit=0.12) for i in range(4)]
    s += [ladder(x1 + 310, f1 - 104, f1), standing(x1 + 345, f1, -1, reach=(x1 + 330, f1 - 70))]
    s += [desk(x2 + 30 + k * 110, f2, 80) + seated(x2 + 60 + k * 110, f2 - 14, 1 if k % 2 else -1) for k in range(3)]
    s += [pendant_lamp(x2 + 180, f2 - 120, 24), clock(x2 + 340, f2 - 80, 12, p)]
    s += [desk(x3 + 130, f3, 110), seated(x3 + 170, f3 - 14), standing(x3 + 270, f3, -1, reach=(x3 + 236, f3 - 34))]
    s += [pendant_lamp(x3 + 190, f3 - 120, 30, 70), lightmask(ti, 0.65)]
    lift = x0 + 360
    s += [flow([(lift - 8, f0 - 20), (lift - 8, f3 - 40)], "info", p, 24, gap=16)]
    s += [wire([(X + 130, F0 - 30), (794, F0 - 30)], "info", p, 8)]
    back = [(794, f3 - 60), (720, f3 - 60), (720, F0 - 60), (X + 130, F0 - 60)]
    s += [cable(back, 3), flow(back, "energy", p, 24, gap=14)]
    s += [tree(1290, BASE, 1.1, 2), tree(1400, BASE, 0.9, 3)]
    return "".join(s), dict(ask=(X + 90, F0 - 70), check=(x3 + 190, f3 - 40), shelves=(x1 + 150, f1 - 70))


@scene(
    ["How does a payment", "cross the world?"],
    "The café asks your bank through a network, and the yes comes back in seconds.",
    [
        (L1, "cafe", "The café till", "Reads the card and sends a short question: can this person pay?"),
        (R1, "hub", "The card network", "Finds the bank behind the card, anywhere in the world."),
        (R2, "bank", "Your bank", "Checks the balance and the usual habits, then answers yes or no."),
    ],
    "A lit café, an acquirer's office, a network hub with a dish and a bank vault, linked by arcs of light with a yes travelling back.",
    lit=(560, 860, 300),
)
def card_payment(p):
    s = [ground(440, 1500)]
    cf, cr, ci = building(460, 190, [120], "gable", tints=["ROOM_WARM"])
    X, F0, _, _ = cr[0]
    s += [cf, desk(X + 20, F0, 70), seated(X + 30, F0 - 14), seated(X + 80, F0 - 14, -1)]
    s += [cabinet(X + 110, F0, 40, 40), screen(X + 116, F0 - 70, 28, 24, "bars", p)]
    s += [standing(X + 170, F0, -1, reach=(X + 146, F0 - 46)), pendant_lamp(X + 60, F0 - 120, 24, 60)]
    s += [lightmask(ci, 0.6)]
    ac, ar, _ = building(700, 170, [110], "flat", tints=["ROOM"])
    X2, F2, _, _ = ar[0]
    s += [ac, desk(X2 + 14, F2, 60), seated(X2 + 38, F2 - 14), screen(X2 + 80, F2 - 90, 50, 34, "line", p)]
    hb, hbr, _ = building(930, 200, [150], "flat", tints=["ROOM_COOL"])
    X3, F3, _, _ = hbr[0]
    s += [hb] + [server_rack(X3 + 10 + i * 56, F3, 46, 110, 6, p, 20 + i) for i in range(3)]
    s += [dish(1010, F3 - 164, 0.8, 1)]
    bk, br, _ = building(1200, 260, [150], "gable", tints=["ROOM_DEEP"])
    X4, F4, _, _ = br[0]
    s += [
        bk,
        vault_door(X4 + 70, F4 - 64, 54),
        cabinet(X4 + 150, F4),
        standing(X4 + 200, F4, -1, reach=(X4 + 180, F4 - 50)),
    ]
    out = [curve((610, F0 - 100), (760, F2 - 120), -50), curve((800, F2 - 120), (1040, F3 - 230), -80)]
    out += [curve((1060, F3 - 230), (1330, F4 - 190), -70)]
    for pts in out:
        s += [flow(pts, "info", p, 14, gap=14)]
    back = [(1214, BASE - 30), (674, BASE - 30)]
    s += [flow(back, "energy", p, 30, gap=14)]
    return "".join(s), dict(cafe=(X + 130, F0 - 60), hub=(1044, F3 - 220), bank=(X4 + 70, F4 - 64))


@scene(
    ["How does a vaccine", "get made?"],
    "Grown in steel tanks, filled into vials and kept cold all the way to your arm.",
    [
        (L1, "lab", "The lab bench", "A recipe for a harmless look-alike, tested for months before it grows."),
        (L2, "tanks", "The bioreactors", "Steel tanks keep cells warm and fed while they make the doses."),
        (R2, "cold", "The cold chain", "From the fill line to the clinic fridge, it never warms up."),
    ],
    "A lab bench above a hall of steel tanks, a fill line of glowing vials, a cold van on the road and a small clinic room.",
    lit=(700, 820, 380),
)
def vaccine(p):
    s = [ground(440, 1500)]
    b, rr, inner = building(460, 400, [160, 130], "flat", tints=["ROOM_WARM", "ROOM_COOL"])
    (x0, f0, _, _), (x1, f1, _, _) = rr
    s += [b, machine(x1 + 20, f1, 56, 64), desk(x1 + 100, f1, 90), seated(x1 + 130, f1 - 14)]
    s += [vial(x1 + 110 + i * 12, f1 - 26, 12) for i in range(4)]
    s += [screen(x1 + 210, f1 - 100, 56, 38, "line", p), standing(x1 + 320, f1, -1, reach=(x1 + 296, f1 - 36))]
    s += [pendant_lamp(x1 + 150, f1 - 130, 26)]
    s += [tank(x0 + 20 + i * 100, f0, 80, 130, 0.5 + 0.15 * i) for i in range(3)]
    s += [standing(x0 + 330, f0, -1, reach=(x0 + 310, f0 - 60)), pendant_lamp(x0 + 160, f0 - 160, 30, 70)]
    s += [lightmask(inner, 0.65)]
    fl, flr, _ = building(900, 230, [130], "saw", 3, ["ROOM_COOL"])
    X, F0, _, _ = flr[0]
    s += [fl, conveyor(X + 10, F0 - 30, 180)] + [vial(X + 20 + i * 22 + 22 * (p * 6 % 1), F0 - 30) for i in range(8)]
    s += [standing(X + 110, F0, 1, reach=(X + 120, F0 - 44))]
    s += [road(1140, BASE - 14, 150), truck(1210, BASE - 14, 0.8)]
    cl, clr, ci = building(1300, 190, [120], "gable", tints=["ROOM_WARM"])
    X2, F2, _, _ = clr[0]
    s += [
        cl,
        bed(X2 + 14, F2, 70, False),
        seated(X2 + 50, F2 - 22),
        standing(X2 + 110, F2, -1, reach=(X2 + 70, F2 - 40)),
    ]
    s += [cabinet(X2 + 128, F2, 26, 50), pendant_lamp(X2 + 80, F2 - 120, 24), lightmask(ci, 0.6)]
    s += [flow([(820, f1 - 40), (840, f1 - 40), (840, f0 - 40), (820, f0 - 40)], "water", p, 10, gap=14)]
    s += [flow([(846, BASE - 30), (914, BASE - 30)], "energy", p, 6, gap=12)]
    s += [flow([(1116, BASE - 30), (1316, BASE - 30)], "energy", p, 14, gap=14)]
    return "".join(s), dict(lab=(x1 + 140, f1 - 60), tanks=(x0 + 160, f0 - 80), cold=(1210, BASE - 60))


@scene(
    ["How does an election", "get counted?"],
    "Votes are sealed at the station, driven under watch and counted in the open.",
    [
        (L1, "booth", "The polling station", "One person, one booth, one folded paper into a sealed box."),
        (R1, "hall", "The counting hall", "Long tables, every pile counted twice, observers at each end."),
        (R2, "screen", "The result", "Each area's total goes up only when every box is in."),
    ],
    "A polling station with booths, a van carrying sealed boxes, a counting hall of long tables and a big results screen.",
    lit=(1000, 840, 400),
)
def election(p):
    s = [ground(440, 1500)]
    ps, pr, pi = building(460, 220, [130], "gable", tints=["ROOM_WARM"])
    X, F0, _, _ = pr[0]
    s += [ps] + [wall(X + 30 + i * 46, F0 - 70, 70) for i in range(3)]
    s += [standing(X + 52 + i * 46, F0, 1, reach=(X + 66 + i * 46, F0 - 30)) for i in range(2)]
    s += [
        crate(X + 150, F0, 22),
        standing(X + 186, F0, -1, reach=(X + 166, F0 - 26)),
        pendant_lamp(X + 96, F0 - 130, 24),
    ]
    s += [lightmask(pi, 0.6)]
    s += [road(700, BASE - 14, 170), truck(790, BASE - 14, 0.85)]
    hl, hr, hi = building(900, 380, [170], "saw", 5, ["ROOM_WARM"])
    X2, F2, _, _ = hr[0]
    s += [hl]
    for k in range(3):
        tx = X2 + 20 + k * 116
        s += [desk(tx, F2, 96), seated(tx + 20, F2 - 14), seated(tx + 76, F2 - 14, -1), crate(tx + 40, F2 - 26, 12)]
    s += [standing(X2 + 40, F2 - 80, 1), standing(X2 + 330, F2 - 80, -1)]
    s += [plinth(X2 + 6, F2 - 80, 80, 6), plinth(X2 + 266, F2 - 80, 80, 6)]
    s += [pendant_lamp(X2 + 100, F2 - 170, 30), pendant_lamp(X2 + 250, F2 - 170, 30), clock(X2 + 176, F2 - 130, 13, p)]
    s += [lightmask(hi, 0.65)]
    s += [stand(1310, BASE, 170, 110, "bars", p), standing(1490, BASE, -1, reach=(1470, BASE - 110))]
    s += [flow([(X + 190, BASE - 30), (714, BASE - 30)], "energy", p, 6, gap=12)]
    s += [flow([(866, BASE - 30), (914, BASE - 30)], "energy", p, 4, gap=12)]
    s += [wire([(1266, BASE - 100), (1310, BASE - 100)], "info", p, 4)]
    return "".join(s), dict(booth=(X + 80, F0 - 50), hall=(X2 + 190, F2 - 60), screen=(1395, BASE - 100))


@scene(
    ["How does a city", "run its trains?"],
    "A control room watches the whole line, and signals keep every train apart.",
    [
        (L1, "ctl", "The control room", "The whole line on one wall, every train a moving light."),
        (R1, "plat", "The platform", "Doors open for 30 seconds, then the signal turns and it goes."),
        (R2, "depot", "The depot", "Trains sleep, get washed and get mended here between rushes."),
    ],
    "A control room with a glowing line map above a signal box, a depot with a train inside and a lit platform with a waiting train.",
    lit=(640, 760, 340),
)
def trains(p):
    s = [ground(440, 1500)]
    b, rr, inner = building(460, 300, [120, 140], "flat", tints=["ROOM", "ROOM_DEEP"])
    (x0, f0, _, _), (x1, f1, _, _) = rr
    s += [b, rrect(x1 + 20, f1 - 126, 230, 76, 4, T.IN900, f'stroke="{T.L200}" stroke-width="1.2"')]
    stops = [(x1 + 36, f1 - 70), (x1 + 80, f1 - 70), (x1 + 120, f1 - 104), (x1 + 180, f1 - 104), (x1 + 234, f1 - 80)]
    s += [path(P(stops, False), "none", f'stroke="{T.L200}" stroke-width="2.4" stroke-linejoin="round"')]
    s += [circ(x, y, 3.6, T.IN900, f'stroke="{T.L200}" stroke-width="1.6"') for x, y in stops]
    s += [flow(stops, "energy", p, 3, gap=70, r=3.4)]
    s += [desk(x1 + 40 + k * 90, f1, 66) + seated(x1 + 66 + k * 90, f1 - 14, -1) for k in range(3)]
    s += [rrect(x0 + 20, f0 - 40, 150, 10, 2, T.IN700)]
    s += [line((x0 + 30 + i * 14, f0 - 40), (x0 + 36 + i * 14, f0 - 64), T.L200, 2.2) for i in range(10)]
    s += [standing(x0 + 200, f0, -1, reach=(x0 + 160, f0 - 56)), cabinet(x0 + 230, f0)]
    s += [lightmask(inner, 0.65)]
    dp, dr, di = building(800, 340, [130], "saw", 4, ["ROOM"])
    X, F0, _, _ = dr[0]
    s += [
        dp,
        rails(X, X + 312, F0 - 4),
        train(X + 8, F0 - 4, 2, 120),
        standing(X + 290, F0, -1, reach=(X + 270, F0 - 40)),
    ]
    s += [pendant_lamp(X + 160, F0 - 130, 26), lightmask(di, 0.6)]
    s += [plinth(1150, BASE - 34, 340, 10)] + [
        line((1170 + i * 100, BASE - 34), (1170 + i * 100, BASE - 160), T.L200, 2.2) for i in range(4)
    ]
    s += [rrect(1150, BASE - 168, 340, 10, 3, T.V500, f'stroke="{T.IN900}" stroke-width="1.6"')]
    s += [standing(1200 + i * 70, BASE - 34, -1 if i % 2 else 1, carry=i == 2) for i in range(4)]
    s += [pendant_lamp(1260, BASE - 158, 16, 40), pendant_lamp(1400, BASE - 158, 16, 40)]
    s += [rails(1140, 1500, BASE - 6), train(1160, BASE - 6, 3, 100), signal(1150, BASE - 6, 90, p)]
    s += [wire([(766, f1 - 60), (1150, f1 - 60), (1150, BASE - 128)], "info", p, 16)]
    return "".join(s), dict(ctl=(x1 + 120, f1 - 90), plat=(1320, BASE - 64), depot=(X + 140, F0 - 60))


@scene(
    ["How does an airport", "move a bag?"],
    "Tagged at the desk, scanned below and sorted to the right plane.",
    [
        (L1, "desk", "The check-in desk", "A tag with a code is the only thing that says where the bag goes."),
        (L2, "belts", "The belt maze", "Kilometres of belts under the floor, reading every tag as it passes."),
        (R2, "tug", "The tug", "Pulls the carts out to the plane, a few minutes before the doors close."),
    ],
    "A terminal with passengers at check-in above a maze of belts, a scanner and a carousel, and a tug pulling bags to a plane.",
    lit=(700, 840, 380),
)
def airport(p):
    s = [ground(440, 1500)]
    b, rr, inner = building(460, 640, [150, 140], "flat", tints=["ROOM_DEEP", "ROOM_WARM"])
    (x0, f0, w0, _), (x1, f1, _, _) = rr
    s += [b, desk(x1 + 40, f1, 110), desk(x1 + 190, f1, 110)]
    s += [standing(x1 + 70 + k * 150, f1, -1, reach=(x1 + 60 + k * 150, f1 - 30)) for k in range(2)]
    s += [standing(x1 + 120 + k * 150, f1, -1, carry=True) for k in range(2)] + [
        crate(x1 + 90 + k * 150, f1 - 26, 14) for k in range(2)
    ]
    s += [standing(x1 + 380 + k * 40, f1, -1, carry=k == 1) for k in range(3)] + [clock(x1 + 560, f1 - 90, 14, p)]
    s += [pendant_lamp(x1 + 100, f1 - 140, 26), pendant_lamp(x1 + 380, f1 - 140, 26)]
    belts = [
        (x0 + 20, f0 - 120),
        (x0 + 220, f0 - 120),
        (x0 + 220, f0 - 80),
        (x0 + 40, f0 - 80),
        (x0 + 40, f0 - 40),
        (x0 + 300, f0 - 40),
    ]
    for a, c in zip(belts, belts[1:]):
        if a[1] == c[1]:
            s += [conveyor(min(a[0], c[0]) - 6, a[1], abs(c[0] - a[0]) + 12, 8)]
    s += [flow(belts, "energy", p, 30, gap=24, r=3)]
    s += [machine(x0 + 300, f0, 70, 80), glow(x0 + 335, f0 - 50, 40, op=0.6)]
    s += [ell(x0 + 470, f0 - 20, 90, 18, T.IN600, f'stroke="{T.IN900}" stroke-width="1.6"')]
    s += [crate(x0 + 400 + i * 30 + 30 * (p * 4 % 1), f0 - 24, 14) for i in range(4)]
    s += [standing(x0 + 580, f0, -1, reach=(x0 + 550, f0 - 30))]
    s += [lightmask(inner, 0.65)]
    s += [road(1110, BASE - 14, 390), truck(1160, BASE - 14, 0.6)]
    s += [crate(1210 + i * 26, BASE - 14, 18) for i in range(2)]
    s += [plane(1370, BASE - 14, 0.62, -1)]
    s += [flow([(1086, BASE - 30), (1130, BASE - 30)], "energy", p, 4, gap=12)]
    return "".join(s), dict(desk=(x1 + 95, f1 - 40), belts=(x0 + 130, f0 - 80), tug=(1170, BASE - 50))


@scene(
    ["How does software", "reach your phone?"],
    "Written, tested by machines, then released to a few phones before all of them.",
    [
        (L1, "dev", "The developer", "Changes a few lines and asks the machines to try them."),
        (R1, "tower", "The release tower", "Sends the update to a few phones first, then to the rest."),
        (R2, "homes", "Your phone", "Downloads overnight and asks you to restart in the morning."),
    ],
    "A developer at a lit desk, a hall of robot arms tapping phones, a release tower with a dish and homes where phones light up.",
    lit=(560, 860, 300),
)
def app_release(p):
    s = [ground(440, 1500)]
    hm, hr, hi = building(460, 200, [130], "gable", tints=["ROOM_WARM"])
    X, F0, _, _ = hr[0]
    s += [hm, desk(X + 30, F0, 90), seated(X + 60, F0 - 14), screen(X + 40, F0 - 100, 44, 30, "line", p)]
    s += [screen(X + 90, F0 - 100, 44, 30, "bars", p), pendant_lamp(X + 80, F0 - 130, 20, 60), lightmask(hi, 0.6)]
    th, tr, ti = building(700, 340, [150], "saw", 4, ["ROOM_COOL"])
    X2, F2, _, _ = tr[0]
    s += [th, rrect(X2 + 10, F2 - 40, 292, 8, 2, T.IN600)]
    for i in range(4):
        s += [
            phone(X2 + 30 + i * 72, F2 - 40, 22, 0.5 + 0.5 * (i % 2)),
            robot_arm(X2 + 58 + i * 72, F2 - 40, 1.1, p, i / 4, -1),
        ]
    s += [server_rack(X2 + 20 + i * 58, F2, 46, 30, 2, p, 30 + i) for i in range(5)]
    s += [standing(X2 + 300, F2, -1, reach=(X2 + 280, F2 - 60)), lightmask(ti, 0.6)]
    tx = 1120
    s += [rrect(tx, BASE - 260, 60, 260, 4, "url(#metalv)", f'stroke="{T.IN900}" stroke-width="2"')]
    s += [rrect(tx + 18, BASE - 240 + i * 50, 24, 30, 2, "url(#warmwin)", f'stroke="{T.IN900}"') for i in range(4)]
    s += [dish(tx + 30, BASE - 260, 0.7, 1)]
    for i in range(3):
        hx, lit = 1250 + i * 84, (0.4 + 0.6 * (i != 1))
        s += [house(hx, BASE, 62, 46, lit=i != 1), phone(hx + 70, BASE - 14, 18, lit)]
    s += [plinth(1240, BASE - 14, 250, 4)]
    s += [wire([(X + 170, F0 - 40), (714, F0 - 40)], "info", p, 6)]
    s += [wire([(1026, F2 - 60), (1060, F2 - 60), (1060, BASE - 120), (tx, BASE - 120)], "info", p, 10)]
    for i in range(3):
        s += [sight((tx + 60, BASE - 330), (1280 + i * 84, BASE - 70), 0.12)]
    return "".join(s), dict(dev=(X + 70, F0 - 60), tower=(tx + 30, BASE - 200), homes=(1350, BASE - 40))


@scene(
    ["How does a warehouse", "pick an order?"],
    "Robots bring the shelves to the picker, and the order leaves in minutes.",
    [
        (L1, "bots", "The shelf robots", "Slide under a shelf, lift it and carry it to whoever needs it."),
        (R1, "pick", "The picker", "Stays in one lit spot and takes the item the screen points to."),
        (R2, "dock", "The dock", "Boxes go out on the next van, sorted by street."),
    ],
    "A warehouse in cut-away: small robots carry shelves to a lit picking station, boxes ride a packing line, a van waits at the dock.",
    lit=(860, 820, 340),
)
def warehouse(p):
    s = [ground(440, 1500)]
    b, rr, inner = building(460, 660, [210], "saw", 6, ["ROOM_COOL"])
    X, F0, _, _ = rr[0]
    s += [b]
    route = [(X + 20, F0 - 6), (X + 360, F0 - 6)]
    s += [rrect(X + 10, F0 - 8, 360, 3, 1, T.L300, 'opacity="0.4"'), flow(route, "info", p, 10, gap=20)]
    s += [shelf_bot(X + 20 + i * 76, F0, 80 + i) for i in range(4)]
    s += [desk(X + 350, F0, 70), screen(X + 360, F0 - 100, 46, 30, "bars", p)]
    s += [standing(X + 430, F0, -1, reach=(X + 400, F0 - 40)), crate(X + 380, F0 - 26, 14)]
    s += [pendant_lamp(X + 390, F0 - 210, 40, 70)]
    s += [conveyor(X + 450, F0 - 40, 170)] + [crate(X + 460 + i * 40 + 40 * (p * 4 % 1), F0 - 40, 16) for i in range(3)]
    s += [machine(X + 560, F0, 60, 70)]
    s += [lightmask(inner, 0.65)]
    s += [road(1140, BASE - 14, 360), truck(1300, BASE - 14, 0.95, -1), standing(1400, BASE - 14, -1, carry=True)]
    s += [crate(1180 + i * 22, BASE - 14, 18) for i in range(2)]
    s += [flow([(1106, BASE - 30), (1230, BASE - 30)], "energy", p, 8, gap=14)]
    return "".join(s), dict(bots=(X + 100, F0 - 60), pick=(X + 400, F0 - 60), dock=(1300, BASE - 60))


@scene(
    ["Where does your", "email go?"],
    "From your desk to a sorting office of servers, past the spam wall, to an inbox.",
    [
        (L1, "desk", "Your desk", "Press send, and the letter leaves with an address on the front."),
        (R1, "wall", "The spam wall", "Turns away senders it does not trust, thousands an hour."),
        (R2, "inbox", "The inbox", "A lamp comes on in someone else's house."),
    ],
    "A desk at home, a sorting office of servers passing letters along a belt, a wall turning figures away and a lit inbox beyond it.",
    lit=(1300, 820, 300),
)
def email(p):
    s = [ground(440, 1500)]
    hm, hr, hi = building(460, 180, [120], "gable", tints=["ROOM"])
    X, F0, _, _ = hr[0]
    s += [
        hm,
        desk(X + 30, F0, 80),
        seated(X + 60, F0 - 14),
        screen(X + 70, F0 - 92, 46, 30, "line", p),
        lightmask(hi, 0.6),
    ]
    so, sr, si = building(690, 330, [110, 110], "flat", tints=["ROOM_COOL", "ROOM_COOL"])
    (x0, f0, _, _), (x1, f1, _, _) = sr
    s += [so] + [server_rack(x1 + 14 + i * 60, f1, 48, 96, 6, p, 40 + i) for i in range(5)]
    s += [conveyor(x0 + 10, f0 - 30, 220)] + [crate(x0 + 20 + i * 40 + 40 * (p * 4 % 1), f0 - 30, 12) for i in range(5)]
    s += [standing(x0 + 270, f0, -1, reach=(x0 + 244, f0 - 40)), lightmask(si, 0.6)]
    wx = 1100
    s += [rrect(wx, BASE - 200, 30, 200, 2, T.IN700, f'stroke="{T.IN900}" stroke-width="2"')]
    s += [line((wx, BASE - 200 + k * 25), (wx + 30, BASE - 200 + k * 25), T.IN800, 1.2) for k in range(1, 8)]
    s += [rrect(wx, BASE - 62, 30, 26, 2, "url(#warmwin)", f'stroke="{T.IN900}"')]
    s += [standing(1066 - k * 30, BASE, -1, alien=True) for k in range(2)] + [
        standing(1166, BASE, 1, reach=(1140, BASE - 40))
    ]
    ib, ir, ii = building(1250, 230, [130], "gable", tints=["ROOM_WARM"])
    X2, F2, _, _ = ir[0]
    s += [ib, desk(X2 + 60, F2, 90), seated(X2 + 90, F2 - 14, -1), cabinet(X2 + 20, F2)]
    s += [
        lantern(X2 + 110, F2 - 130, 0.28, p, glow_r=3.0),
        line((X2 + 110, F2 - 130), (X2 + 110, F2 - 116), T.IN900, 1.4),
    ]
    s += [lightmask(ii, 0.55)]
    s += [wire([(X + 170, F0 - 30), (704, F0 - 30)], "info", p, 6)]
    s += [cable([(1006, f0 - 50), (wx - 6, f0 - 50), (wx - 6, BASE - 50), (1264, BASE - 50)], 3)]
    s += [flow([(1006, f0 - 50), (wx - 6, f0 - 50), (wx - 6, BASE - 50), (1264, BASE - 50)], "info", p, 18, gap=14)]
    return "".join(s), dict(desk=(X + 70, F0 - 60), wall=(wx + 15, BASE - 150), inbox=(X2 + 110, F2 - 70))


@scene(
    ["How does a city keep the", "lights on in a heatwave?"],
    "Batteries and a spare plant cover the afternoon peak while the dial is watched.",
    [
        (L1, "batt", "The battery hall", "Charged at noon from the sun, emptied at six when everyone gets home."),
        (R1, "dial", "The demand dial", "Every air conditioner in the city pushes this needle to the right."),
        (R2, "peak", "The peaker plant", "Sleeps most of the year and wakes for the hottest hours."),
    ],
    "A grid under a hot sun: a hall of batteries, a peaker plant with a chimney, a big demand dial and a street of cooled homes.",
    lit=(700, 820, 380),
)
def heatwave(p):
    s = [ground(440, 1500)]
    s += [glow(1100, 380, 160, op=0.8), circ(1100, 380, 44, "url(#warmwin)", f'stroke="{T.W400}" stroke-width="1.4"')]
    s += [solar_panel(470, BASE, 60), solar_panel(540, BASE, 60)]
    bh, br, bi = building(620, 300, [140], "flat", tints=["ROOM_COOL"])
    X, F0, _, _ = br[0]
    s += [bh] + [battery(X + 14 + i * 52, F0 - 120, 38, 116, 0.4 + 0.15 * i, 6) for i in range(4)]
    s += [standing(X + 240, F0, -1, reach=(X + 220, F0 - 60)), lightmask(bi, 0.6)]
    pk, pkr, pki = building(960, 200, [130], "saw", 2, ["ROOM_WARM"])
    X2, F2, _, _ = pkr[0]
    s += [rrect(1100, F2 - 230, 26, 120, 2, "url(#metalv)", f'stroke="{T.IN900}" stroke-width="2"'), pk]
    s += [machine(X2 + 10, F2, 80, 90), standing(X2 + 120, F2, -1, reach=(X2 + 96, F2 - 50)), lightmask(pki, 0.6)]
    s += [
        circ(1113 + 6 * k, F2 - 250 - 22 * k - 10 * frac(p * 2 + k / 3), 10 + 4 * k, T.V300, 'opacity="0.35"')
        for k in range(3)
    ]
    s += [line((1224, BASE), (1224, BASE - 100), T.L200, 2.4), gauge(1224, BASE - 110, 46, 0.84, p)]
    s += [house(1290 + i * 70, BASE, 56, 44) for i in range(3)]
    s += [
        rrect(1290 + i * 70 + 40, BASE - 20, 18, 14, 2, T.V300, f'stroke="{T.IN900}" stroke-width="1"')
        for i in range(3)
    ]
    s += [wire([(906, BASE - 40), (974, BASE - 40)], "energy", p, 6)]
    s += [wire([(1146, BASE - 40), (1180, BASE - 40), (1180, BASE - 8), (1500, BASE - 8)], "energy", p, 18)]
    s += [flow([(1300, BASE - 70), (1500, BASE - 70)], "water", p, 8, gap=26)]
    return "".join(s), dict(batt=(X + 120, F0 - 70), dial=(1224, BASE - 130), peak=(X2 + 50, F2 - 60))


@scene(
    ["How does an insurer", "decide on a claim?"],
    "An assessor sees the damage, the office checks the policy, and the vault pays.",
    [
        (L1, "house", "The flooded house", "Photos, a list of what was lost and one long phone call."),
        (R1, "office", "The claims office", "Reads the policy line by line: what is covered and how much."),
        (R2, "vault", "The payout", "Money flows back to the house, often within a few weeks."),
    ],
    "A flooded house under rain, an assessor's van outside, an office of desks checking files and a vault paying money back to the house.",
    lit=(1000, 760, 380),
)
def insurance(p):
    s = [ground(440, 1500)]
    s += [cloud(540, 560, 0.8, p, rain=True, bolt=False, seed=8)]
    s += [house(480, BASE, 120, 80)]
    s += [rrect(462, BASE - 30, 166, 30, 3, T.B600, f'opacity="0.55" stroke="{T.B200}" stroke-width="1"')]
    s += [
        line(
            (470 + i * 40, BASE - 20 + 6 * (i % 2)),
            (494 + i * 40, BASE - 20 + 6 * (i % 2)),
            T.B200,
            1.4,
            'opacity="0.7"',
        )
        for i in range(4)
    ]
    s += [road(650, BASE - 14, 160), truck(730, BASE - 14, 0.8, -1), standing(630, BASE, 1, reach=(650, BASE - 36))]
    b, rr, inner = building(860, 380, [130, 130], "flat", tints=["ROOM", "ROOM_WARM"])
    (x0, f0, _, _), (x1, f1, _, _) = rr
    s += [b] + [desk(x1 + 20 + k * 110, f1, 80) + seated(x1 + 50 + k * 110, f1 - 14) for k in range(3)]
    s += [screen(x1 + 30 + k * 110, f1 - 100, 44, 30, "bars" if k % 2 else "line", p) for k in range(3)]
    s += [pendant_lamp(x1 + 225, f1 - 130, 26)]
    s += [cabinet(x0 + 20 + i * 34, f0) for i in range(3)] + [shelf(x0 + 130, f0, 90, 100, 4, seed=90, lit=0.2)]
    s += [standing(x0 + 250, f0, -1, reach=(x0 + 226, f0 - 50)), lightmask(inner, 0.65)]
    vb, vr, _ = building(1280, 220, [150], "gable", tints=["ROOM_DEEP"])
    X, F0, _, _ = vr[0]
    s += [vb, vault_door(X + 70, F0 - 64, 52), crate(X + 140, F0, 18), crate(X + 160, F0, 18)]
    s += [flow(curve((1300, F0 - 160), (600, BASE - 120), -400), "energy", p, 30, gap=16)]
    s += [flow([(820, BASE - 40), (874, BASE - 40)], "info", p, 4, gap=12)]
    return "".join(s), dict(house=(540, BASE - 60), office=(x1 + 170, f1 - 60), vault=(X + 70, F0 - 64))


def sheet(x, y, h=18, lit=False):
    """A page standing on y, x the left edge, with three lines of text."""
    w = h * 0.74
    s = rrect(x, y - h, w, h, 1.5, T.W200 if lit else T.MIST, f'stroke="{T.IN900}" stroke-width="0.8"')
    return s + "".join(
        line((x + 2.5, y - h + 4 + k * 4), (x + w - 2.5, y - h + 4 + k * 4), T.IN800, 0.9) for k in range(3)
    )


@scene(
    ["How does encryption keep", "a message private?"],
    "The message travels in a locked box that only the receiver's key can open.",
    [
        (L1, "post", "The key exchange", "Both houses agree on a lock in public, yet only one can open it."),
        (R1, "ear", "The eavesdropper", "Sees every box go by and opens none of them."),
        (R2, "home", "The receiver", "Holds the only key that fits, and reads the message inside."),
    ],
    "Two lit houses pass a locked box along an arc of light; a post office trades keys between them while a figure watches from behind a wall.",
    lit=(960, 700, 400),
)
def encryption(p):
    s = [ground(440, 1500)]
    for hx in (460, 1290):
        hb, hr, hi = building(hx, 200, [120], "gable", tints=["ROOM_WARM"])
        X, F0, _, _ = hr[0]
        side = 1 if hx < 960 else -1
        s += [
            hb,
            desk(X + 40, F0, 90),
            seated(X + 86 - 20 * side, F0 - 14, side),
            cabinet(X + (130 if side > 0 else 10), F0),
        ]
        s += [pendant_lamp(X + 86, F0 - 120, 24), padlock(X + 86, F0 - 26, 0.8, side > 0), lightmask(hi, 0.6)]
    po, pr, pi = building(820, 280, [130], "gable", tints=["ROOM"])
    X, F0, _, _ = pr[0]
    s += [
        po,
        desk(X + 60, F0, 140),
        standing(X + 40, F0, 1, reach=(X + 70, F0 - 30)),
        standing(X + 220, F0, -1, reach=(X + 190, F0 - 30)),
    ]
    s += [door_key(X + 100, F0 - 40, 0.9), door_key(X + 140, F0 - 40, 0.9)]
    s += [shelf(X + 80, F0 - 70, 90, 50, 2, seed=95, lit=0.3), pendant_lamp(X + 126, F0 - 130, 22)]
    s += [flow([(674, BASE - 30), (834, BASE - 30)], "energy", p, 10, gap=14)]
    s += [flow([(1086, BASE - 30), (1304, BASE - 30)], "energy", p, 12, gap=14)]
    arc = curve((620, BASE - 190), (1330, BASE - 190), -330)
    s += [flow(arc, "info", p, 40, gap=16)]
    bx, by = arc[12]
    s += [
        glow(bx, by - 14, 50, op=0.7),
        rrect(bx - 20, by - 30, 40, 30, 3, T.V400, f'stroke="{T.IN900}" stroke-width="1.6"'),
    ]
    s += [padlock(bx, by - 2, 0.9)]
    s += [rrect(1180, BASE - 110, 22, 110, 2, T.IN700, f'stroke="{T.IN900}" stroke-width="2"')]
    s += [line((1180, BASE - 110 + k * 22), (1202, BASE - 110 + k * 22), T.IN800, 1.2) for k in range(1, 5)]
    s += [standing(1150, BASE, 1, reach=(1176, BASE - 46))]
    s += [sight((1160, BASE - 60), (bx + 30, by + 10), 0.15)]
    return "".join(s), dict(post=(X + 126, F0 - 60), ear=(1150, BASE - 50), home=(1376, BASE - 70))


@scene(
    ["What is a blockchain,", "really?"],
    "A row of glass vaults, each sealed to the last, copied in many houses.",
    [
        (L1, "first", "The first vault", "Holds a page of records and a seal anyone can check."),
        (R1, "new", "The newest vault", "Sealed to the one before, so no old page can change unseen."),
        (R2, "copies", "The copies", "Every house keeps the whole row and compares it with the others."),
    ],
    "A row of glass vaults on a long plinth, each linked to the next by a lit seal, above a street of houses that each keep a copy.",
    centre=(960, 600),
    lit=(1290, 700, 340),
)
def blockchain(p):
    s = [ground(440, 1500)]
    y0 = 790
    s += [plinth(480, y0, 940, 12)]
    for i in range(5):
        x = 500 + i * 186
        s += [
            rrect(x, y0 - 120, 150, 120, 6, T.MIST, f'fill-opacity="{T.GLASS_OP}" stroke="{T.L200}" stroke-width="1.8"')
        ]
        s += [rrect(x + 4, y0 - 116, 142, 3, 1.5, T.L300, 'opacity="0.6"')]
        s += [sheet(x + 16 + k * 22, y0 - 8, 22, k == 2 and i == 4) for k in range(5)]
        s += [rrect(x + 12, y0 - 60, 126, 6, 2, T.IN600)] + [crate(x + 20 + k * 30, y0 - 60, 16) for k in range(4)]
        if i:
            s += [cable([(x - 36, y0 - 90), (x, y0 - 90)], 3), padlock(x - 18, y0 - 80, 0.8)]
    s += [glow(1318, y0 - 60, 130, 90, op=0.8), standing(1440, y0, -1, reach=(1410, y0 - 60))]
    s += [line((500 + i * 186 + 75, y0 + 12), (500 + i * 186 + 75, BASE), T.L200, 2.4) for i in range(5)]
    for i in range(7):
        hx = 470 + i * 146
        s += [house(hx, BASE, 70, 50, lit=i % 3 != 1)]
        s += [rrect(hx + 6 + k * 12, BASE - 70 - 34, 9, 7, 1, T.W200 if k == 4 else T.V400) for k in range(5)]
    s += [flow([(1240 + 75, y0 + 30), (1240 + 75, BASE - 110)], "info", p, 6, gap=14)]
    s += [flow([(500 + 75, BASE - 110), (500 + 75, y0 + 30)], "info", p, 6, gap=14)]
    return "".join(s), dict(first=(575, y0 - 60), new=(1314, y0 - 60), copies=(1050, BASE - 60))


@scene(
    ["How does a neural network", "see a cat?"],
    "Each floor finds bigger patterns, from dots to edges to shapes to a cat.",
    [
        (L2, "pix", "The pixels", "The ground floor sees only dots: thousands of small squares of colour."),
        (L1, "mid", "The middle floors", "Join dots into edges, then edges into ears, eyes and whiskers."),
        (R1, "cat", "The top floor", "Puts the shapes together and lights one word: cat."),
    ],
    "A cut-away tower: a grid of dots on the ground floor, edges and shapes above, and a glowing cat on the top floor.",
    centre=(960, 560),
    lit=(960, 470, 360),
)
def neural_network(p):
    s = [ground(560, 1360)]
    b, rr, inner = building(640, 640, [120, 110, 110, 130], "flat", tints=["ROOM_DEEP", "ROOM", "ROOM", "ROOM_WARM"])
    (x0, f0, w0, _), (x1, f1, _, _), (x2, f2, _, _), (x3, f3, _, _) = rr
    s += [b]
    for i in range(22):
        for k in range(4):
            on = (i * 7 + k * 3) % 5 == 0
            s += [
                rrect(
                    x0 + 40 + i * 20,
                    f0 - 100 + k * 20,
                    12,
                    12,
                    2,
                    T.W200 if on else T.V400,
                    f'stroke="{T.IN900}" stroke-width="0.6"',
                )
            ]
    s += [standing(x0 + 530, f0, -1, reach=(x0 + 500, f0 - 50))]
    for i in range(12):
        a = math.pi * ((i * 5) % 8) / 8
        cx, cy = x1 + 50 + i * 38, f1 - 55
        s += [
            line(
                (cx - 13 * math.cos(a), cy - 13 * math.sin(a)),
                (cx + 13 * math.cos(a), cy + 13 * math.sin(a)),
                T.L200,
                3,
                'stroke-linecap="round"',
            )
        ]
    s += [standing(x1 + 540, f1, -1, reach=(x1 + 516, f1 - 40))]
    shapes = [circ(x2 + 70, f2 - 50, 22, "none", f'stroke="{T.L200}" stroke-width="3"')]
    shapes += [
        path(
            P([(x2 + 150, f2 - 26), (x2 + 172, f2 - 76), (x2 + 194, f2 - 26)]),
            "none",
            f'stroke="{T.L200}" stroke-width="3" stroke-linejoin="round"',
        )
    ]
    shapes += [ell(x2 + 280, f2 - 50, 34, 18, "none", f'stroke="{T.L200}" stroke-width="3"')]
    shapes += [
        path(
            P([(x2 + 360, f2 - 30), (x2 + 370, f2 - 78), (x2 + 392, f2 - 50)]),
            "none",
            f'stroke="{T.L200}" stroke-width="3" stroke-linejoin="round"',
        )
    ]
    s += shapes + [standing(x2 + 470, f2, -1, reach=(x2 + 440, f2 - 50)), standing(x2 + 540, f2, -1)]
    s += [
        cat(960, f3, 0.9),
        standing(x3 + 120, f3, 1, reach=(x3 + 150, f3 - 40)),
        standing(x3 + 490, f3, -1, reach=(x3 + 460, f3 - 40)),
    ]
    s += [lightmask(inner, 0.7)]
    for fy in (f0, f1, f2):
        s += [flow([(x0 + 18, fy - 20), (x0 + 18, fy - 120)], "info", p, 8, gap=14)]
        s += [flow([(x0 + w0 - 18, fy - 20), (x0 + w0 - 18, fy - 120)], "info", p, 8, gap=14)]
    return "".join(s), dict(pix=(x0 + 200, f0 - 70), mid=(x1 + 250, f1 - 60), cat=(960, f3 - 70))


@scene(
    ["How does a search engine", "rank pages?"],
    "Vans collect the pages, a library indexes them, and a hall ranks the best first.",
    [
        (L1, "vans", "The crawlers", "Drive every road of the web, copying each page they pass."),
        (R1, "lib", "The index", "Every word filed with the pages that use it, like the back of a book."),
        (R2, "podium", "The judging hall", "Weighs each page for your question and puts the best on top."),
    ],
    "Crawler vans on a road, a library of indexed shelves, and a judging hall where pages stand on a lit podium.",
    lit=(1250, 820, 320),
)
def search_engine(p):
    s = [ground(440, 1500)]
    s += [road(450, BASE - 14, 240), truck(520, BASE - 14, 0.7), truck(640, BASE - 14, 0.7)]
    lb, lr, li = building(720, 330, [110, 110], "gable", tints=["ROOM_DEEP", "ROOM"])
    (x0, f0, _, _), (x1, f1, _, _) = lr
    s += [lb] + [shelf(x1 + 14 + i * 72, f1, 64, 90, 3, "books", seed=100 + i, lit=0.1) for i in range(4)]
    s += [cabinet(x0 + 14 + i * 32, f0) for i in range(5)] + [desk(x0 + 190, f0, 70), seated(x0 + 216, f0 - 14)]
    s += [standing(x0 + 290, f0, -1, reach=(x0 + 266, f0 - 40)), lightmask(li, 0.6)]
    hl, hr, hi = building(1100, 380, [170], "flat", tints=["ROOM_WARM"])
    X, F0, _, _ = hr[0]
    s += [hl]
    px = X + 120
    for dx, h in ((0, 60), (-60, 40), (60, 26)):
        s += [rrect(px + dx, F0 - h, 56, h, 2, T.V400, f'stroke="{T.IN900}" stroke-width="1.6"')]
    s += [
        glow(px + 28, F0 - 100, 70, op=0.8),
        sheet(px + 18, F0 - 60, 26, True),
        sheet(px - 50, F0 - 40, 22),
        sheet(px + 70, F0 - 26, 20),
    ]
    s += [
        desk(X + 250, F0, 80),
        seated(X + 266, F0 - 14, -1),
        seated(X + 316, F0 - 14, -1),
        pendant_lamp(X + 148, F0 - 170, 40, 70),
    ]
    s += [lightmask(hi, 0.6)]
    s += [wire([(690, BASE - 40), (734, BASE - 40)], "info", p, 4)]
    s += [wire([(1056, f1 - 50), (1080, f1 - 50), (1080, F0 - 100), (1114, F0 - 100)], "info", p, 10)]
    return "".join(s), dict(vans=(580, BASE - 60), lib=(x1 + 150, f1 - 60), podium=(px + 28, F0 - 80))


def price_tag(x, y, up=True):
    """Price tag hanging from (x, y) on a string, with a small arrow above it when the price is rising."""
    s = line((x, y), (x, y + 10), T.L200, 1)
    s += path(
        P([(x - 8, y + 16), (x, y + 10), (x + 8, y + 16), (x + 8, y + 30), (x - 8, y + 30)]),
        T.W200,
        f'stroke="{T.IN900}" stroke-width="1"',
    )
    s += circ(x, y + 15, 1.6, T.IN900)
    return s + (path(P([(x + 12, y + 22), (x + 17, y + 14), (x + 22, y + 22)]), T.W300) if up else "")


@scene(
    ["How does inflation", "happen?"],
    "When money grows faster than the things it buys, every price tag climbs.",
    [
        (L1, "print", "The money printer", "New money enters the town square faster than new goods do."),
        (R1, "bank", "The central bank", "Sets the price of borrowing to slow the printer or speed it up."),
        (R2, "shops", "The shops", "More money chasing the same shelves: tags go up, a little each week."),
    ],
    "A town square with a money printer pushing glowing notes into a crowd, shops raising their price tags and a central bank tower.",
    lit=(700, 820, 360),
)
def inflation(p):
    s = [ground(440, 1500)]
    pr, prr, pri = building(460, 280, [150], "saw", 3, ["ROOM_WARM"])
    X, F0, _, _ = prr[0]
    s += [pr, machine(X + 20, F0, 90, 100), conveyor(X + 120, F0 - 40, 120)]
    s += [sheet(X + 126 + i * 26 + 26 * (p * 4 % 1), F0 - 40, 16, True) for i in range(4)]
    s += [
        standing(X + 230, F0, -1, reach=(X + 210, F0 - 50)),
        pendant_lamp(X + 120, F0 - 150, 30, 60),
        lightmask(pri, 0.6),
    ]
    s += [standing(780 + i * 34, BASE, 1 if i % 2 else -1, carry=i % 2 == 0) for i in range(5)]
    for k, sx in enumerate((960, 1100)):
        sh, shr, shi = building(sx, 120, [110], "gable", tints=["ROOM"])
        X2, F2, _, _ = shr[0]
        s += [
            sh,
            shelf(X2 + 8, F2, 76, 70, 3, seed=110 + k, lit=0.2),
            standing(X2 + 82, F2, -1, reach=(X2 + 60, F2 - 40)),
        ]
        s += [price_tag(X2 + 20 + i * 26, F2 - 106) for i in range(3)]
    bt = 1270
    s += [rrect(bt, BASE - 300, 160, 300, 4, "url(#metalv)", f'stroke="{T.IN900}" stroke-width="2.4"')]
    s += [rrect(bt + 14, BASE - 280 + r * 64, 132, 50, 2, T.ROOM_DEEP, f'stroke="{T.IN800}"') for r in range(4)]
    s += [arcade(bt + 18, BASE - 236 + r * 64, 124, 4, 40, r == 1) for r in range(4)]
    s += [
        path(
            P([(bt - 10, BASE - 300), (bt + 80, BASE - 350), (bt + 170, BASE - 300)]),
            T.V500,
            f'stroke="{T.IN900}" stroke-width="2.4" stroke-linejoin="round"',
        )
    ]
    s += [seated(bt + 60, BASE - 186), desk(bt + 40, BASE - 172, 70), clock(bt + 80, BASE - 322, 11, p)]
    s += [flow([(X + 250, F0 - 40), (760, F0 - 40), (960, F0 - 40)], "energy", p, 16, gap=14)]
    s += [flow(curve((bt + 20, BASE - 240), (X + 140, F0 - 160), -140), "info", p, 24, gap=16)]
    return "".join(s), dict(print=(X + 65, F0 - 70), bank=(bt + 80, BASE - 200), shops=(1040, BASE - 120))


@scene(
    ["How does the immune system", "fight a virus?"],
    "Guards spot the invader, the barracks trains a reply, and a factory makes antibodies.",
    [
        (L1, "gate", "The gate guards", "Stop anything that looks strange and raise the alarm."),
        (R1, "barracks", "The training barracks", "Studies the invader and trains a team that fits it exactly."),
        (R2, "factory", "The antibody factory", "Makes millions of small locks that stick to the virus and stop it."),
    ],
    "A walled city: viruses outside the gate, guards at the wall, a training barracks and a factory sending glowing antibodies out.",
    lit=(1020, 820, 380),
)
def immune_system(p):
    s = [ground(440, 1500)]
    s += [virus(500 + (i % 3) * 50, BASE - 60 - (i // 3) * 90 - 20 * (i % 2), 14, p) for i in range(6)]
    wl = 640
    s += [rrect(wl, BASE - 220, 30, 220, 2, T.IN700, f'stroke="{T.IN900}" stroke-width="2"')]
    s += [rrect(wl - 6, BASE - 232, 42, 14, 2, T.V400, f'stroke="{T.IN900}" stroke-width="1.6"')]
    s += [
        standing(wl - 20, BASE, -1, reach=(wl - 44, BASE - 30)),
        standing(wl + 50, BASE, -1, reach=(wl + 20, BASE - 40)),
    ]
    s += [
        lantern(wl + 15, BASE - 232 - 60, 0.24, p, glow_r=2.4),
        line((wl + 15, BASE - 232), (wl + 15, BASE - 292), T.IN900, 1.4),
    ]
    bk, br, bi = building(740, 300, [150], "gable", tints=["ROOM_WARM"])
    X, F0, _, _ = br[0]
    s += [bk, virus(X + 60, F0 - 70, 16, p, tame=True), line((X + 60, F0 - 54), (X + 60, F0), T.L200, 2)]
    s += [standing(X + 110 + i * 40, F0, -1, reach=(X + 90 + i * 40, F0 - 40) if i == 0 else None) for i in range(4)]
    s += [board(X + 140, F0 - 130, 120, 54, 4, 2, 0.6, p), pendant_lamp(X + 120, F0 - 150, 24), lightmask(bi, 0.6)]
    fc, fr, fi = building(1080, 280, [150], "saw", 3, ["ROOM_COOL"])
    X2, F2, _, _ = fr[0]
    s += [fc, machine(X2 + 20, F2, 80, 90), conveyor(X2 + 110, F2 - 30, 130)]
    s += [antibody(X2 + 124 + i * 30 + 30 * (p * 4 % 1), F2 - 44, 1.2) for i in range(4)]
    s += [standing(X2 + 250, F2, -1, reach=(X2 + 230, F2 - 40)), lightmask(fi, 0.6)]
    s += [house(1380, BASE, 50, 40, lit=False), house(1440, BASE, 50, 40)]
    arc = curve((X2 + 140, F2 - 170), (560, BASE - 200), -160)
    s += [antibody(x, y, 1.0, i * 0.7) for i, (x, y) in enumerate(arc[3:-3:3])]
    s += [flow(arc, "energy", p, 30, gap=18)]
    s += [flow([(X + 270, F0 - 40), (1094, F0 - 40)], "info", p, 6, gap=14)]
    return "".join(s), dict(gate=(wl + 15, BASE - 120), barracks=(X + 140, F0 - 60), factory=(X2 + 60, F2 - 60))


@scene(
    ["How does a vaccine", "teach the body?"],
    "A harmless look-alike arrives, the barracks learns its face, and remembers it for years.",
    [
        (L1, "dummy", "The look-alike", "Carries the virus's face but cannot make anyone ill."),
        (R1, "memory", "The memory wall", "Keeps the face on file, so the next real visit is short."),
        (R2, "gate", "Years later", "The real virus arrives, and the guards already know it."),
    ],
    "A walled city where a van brings a pale training dummy to the barracks, a wall of lit memories, and a real virus turned away at the gate.",
    lit=(900, 820, 380),
)
def vaccine_memory(p):
    s = [ground(440, 1500)]
    s += [road(450, BASE - 14, 200), truck(530, BASE - 14, 0.8)]
    s += [virus(536, BASE - 82, 12, p, tame=True)]
    bk, br, bi = building(720, 420, [140, 120], "gable", tints=["ROOM_WARM", "ROOM"])
    (x0, f0, _, _), (x1, f1, _, _) = br
    s += [bk, virus(x0 + 70, f0 - 70, 16, p, tame=True), line((x0 + 70, f0 - 54), (x0 + 70, f0), T.L200, 2)]
    s += [standing(x0 + 120 + i * 40, f0, -1, reach=(x0 + 100 + i * 40, f0 - 40) if i == 0 else None) for i in range(4)]
    s += [pendant_lamp(x0 + 120, f0 - 140, 26), desk(x0 + 300, f0, 70), seated(x0 + 326, f0 - 14, -1)]
    s += [board(x1 + 20, f1 - 100, 220, 80, 6, 3, 0.85, p), standing(x1 + 270, f1, -1, reach=(x1 + 244, f1 - 60))]
    s += [bed(x1 + 300, f1, 70)]
    s += [lightmask(bi, 0.6)]
    wl = 1230
    s += [rrect(wl, BASE - 220, 30, 220, 2, T.IN700, f'stroke="{T.IN900}" stroke-width="2"')]
    s += [rrect(wl - 6, BASE - 232, 42, 14, 2, T.V400, f'stroke="{T.IN900}" stroke-width="1.6"')]
    s += [standing(wl - 20, BASE, 1, reach=(wl + 6, BASE - 40)), standing(wl + 50, BASE, 1, reach=(wl + 76, BASE - 30))]
    s += [antibody(wl + 110 + 14 * k, BASE - 70 - 18 * (k % 2), 1.1, k) for k in range(3)]
    s += [virus(1440, BASE - 80, 14, p), virus(1470, BASE - 150, 12, p)]
    s += [flow([(650, BASE - 40), (734, BASE - 40)], "energy", p, 6, gap=12)]
    s += [
        flow(
            [(1126, f1 - 60), (1180, f1 - 60), (1180, BASE - 260), (wl + 15, BASE - 260), (wl + 15, BASE - 236)],
            "info",
            p,
            12,
            gap=14,
        )
    ]
    return "".join(s), dict(dummy=(x0 + 70, f0 - 70), memory=(x1 + 130, f1 - 60), gate=(1440, BASE - 80))


@scene(
    ["How does climate change", "warm the planet?"],
    "Sunlight gets in, but a thicker blanket of gases keeps more of the heat from leaving.",
    [
        (L1, "sun", "The sunlight", "Arrives as light, passes the blanket easily and warms the ground."),
        (R1, "blanket", "The blanket", "Gases from chimneys and exhausts thicken it a little every year."),
        (R2, "house", "The trapped heat", "Leaves as warmth, is turned back by the blanket, and builds up."),
    ],
    "A town under a blanket of sky: sunlight streams in, heat rises and is turned back down, and a chimney thickens the blanket.",
    centre=(960, 560),
    lit=(1000, 820, 420),
    focus=(420, 190, 1500, 990),
)
def climate(p):
    s = [ground(440, 1500)]
    s += [glow(560, 330, 120, op=0.9), circ(560, 330, 36, "url(#warmwin)", f'stroke="{T.W400}" stroke-width="1.4"')]
    sky = curve((440, 640), (1500, 640), -360, 40)
    low = curve((440, 680), (1500, 680), -360, 40)
    s += [path(P(sky + low[::-1]), T.V400, f'opacity="0.45" stroke="{T.L200}" stroke-width="1.2"')]
    s += [path(P(sky, False), "none", f'stroke="{T.L300}" stroke-width="1.6" opacity="0.7"')]
    for k in range(3):
        a, b = (600 + k * 30, 380), (760 + k * 160, BASE - 70)
        s += [flow([a, b], "energy", p, 20, gap=18, r=2.6)]
    for k in range(3):
        x = 1000 + k * 150
        up = [(x, BASE - 80), (x + 30, 520 + 10 * k), (x + 60, BASE - 90)]
        s += [flow(up, "info", p, 24, gap=16)]
    s += [house(780, BASE, 90, 60), house(900, BASE, 80, 56, lit=False), tree(1020, BASE, 1.1, 7)]
    fc, fr, fi = building(1100, 200, [110], "saw", 2, ["ROOM_WARM"])
    X, F0, _, _ = fr[0]
    s += [rrect(X + 150, F0 - 220, 22, 110, 2, "url(#metalv)", f'stroke="{T.IN900}" stroke-width="2"'), fc]
    s += [machine(X + 20, F0, 60, 70), standing(X + 110, F0, -1, reach=(X + 90, F0 - 40)), lightmask(fi, 0.6)]
    s += [
        circ(X + 161 + 8 * k, F0 - 240 - 30 * k - 14 * frac(2 * p + k / 4), 9 + 5 * k, T.V300, 'opacity="0.4"')
        for k in range(4)
    ]
    s += [road(1330, BASE - 14, 170), car(1400, BASE - 14, 0.7)]
    s += [
        line((700, BASE), (700, BASE - 60), T.L200, 2),
        rrect(692, BASE - 150, 16, 90, 8, T.IN800, f'stroke="{T.L200}" stroke-width="1.4"'),
    ]
    s += [rrect(697, BASE - 120, 6, 56, 3, "url(#warmwin)"), circ(700, BASE - 66, 8, T.W300, 'filter="url(#dotglow)"')]
    return "".join(s), dict(sun=(600, 380), blanket=(1200, 500), house=(1180, 600))


def radiator(x, y, w=60, h=50, lit=True):
    """Heater standing on y, x the left edge: fins on short legs, glowing when on."""
    s = glow(x + w / 2, y - h / 2, w, h, op=0.7) if lit else ""
    s += rrect(x, y - h - 6, w, h, 4, T.V400, f'stroke="{T.IN900}" stroke-width="1.6"')
    s += "".join(
        rrect(x + 5 + i * (w - 10) / 6, y - h, (w - 10) / 6 - 3, h - 12, 2, "url(#warmwin)" if lit else T.IN700)
        for i in range(6)
    )
    return s + line((x + 6, y - 6), (x + 6, y), T.L200, 2) + line((x + w - 6, y - 6), (x + w - 6, y), T.L200, 2)


@scene(
    ["How do feedback", "loops work?"],
    "The sensor reads the room, the heater answers, and the room changes what the sensor reads.",
    [
        (L1, "heat", "The heater", "Turns on when told and warms the room a little at a time."),
        (R1, "sense", "The sensor", "Reads the room and tells the heater: more, less or stop."),
        (R2, "room", "The room", "Warms, and in warming changes the next reading. The loop closes."),
    ],
    "A cut-away house: a glowing heater, a person reading in a chair and a wall dial, joined by a loop of light that runs round all three.",
    lit=(760, 820, 400),
)
def feedback_loop(p):
    s = [ground(500, 1420)]
    b, rr, inner = building(560, 800, [250], "flat", tints=["ROOM_WARM"])
    X, F0, W, _ = rr[0]
    s += [
        b,
        radiator(X + 50, F0, 90, 64),
        desk(X + 300, F0, 80),
        seated(X + 280, F0 - 14),
        shelf(X + 400, F0, 80, 110, 4, "books", seed=120, lit=0.1),
    ]
    s += [
        pendant_lamp(X + 330, F0 - 250, 40, 60),
        rrect(X + 520, F0 - 180, 120, 90, 3, T.IN800, f'stroke="{T.IN900}" stroke-width="2"'),
    ]
    s += [
        line((X + 580, F0 - 180), (X + 580, F0 - 90), T.IN900, 1.6),
        line((X + 520, F0 - 135), (X + 640, F0 - 135), T.IN900, 1.6),
    ]
    s += [gauge(X + 700, F0 - 150, 30, 0.55, p), standing(X + 660, F0, 1, reach=(X + 680, F0 - 40))]
    loop = [
        (X + 95, F0 - 80),
        (X + 95, F0 - 215),
        (X + 700, F0 - 215),
        (X + 700, F0 - 190),
        (X + 742, F0 - 190),
        (X + 742, F0 - 30),
        (X + 160, F0 - 30),
        (X + 160, F0 - 60),
        (X + 95, F0 - 60),
        (X + 95, F0 - 80),
    ]
    s += [cable(loop, 2), flow(loop, "energy", p, 70, gap=18, r=2.8)]
    s += [lightmask(inner, 0.55)]
    return "".join(s), dict(heat=(X + 95, F0 - 40), sense=(X + 700, F0 - 160), room=(X + 300, F0 - 60))


def bucket(x, y, level=0.5):
    """Bucket standing on y, x the left edge, holding water to `level`."""
    s = path(
        P([(x, y - 22), (x + 24, y - 22), (x + 20, y), (x + 4, y)]), T.V400, f'stroke="{T.IN900}" stroke-width="1.4"'
    )
    return s + rrect(x + 4, y - 20 * level, 16, 20 * level - 2, 1, T.B600, 'opacity="0.8"')


@scene(
    ["What is technical", "debt?"],
    "A shiny front held up by props, buckets and tape, paid back a little each week.",
    [
        (L1, "front", "The front", "What customers see: new rooms, bright windows, on time."),
        (R1, "props", "The props", "Quick fixes that held for a week and are still holding, just."),
        (R2, "fix", "The repair crew", "Each week they take down one prop and build the wall properly."),
    ],
    "A cut-away building with a bright, busy front and, behind the wall, props, taped pipes and buckets catching drips.",
    lit=(760, 800, 360),
)
def tech_debt(p):
    s = [ground(460, 1460)]
    b, rr, inner = building(500, 900, [150, 140], "flat", tints=["ROOM_WARM", "ROOM_WARM"])
    (x0, f0, w0, _), (x1, f1, _, _) = rr
    s += [b, room(x0 + 430, f1 - 140, w0 - 430, 290, "ROOM_DEEP"), wall(x0 + 430, f1 - 140, 290)]
    s += [
        arcade(x0 + 20, f1, 380, 6, 90),
        desk(x1 + 120, f1, 80),
        seated(x1 + 150, f1 - 14),
        standing(x1 + 260, f1, -1),
    ]
    s += [
        desk(x0 + 40, f0, 120),
        seated(x0 + 70, f0 - 14),
        seated(x0 + 130, f0 - 14, -1),
        standing(x0 + 240, f0, 1, carry=True),
    ]
    s += [standing(x0 + 300, f0, -1), pendant_lamp(x0 + 200, f0 - 150, 30), pendant_lamp(x0 + 200, f1 - 140, 26, 40)]
    bx = x0 + 440
    s += [
        line((bx + 20, f1 - 140), (bx + 100, f1 - 2), T.L200, 4),
        line((bx + 200, f1 - 140), (bx + 130, f1 - 2), T.L200, 4),
    ]
    s += [line((bx + 40, f0 - 150), (bx + 40, f0), T.L200, 5), line((bx + 300, f0 - 150), (bx + 250, f0), T.L200, 4)]
    tp = [(bx, f1 - 110), (bx + 330, f1 - 110), (bx + 330, f0 - 120)]
    s += [pipe(tp, 8)] + [
        rrect(bx + 60 + i * 80, f1 - 116, 12, 12, 2, T.W200, f'stroke="{T.IN900}" stroke-width="0.8"') for i in range(3)
    ]
    for k, dx in enumerate((120, 230)):
        s += [
            bucket(bx + dx - 12, f0, 0.4 + 0.3 * k),
            flow([(bx + dx, f1 + 10), (bx + dx, f0 - 26)], "water", p, 4, gap=40),
        ]
    s += [
        ladder(bx + 360, f0 - 150, f0),
        standing(bx + 400, f0, -1, reach=(bx + 376, f0 - 60)),
        crate(bx + 300, f0, 16),
    ]
    s += [standing(bx + 290, f1, -1, reach=(bx + 270, f1 - 50))]
    s += [lightmask(inner, 0.6)]
    return "".join(s), dict(front=(x0 + 200, f1 - 60), props=(bx + 110, f1 - 70), fix=(bx + 390, f0 - 50))


@scene(
    ["How does a company", "make decisions?"],
    "Numbers climb from the floors to the boardroom, and the decision comes back down.",
    [
        (L1, "data", "The floors", "Sales, support and the warehouse each send up a few numbers a week."),
        (R1, "board", "The boardroom", "Reads the numbers, argues for an hour and picks one direction."),
        (R2, "down", "The way down", "The choice travels back to every floor, and the next numbers show if it worked."),
    ],
    "A tall cut-away building: busy floors of desks and screens below, a lit boardroom on top, and a signal climbing up one side and down the other.",
    centre=(960, 560),
    lit=(960, 440, 380),
)
def company_decisions(p):
    s = [ground(600, 1320)]
    b, rr, inner = building(640, 640, [110, 110, 110, 130], "flat", tints=["ROOM", "ROOM", "ROOM_COOL", "ROOM_WARM"])
    (x0, f0, w0, _), (x1, f1, _, _), (x2, f2, _, _), (x3, f3, _, _) = rr
    s += [b]
    s += [shelf(x0 + 70 + i * 70, f0, 60, 80, 3, seed=130 + i, lit=0.2) for i in range(3)]
    s += [
        standing(x0 + 300, f0, 1, carry=True),
        crate(x0 + 340, f0, 16),
        standing(x0 + 420, f0, -1, reach=(x0 + 400, f0 - 30)),
    ]
    s += [desk(x1 + 70 + k * 120, f1, 80) + seated(x1 + 100 + k * 120, f1 - 14) for k in range(4)]
    s += [screen(x1 + 80 + k * 120, f1 - 96, 40, 28, "bars" if k % 2 else "line", p) for k in range(4)]
    s += [server_rack(x2 + 70 + i * 56, f2, 44, 90, 5, p, 140 + i) for i in range(3)] + [
        desk(x2 + 270, f2, 80),
        seated(x2 + 300, f2 - 14),
    ]
    s += [stand(x2 + 380, f2, 90, 50, "line", p)]
    s += [desk(x3 + 160, f3, 290), pendant_lamp(960, f3 - 130, 40, 70), screen(x3 + 70, f3 - 110, 70, 46, "bars", p)]
    s += [seated(x3 + 180 + k * 64, f3 - 14, 1 if k < 2 else -1) for k in range(4)] + [
        standing(x3 + 500, f3, -1, reach=(x3 + 470, f3 - 40))
    ]
    s += [lightmask(inner, 0.7)]
    up, dn = x0 + 28, x0 + w0 - 28
    s += [
        rrect(up - 14, f3 - 120, 28, f0 - f3 + 120, 0, T.IN800, 'opacity="0.5"'),
        rrect(dn - 14, f3 - 120, 28, f0 - f3 + 120, 0, T.IN800, 'opacity="0.5"'),
    ]
    s += [
        flow([(up, f0 - 10), (up, f3 - 100)], "info", p, 24, gap=16),
        flow([(dn, f3 - 100), (dn, f0 - 10)], "energy", p, 24, gap=16),
    ]
    return "".join(s), dict(data=(x1 + 200, f1 - 60), board=(960, f3 - 50), down=(dn, f1 - 60))


@scene(
    ["What is a product", "roadmap?"],
    "Now is fixed, next is likely, later is a guess, and vans carry the work between.",
    [
        (L1, "now", "Now", "Being built this month, by people who know exactly what to make."),
        (R1, "next", "Next", "Planned and half framed: likely, but open to change."),
        (R2, "later", "Later", "Sketched in glass. A direction, not a promise."),
    ],
    "A road through three towns: a busy lit one, one half built with scaffolding, and a faint glass outline of the last, with vans carrying crates between.",
    lit=(600, 840, 340),
)
def roadmap(p):
    s = [ground(440, 1500)]
    s += [road(650, BASE - 14, 260), road(1100, BASE - 14, 190)]
    nw, nr, ni = building(460, 200, [120, 100], "gable", tints=["ROOM_WARM", "ROOM"])
    (x0, f0, _, _), (x1, f1, _, _) = nr
    s += [
        nw,
        machine(x0 + 14, f0 - 14, 50, 60),
        standing(x0 + 90, f0 - 14, -1, reach=(x0 + 70, f0 - 44)),
        desk(x0 + 110, f0 - 14, 50),
    ]
    s += [
        desk(x1 + 20, f1, 70),
        seated(x1 + 46, f1 - 14),
        screen(x1 + 110, f1 - 80, 40, 28, "bars", p),
        lightmask(ni, 0.55),
    ]
    s += [house(690, BASE - 14, 70, 50), truck(830, BASE - 14, 0.7)]
    nx, xr, xi = building(920, 200, [110, 100], "flat", tints=["ROOM", "ROOM_DEEP"])
    (x2, f2, _, _), (x3, f3, _, _) = xr
    s += [
        nx,
        crate(x2 + 20, f2, 18),
        crate(x2 + 40, f2, 18),
        standing(x2 + 100, f2, -1, carry=True),
        ladder(x2 + 140, f3 - 100, f2),
    ]
    s += [line((x3 + 20 + i * 40, f3), (x3 + 20 + i * 40, f3 - 100), T.L200, 2) for i in range(4)]
    s += [
        line((x3 + 10, f3 - 50), (x3 + 160, f3 - 50), T.L200, 1.6),
        standing(x3 + 60, f3, 1, reach=(x3 + 80, f3 - 50)),
    ]
    s += [lightmask(xi, 0.6), truck(1190, BASE - 14, 0.7)]
    gx = 1290
    s += [
        rrect(
            gx,
            BASE - 250,
            180,
            250,
            4,
            T.MIST,
            f'fill-opacity="{T.GLASS_OP}" stroke="{T.L200}" stroke-width="1.6" stroke-dasharray="8 6"',
        )
    ]
    s += [line((gx, BASE - 125), (gx + 180, BASE - 125), T.L200, 1.2, 'stroke-dasharray="8 6" opacity="0.7"')]
    s += [
        path(
            P([(gx - 10, BASE - 250), (gx + 90, BASE - 310), (gx + 190, BASE - 250)], False),
            "none",
            f'stroke="{T.L200}" stroke-width="1.6" stroke-dasharray="8 6"',
        )
    ]
    s += [standing(gx + 60, BASE, 1, reach=(gx + 80, BASE - 60))]
    s += [
        flow([(660, BASE - 7), (900, BASE - 7)], "energy", p, 16, gap=16),
        flow([(1110, BASE - 7), (1280, BASE - 7)], "energy", p, 12, gap=16),
    ]
    return "".join(s), dict(now=(x1 + 60, f1 - 50), next=(x3 + 80, f3 - 50), later=(gx + 90, BASE - 160))


# =====================================================================================================
# compose
# =====================================================================================================
WORDS = Path(__file__).resolve().parent / "words"  # translations: words/<language code>.json
_EXTRA = {}  # translated words a drawing itself uses (chart labels), set while a scene is drawn


def languages():
    """Language codes with translated scene words; English is built in."""
    return sorted(p.stem for p in WORDS.glob("*.json"))


@functools.cache
def _translation(lang):
    if lang not in languages():
        raise ValueError(f"no translation '{lang}'; available: en, {', '.join(languages())}")
    return json.loads((WORDS / f"{lang}.json").read_text(encoding="utf-8"))


def say(key, default):
    """A word the drawing prints itself, in the scene's current language."""
    return _EXTRA.get(key, default)


def scene_words(name, lang=None):
    """The scene's registry entry with its words in `lang` (None or 'en' = English). Labels keep their slots and
    anchors; only the text changes, so a translation can never move a label."""
    sc = dict(SCENES[name], credit="Illustrative scene. Places, people and numbers stylised.", extra={})
    if lang in (None, "en"):
        return sc
    tr = _translation(lang)
    w = tr["scenes"][name]
    sc.update(
        title=w["title"],
        answer=w["answer"],
        alt=w["alt"],
        credit=tr["credit"],
        extra=w.get("extra", {}),
        labels=[(slot, key, *w["labels"][key]) for slot, key, _, _ in SCENES[name]["labels"]],
    )
    return sc


def build(name, t=0.0, annotate=True, words=None, lang=None):
    """One scene as a finished SVG, in English or a translated language (`lang`, e.g. 'fa' or 'es').
    words may override 'title' (list of lines), 'answer' and 'labels'."""
    sc = dict(scene_words(name, lang), **(words or {}))
    set_canvas("16:9")
    p = (t % C.LOOP) / C.LOOP
    _EXTRA.clear()
    _EXTRA.update(sc["extra"])
    art, anchors = sc["draw"](p)
    zt = zoomer(sc["zoom"])
    z = sc["zoom"]  # the art is drawn at a 1920 frame and enlarged about the middle of the ground line
    art = f'<g transform="translate({f2(960 * (1 - z))},{f2(ZY * (1 - z))}) scale({z})">{art}</g>'
    body = [background(*zt(sc["centre"]), p=p, avoid=TEXT), art, finish()]
    if annotate:
        body.append(title_block(sc["title"], None, sc["answer"], y=96))
        for (x, y), key, title, txt in sc["labels"]:
            side = "left" if x < 960 else "right"
            body.append(callout(x, y, title, wrap(txt, 30 if side == "left" else 34), zt(anchors[key]), side))
        body.append(credit(sc["credit"]))
    lx, ly, lr = sc["lit"]
    return svg_doc(std_defs(*zt(sc["centre"]), lit=(lx, ly), lit_r=lr), "".join(body), alt=sc["alt"])


def art(name, t=0.0, lang=None):
    """The drawing alone (with its ground), for social cards and slide backgrounds."""
    return build(name, t, annotate=False, lang=lang)


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        for n, sc in SCENES.items():
            print(f"{n:16} {' '.join(sc['title'])}")
        sys.exit()
    names = list(SCENES) if args[0] == "all" else [a for a in args if a in SCENES]
    if not names:
        sys.exit(f"unknown scene; choose from: {', '.join(SCENES)}")
    variant = ([a for a in args if a in ("dark", "light")] or [None])[0]
    tset = ([a for a in args if a in SYS["type_sets"]] or [None])[0]
    color = ([a for a in args if a in colors()] or [None])[0]
    lang = ([a for a in args if a in languages()] or [None])[0]
    set_theme(variant or "dark", color, tset)
    os.makedirs("out/scenes", exist_ok=True)
    for n in names:
        out = f"out/scenes/{n}_{T.color}_{T.variant}" + (f"_{lang}" if lang else "") + ".png"
        print(render(build(n, annotate="clean" not in args, lang=lang), out, scale=1))
