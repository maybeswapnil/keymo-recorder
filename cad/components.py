"""Bought parts at real geometry, placed in the assembly.

real_parts() -> {name: [(solid, (r, g, b)), ...]}
"""
from functools import lru_cache
from pathlib import Path
from build123d import *
from params import *
from parts import box, cyl, cyl_x, cyl_y, marks

VENDOR = Path(__file__).resolve().parent / "vendor"
GOLD, STEEL, BRASS = (.80, .60, .20), (.62, .62, .64), (.72, .52, .18)
BLACK, PCB_BLUE, PCB_BLACK, PERF = (.02, .02, .022), (.02, .10, .30), (.03, .03, .04), (.55, .36, .12)


@lru_cache
def load(name):
    """Vendor STEP as [(solid, colour or None)], colours inherited down the tree."""
    out = []

    def walk(s, col, loc):
        col = s.color or col
        if s.children:
            for c in s.children:
                walk(c, col, loc * s.location)
        else:
            out.extend((loc * x, x.color or col) for x in s.solids())
    root = import_step(str(VENDOR / f"{name}.step"))
    walk(root, None, Location())
    want, got = root.bounding_box(), Compound(children=[Solid(x.wrapped) for x, _ in out]).bounding_box()
    if (want.min - got.min).length + (want.max - got.max).length > 0.05:
        raise ValueError(f"{name}: placement lost on import")
    return [(s, tuple(c)[:3] if c else None) for s, c in out]


def size(s):
    return s.bounding_box().size


def place(loc, items):
    return [(loc * s, c) for s, c in items]


def promicro():
    # bare board: header strips and pins removed, wires solder straight to it
    def colour(s):
        z = size(s)
        return PCB_BLACK if z.Y > 30 else BLACK if z.X > 11 and z.Y > 11 else STEEL
    keep = [(s, colour(s)) for s, c in load("promicro")
            if not (size(s).Y > 30 and size(s).X < 3) and size(s).Z < 5
            and not (s.bounding_box().min.Y > 9.8 and abs(s.bounding_box().center().X) < 5)]   # micro-USB end
    usb = Pos(0, 16.51 + USB_C_OVERHANG - 3.68, 0) * Rot(0, 0, 180)
    keep += [(usb * s, STEEL) for s, _ in load("usb_c")]
    return place(Pos(MCU_X + 9, MCU_Y1 - 16.51, MCU_Z + 1.6), keep)


def xiao(camera=False):
    items = []
    for s, c in load("xiao_sense"):
        b = s.bounding_box()
        is_cam = b.max.Y > 8.0
        if camera or not is_cam:
            items.append((s, c or PCB_BLACK))
    pl = Plane(origin=(MCU_X + 9 + 6.11, H - XIAO_OVERHANG - 12.28, MCU_Z + XIAO_SHIM + 0.25), x_dir=(0, 1, 0), z_dir=(1, 0, 0))
    return place(pl.location, items)


def usb_plugs():
    """Largest allowed USB-C plug body, seated in each board's socket. Clash check only."""
    y = H + 0.05                         # body stays outside the flush socket
    zs = {"plug_pro_micro": MCU_Z + 1.6 + 1.73, "plug_xiao": MCU_Z + XIAO_SHIM + 0.25 + 2.11}
    return {n: [(box(MCU_X + 9 - USB_C_PLUG[0] / 2, MCU_X + 9 + USB_C_PLUG[0] / 2, y, y + 20,
                     z - USB_C_PLUG[1] / 2, z + USB_C_PLUG[1] / 2), STEEL)] for n, z in zs.items()}


def oled():
    items = []
    for s, _ in load("oled_hdr"):
        z = size(s)
        col = (PCB_BLUE if z.Y > 35 else BLACK if z.Y > 25 else BLACK if z.X > 9 else GOLD)
        items.append((s, col))
    loc = Pos(OLED_XY[0] + 1.4, OLED_XY[1] + OLED[1] / 2, Z_IN - 2.5) * Rot(0, 0, -90)
    return place(loc, items)


def jack(x, z, y_wall, turn):
    trim = Pos(0, 3, 10 - 1.5) * Box(20, 30, 20)              # legs cut to 1.5 mm
    items = [(t, BLACK if s.volume > 100 else GOLD) for s, _ in load("pj320a") for t in (s & trim).solids()]
    return place(Pos(x, y_wall, z - 2.5) * Rot(0, 0, turn) * Pos(0, -8.5, 0), items)


def switch(loc):
    return [(loc * s, (.60, .60, .58)) for s, _ in load("kmr2")]


def ec11():
    x, z, yw = KNOB_X, KNOB_Z, H - WALL
    body = box(x - 6, x + 6, yw - 6.5, yw, z - 6, z + 6)
    bush = cyl_y(x, z, 3.45, yw, yw + 5)
    shaft = cyl_y(x, z, 3.0, yw + 5, yw + 6.5) - box(x - 4, x + 4, yw, yw + 9, z - 4, z - 1.5)
    return [(body, (.25, .45, .30)), (bush, STEEL), (shaft, STEEL)]


def encoder():
    cx, cy = REEL_C
    top = ENC_Z + ENC[2]
    b = box(cx - ENC[0] / 2, cx + ENC[0] / 2, cy - ENC[1] / 2, cy + ENC[1] / 2, ENC_Z, top)
    for sx in (-1, 1):
        for sy in (-1, 1):
            b -= cyl(cx + sx * 8, cy + sy * 8, 1.85, 0, T)
    items = [(b, PCB_BLACK)]
    items += [(Pos(cx, cy, top) * s, BLACK if s.volume > 15 else STEEL) for s, _ in load("soic8")]
    for dx, dy in ((-5, 4), (5, 4), (5, -4)):
        items += [(Pos(cx + dx, cy + dy, top) * Rot(0, 0, 90) * s, (.55, .42, .28)) for s, _ in load("c0603")]
    return items


def bearing():
    cx, cy = REEL_C
    z0, z1, ri, ro = BRG_TOP - BRG_H, BRG_TOP, BRG_ID / 2, BRG_OD / 2
    rm = (ri + ro) / 2
    race = Pos(cx, cy, (z0 + z1) / 2) * Torus(rm, 0.82)
    inner = cyl(cx, cy, rm - .45, z0, z1) - cyl(cx, cy, ri, 0, T) - race
    outer = cyl(cx, cy, ro, z0, z1) - cyl(cx, cy, rm + .45, 0, T) - race
    items = [(s, STEEL) for p in (inner, outer) for s in p.solids()]
    for i in range(12):
        items.append((Pos(cx, cy, (z0 + z1) / 2) * Rot(0, 0, i * 30) * Pos(rm, 0, 0) * Sphere(.8), (.8, .8, .82)))
    for z in (z0 + .05, z1 - .25):
        items.append((cyl(cx, cy, rm + .4, z, z + .2) - cyl(cx, cy, rm - .4, 0, T), (.45, .45, .47)))
    return items


def battery():
    x, y = BAT_XY
    p = box(x, x + BAT[0] - 3, y, y + BAT[1], PLATE, PLATE + BAT[2])
    p = fillet(p.edges().filter_by(Axis.X), 1.6)
    tape = box(x + BAT[0] - 3, x + BAT[0], y + 1, y + BAT[1] - 1, PLATE + .5, PLATE + BAT[2] - .5)
    items = [(p, (.66, .67, .70)), (tape, (.80, .55, .08))]
    for dy, col in ((19, (.7, .02, .02)), (22, BLACK)):       # lead stubs
        items.append((Pos(x + BAT[0] + 1.9, y + dy, PLATE + 3.8) * Rot(0, 90, 0) * Cylinder(.6, 3.8), col))
    return items


def key_board():
    b = box(7.7, 65.8, 2.6, 23.4, KPCB_TOP - KPCB_TH, KPCB_TOP) + box(52.3, 65.8, 23, 37.4, KPCB_TOP - KPCB_TH, KPCB_TOP)
    for x, y in SHELL_SCREWS:
        b -= cyl(x, y, BOSS_R + .4, 0, T)
    b -= box(63.5, W, 23.5, 29.5, 0, T) + box(61.7, W, 0, 7.6, 0, T)
    for x, y in KPCB_POSTS:
        b -= cyl(x, y, 1.1, 0, T)
    return [(b, PCB_BLACK)]


def lens():
    x0, x1, y0, y1, d = LENS
    return [(Pos((x0 + x1) / 2, (y0 + y1) / 2, T - d) * extrude(RectangleRounded(x1 - x0, y1 - y0, 1.7), d), (.004, .004, .005))]


def insert(x, y, z0):
    return cyl(x, y, INSERT_D / 2, z0, z0 + 3.0) - cyl(x, y, 1.0, 0, T)


def csk_screw(x, y, length=6.0):
    return Pos(x, y, .6) * Cone(1.9, 1.0, 1.2) + cyl(x, y, .98, 1.1, length)


def wafer_screw(x, y, z_seat, length):
    return cyl(x, y, 1.9, z_seat - .8, z_seat) + cyl(x, y, .98, z_seat - .1, z_seat + length)


def real_parts():
    cx, cy = REEL_C
    c = {"pro_micro": promicro(), "oled_ssd1306": oled(), "screen_lens": lens(), "encoder_as5600": encoder(),
         "bearing_6700zz": bearing(), "battery_503040": battery(), "key_board": key_board(), "knob_encoder_ec11": ec11(),
         "magnet_6x2.5": [(cyl(cx, cy, MAG_D / 2, SHAFT_END, SHAFT_END + MAG_H), (.75, .75, .78))]}
    for i, x in enumerate(JACKS_X):
        c[f"jack_{i + 1}"] = jack(x, JACK_Z, H - WALL, 0)
    c["jack_out"] = jack(OUT_X, OUT_Z, WALL, 180)
    top = [(x, KEY_PLUNGE_Y) for x in KEY_PLUNGE_X] + PM
    c["switches_face"] = [i for x, y in top for i in switch(Pos(x, y, KPCB_TOP))]
    # side boards: switch height points out through the wall
    xs = SIDE_PCB_X + 1.0
    c["side_board_right"] = [(box(SIDE_PCB_X, xs, 47, 77, 7.2, 12.0), PCB_BLACK)] + [
        i for y, _, _ in SIDE for i in switch(Pos(xs, y, SIDE_Z) * Rot(0, 90, 0) * Rot(0, 0, 90))]
    xm = WALL + .1 + 1.05 + SW_H
    c["side_board_mode"] = [(box(xm, xm + 1, 7.5, 20.5, 4.2, 9.4), PCB_BLACK)] + switch(
        Pos(xm, MODE[0], MODE_Z) * Rot(0, -90, 0) * Rot(0, 0, 90))
    xr = WALL + .35 + SW_H
    c["side_board_rocker"] = [(box(xr, xr + 1, 39.8, 75, 6.5, 11.5), PCB_BLACK)] + [
        i for d in (-ROCK_PIN, ROCK_PIN) for i in switch(Pos(xr, ROCK_Y + d, ROCK_Z) * Rot(0, -90, 0) * Rot(0, 0, 90))]
    c["inserts_m2"] = [(insert(x, y, PLATE), BRASS) for x, y in PLATE_SCREWS] + [
        (insert(x, y, Z_IN - DECK_TH), BRASS) for x, y in DECK_SCREWS]
    c["screws_back_m2x6"] = [(csk_screw(x, y), STEEL) for x, y in PLATE_SCREWS]
    c["screws_deck_m2x5"] = [(wafer_screw(x, y, Z_IN - DECK_TH - 2, 5), STEEL) for x, y in DECK_SCREWS]
    c["screws_board_m2x5"] = [(wafer_screw(x, y, KPCB_TOP - KPCB_TH, 4.8), STEEL) for x, y in KPCB_POSTS]
    c["screws_keys_m2x4"] = [(wafer_screw(x, KEY_LEG_Y, SHELF_Z0 - .35, 4), STEEL) for x in KEY_CX] + [
        (cyl(x, KEY_LEG_Y, 3, SHELF_Z0 - .35, SHELF_Z0 - .05) - cyl(x, KEY_LEG_Y, 1.1, 0, T), STEEL) for x in KEY_CX]
    c["screws_rocker_m2x5"] = [(cyl_x(ROCK_Y + d, ROCK_Z, 1.9, 2, 2.8) + cyl_x(ROCK_Y + d, ROCK_Z, .98, -3, 2.1), STEEL)
                              for d in (-2.6, 2.6)]
    c["rocker_pin_2x16"] = [(cyl(ROCK_X, ROCK_Y, .98, 1, 17), STEEL)]
    c["paint"] = marks()
    return c
