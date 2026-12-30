"""Printed / machined parts. Every part is built in its assembled position."""
from math import atan2, cos, degrees, pi, sin
from build123d import *
from params import *


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0))


def cyl(x, y, r, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def cyl_y(x, z, r, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def cyl_x(y, z, r, x0, x1):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, x1 - x0)


def slab(inset, r, z0, z1):
    return Pos(W / 2, H / 2, z0) * extrude(RectangleRounded(W - 2 * inset, H - 2 * inset, r), z1 - z0)


def pill_x(y, z, length, height, x0, x1):
    """Rounded bar pointing along X, long axis along Y."""
    sk = Circle(height / 2) if length - height < 0.01 else SlotOverall(length, height, rotation=90)
    return Pos(x0, y, z) * Rot(0, 90, 0) * extrude(sk, x1 - x0)


def emboss(sketch, z_top, depth=0.3):
    return Pos(0, 0, z_top - depth) * extrude(sketch, depth + 0.1)


def face_marks():
    """(sketch, colour) painted or inlaid on the face."""
    tri = lambda x, y, up: Pos(x, y) * Triangle(a=1.7, b=1.7, c=1.7, rotation=0 if up else 180)
    black, orange, white = (.04, .04, .045), (.9, .16, .01), (.92, .92, .92)
    return [(Pos(11.6, 93.7) * Text("keymo", 5.4, font="Helvetica Neue"), black),
            (tri(2.9, 76.4, True) + tri(2.9, 78.3, True), white), (tri(2.9, 38.4, False), white),
            (Pos(64.6, 76.0) * RectangleRounded(2.6, 2.6, .3), orange),
            (Pos(59.25, 18.0) * Rectangle(11.2, .3), black)]


def key_marks():
    y = KEYS_Y1 - 6
    return [(Pos(KEY_CX[0], y) * Circle(1.15), (.9, .16, .01)),
            (Pos(KEY_CX[1], y) * Triangle(a=2.5, b=2.5, c=2.5, rotation=-90), (.04, .04, .045)),
            (Pos(KEY_CX[2], y) * Rectangle(2.0, 2.0), (.04, .04, .045))]


def reel_marks():
    c = Pos(*REEL_C)
    line = (Rectangle(REEL_D, .25) - Circle(HUB_D / 2 + .8)) & Circle(REEL_D / 2 - 2)
    grey = (.18, .18, .19)
    return [(c * Rot(0, 0, 45) * line, grey),
            (c * Rot(0, 0, -45) * Pos(-18, 0) * Text("side a", 2.4, font="Helvetica Neue"), grey),
            (c * Rot(0, 0, -45) * Pos(18, 0) * Text("16 bit", 2.4, font="Helvetica Neue"), grey)]


def top_shell():
    s = slab(0, CORNER_R, PLATE, T)
    s = chamfer(s.faces().sort_by(Axis.Z)[-1].edges(), EDGE)
    cavity = slab(WALL, CORNER_R - WALL, PLATE, Z_IN)
    s -= slab(WALL, CORNER_R - WALL, PLATE - 1, Z_IN)
    # corner step for the transport keys: open to two sides, shelf below
    kx, ky = KEYS_X1 + .3, KEYS_Y1 + .3
    s += box(1, kx + WALL, 1, ky, SHELF_Z0, Z_IN + .5)
    s -= box(-1, kx, -1, ky, SHELF_Z1, T + 1)
    for i, x in enumerate(KEY_CX):
        s -= box(x - TONGUE_W / 2 - .3, x + TONGUE_W / 2 + .3, KEYS_Y1 - 4.4, ky, SHELF_Z0 - 1, SHELF_Z1 + 1)
        s -= cyl(KEY_PLUNGE_X[i], KEY_PLUNGE_Y, 2.3, 0, T)
        s -= cyl(x, KEY_LEG_Y, 2.3, 0, T)
    # bosses
    for x, y in SHELL_SCREWS:
        top = SHELF_Z0 + .1 if x < kx and y < ky else Z_IN
        s += cyl(x, y, BOSS_R, PLATE, top)
        if x > W - 10:
            s += box(x, W - 1, y - BOSS_R, y + BOSS_R, PLATE, top) & cavity
        if y < 8 and x > W - 10:
            s += box(x - BOSS_R, x + BOSS_R, 1, y, PLATE, top) & cavity
        s -= cyl(x, y, INSERT_D / 2, PLATE - 1, PLATE + 5)
    for x, y in DECK_SCREWS:
        s += cyl(x, y, 2.4, Z_IN - DECK_TH, Z_IN)
        s -= cyl(x, y, INSERT_D / 2, Z_IN - DECK_TH - 1, Z_IN - DECK_TH + INSERT_DEPTH)
    for x, y in KPCB_POSTS:
        top = SHELF_Z0 if x < kx else Z_IN
        s += cyl(x, y, 2.0, KPCB_TOP, top + .1)
        s -= cyl(x, y, .85, KPCB_TOP - 1, KPCB_TOP + 3.6)
    # reel, plus/minus, level meter, lamp dimple, microphone, status light
    s -= cyl(*REEL_C, REEL_HOLE_D / 2, Z_IN - 1, T + 1)
    (ax, ay), (bx, by) = PM
    ang, dist = degrees(atan2(by - ay, bx - ax)), ((bx - ax) ** 2 + (by - ay) ** 2) ** .5
    s -= Pos((ax + bx) / 2, (ay + by) / 2, T - .7) * Rot(0, 0, ang) * extrude(SlotCenterToCenter(dist, PM_D + 1.8), 2)
    for x, y in PM:
        s -= cyl(x, y, PM_D / 2 + .2, Z_IN - 1, T + 1)
    ym, yl = sum(VU_Y) / 2, VU_Y[1] - VU_Y[0]
    for x in VU_X:
        s -= Pos(x, ym, T - .6) * extrude(SlotOverall(yl, 1.0, rotation=90), 1)
        for i in range(9):
            s -= box(x - .35, x + .35, VU_Y[0] + .9 + i * 2.1, VU_Y[0] + 2.2 + i * 2.1, Z_IN - 1, T)
    s -= Pos(*DIMPLE, T + 5.6) * Rot(90, 0, 0) * Sphere(6.22)
    for x in (22.6, 26.2):
        s -= cyl(x, 94.6, .55, Z_IN - 1, T + 1)
    # screen: black lens set flush in the face, window under it, board pocket in the walls
    lx0, lx1, ly0, ly1, ld = LENS
    s -= Pos((lx0 + lx1) / 2, (ly0 + ly1) / 2, T - ld) * extrude(
        RectangleRounded(lx1 - lx0 + .2, ly1 - ly0 + .2, 1.8), ld + 1)
    s -= Pos(*OLED_ACTIVE, Z_IN - 1) * extrude(RectangleRounded(*OLED_WIN, .8), SKIN + 2)
    ox, oy = OLED_XY
    s -= box(ox - .3, ox + OLED[0] + .15, H - WALL - 1, oy + OLED[1] + .15, Z_IN - 2.8, Z_IN)
    s -= box(W - WALL - 1, ox + OLED[0] + .15, oy - .3, oy + OLED[1] + .15, Z_IN - 2.8, Z_IN)
    s += box(53, 63, oy - 1.3, oy - .2, Z_IN - 2, Z_IN + .1)
    # top edge: USB-C, three jacks, knob, detail groove
    s -= box(MCU_X - FIT, MCU_X + MCU[0] + FIT, H - WALL - 1, MCU_RELIEF_Y, PLATE - 1, MCU_RELIEF_Z)
    s -= Pos(MCU_X + MCU[0] / 2, H, USB_Z) * Rot(90, 0, 0) * extrude(RectangleRounded(*USB_OPEN, 1.6), 2 * WALL, both=True)
    for x in JACKS_X:
        s -= cyl_y(x, JACK_Z, JACK_HOLE / 2, H - 4, H + 1)
    s -= cyl_y(KNOB_X, KNOB_Z, 3.65, H - 4, H + 1)
    s -= Pos(33, H - .4, 11.6) * Rot(-90, 0, 0) * extrude(SlotOverall(23, 1.0), 1)
    s -= cyl_y(OUT_X, OUT_Z, JACK_HOLE / 2, -1, 4)
    # sides
    for y, l, h in SIDE:
        s -= pill_x(y, SIDE_Z, l + .5, h + .5, W - 4, W + 1)
    s -= pill_x(MODE[0], MODE_Z, MODE[1] + .5, MODE[2] + .5, -1, 4)
    for d in (-ROCK_PIN, ROCK_PIN):
        s -= cyl_x(ROCK_Y + d, ROCK_Z, 1.6, -1, 4)
    for d in (-2.6, 2.6):
        s -= cyl_x(ROCK_Y + d, ROCK_Z, 1.1, -1, 4)
    for sk, _ in face_marks():
        s -= emboss(sk, T)
    return s


def jack_cradle(x, z, y_wall, inward):
    """Holds a PJ-320A whose front face sits on y_wall; inward = direction of its body."""
    y = lambda d: y_wall + inward * d
    jz, hw = z - JACK[2] / 2, 3.85
    c = box(x - hw, x + hw, y(.3), y(JACK[1] + 1.8), PLATE, z + 1)
    c -= box(x - JACK[0] / 2 - .15, x + JACK[0] / 2 + .15, y(0), y(JACK[1] + .2), jz, T)
    return c - box(x - 2.6, x + 2.6, y(0), y(JACK[1] + .2), PLATE, T)


def back_plate():
    p = slab(0, CORNER_R, 0, PLATE)
    p = chamfer(p.faces().sort_by(Axis.Z)[0].edges(), EDGE)
    ex, ey = REEL_C
    hx = ENC[0] / 2
    pocket = box(ex - hx - FIT, ex + hx + FIT, ey - hx - FIT, ey + hx + FIT, ENC_Z, ENC_Z + 5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = ex + sx * hx, ey + sy * hx
            p += box(cx - 1.8, cx + 1.8, cy - 1.8, cy + 1.8, PLATE, ENC_Z + 1.2) - pocket
    # controller: ledges inboard of the solder joints, side rail, rear stop
    y1, y0, xr = H - WALL - .3, MCU_Y1 - MCU[1], MCU_X + MCU[0]
    for x in (MCU_X + 3.4, xr - 5.0):
        p += box(x, x + 1.6, y0, y1, PLATE, MCU_Z)
    p += box(MCU_X - FIT - 1.1, MCU_X - FIT, y0 + 7, y0 + 16, PLATE, MCU_Z + 2.2)
    p += box(MCU_X + 4, xr - 4, y0 - FIT - 1.4, y0 - FIT, PLATE, MCU_Z + 2.2)
    for x in JACKS_X:
        p += jack_cradle(x, JACK_Z, H - WALL, -1)
    p += jack_cradle(OUT_X, OUT_Z, WALL, 1)
    # back-stops for the three side switch boards
    p += box(SIDE_PCB_X - 1.5, SIDE_PCB_X - .05, 48.5, 65, PLATE, 12)
    x = WALL + .1 + 1.0 + .05 + SW_H + 1.0
    p += box(x + .05, x + 1.45, MODE[0] - 6, MODE[0] + 6, PLATE, 8.6)
    x = WALL + .35 + SW_H + 1.0
    p += box(x + .05, x + 1.45, 40.5, 74.5, PLATE, 10.8)
    # battery fence
    bx, by = BAT_XY
    p += box(bx - 1.5, bx - .4, by + 6, by + BAT[1] - 6, PLATE, PLATE + 3)
    p += box(bx + BAT[0] + .4, bx + BAT[0] + 1.5, by + 8, by + BAT[1] - 12, PLATE, PLATE + 3)
    for x, y in PLATE_SCREWS:
        p -= cyl(x, y, 1.15, -1, PLATE + 1)
        p -= Pos(x, y, .65) * Cone(2.15, 1.1, 1.3)
    return p


def reel_deck():
    cx, cy = REEL_C
    z0, z1, ear0 = Z_IN - DECK_TH, Z_IN, Z_IN - DECK_TH - 2
    ox, oy = OLED_XY
    inside = slab(WALL + .15, .8, 0, T)
    d = cyl(cx, cy, DECK_D / 2, z0, z1)
    for x, y in DECK_SCREWS:
        v = Vector(cx - x, cy - y).normalized() * 10
        arm = Pos(x + v.X / 2, y + v.Y / 2, ear0) * Rot(0, 0, degrees(atan2(v.Y, v.X))) * extrude(SlotOverall(15, 4.8), 3)
        d += arm - (box(-9, W + 9, 0, H, z0, z1) - cyl(cx, cy, DECK_D / 2 - .5, z0, z1))
    d = d & inside
    d -= box(0, W, 0, KEYS_Y1 + 1.8, z0, z1 + 1)               # key tongues
    d -= box(0, KEYS_X1 + .3 + WALL + .25, 0, KEYS_Y1 + .55, 0, z1 + 1)   # key step wall
    d -= box(ox - .5, W, oy - 1.6, H, z0 - .01, z1 + 1)        # screen board
    d += cyl(cx, cy, 10.0, BRG_TOP - BRG_H - 1, z0)
    d -= cyl(cx, cy, BRG_OD / 2 + .05, BRG_TOP - BRG_H, z1 + 1)
    d -= cyl(cx, cy, 6.4, 0, z1 + 1)
    for x, y in DECK_POSTS:
        d += cyl(x, y, BOSS_R, PLATE, z0 + .1)
        d -= cyl(x, y, INSERT_D / 2, PLATE - 1, PLATE + 5)
    for x, y in DECK_SCREWS:
        d -= cyl(x, y, 1.15, ear0 - 1, z0 + .01)
    return d


def reel():
    cx, cy = REEL_C
    z1 = T + REEL_PROUD
    z0 = z1 - REEL_TH
    r = cyl(cx, cy, REEL_D / 2, z0, z1)
    r = chamfer(r.faces().sort_by(Axis.Z)[-1].edges(), .4)
    r += cyl(cx, cy, 5.75, BRG_TOP, z0)
    r += cyl(cx, cy, BRG_ID / 2 - .03, SHAFT_END, BRG_TOP)
    r -= cyl(cx, cy, MAG_D / 2 + .05, SHAFT_END - 1, SHAFT_END + MAG_H)
    r -= cyl(cx, cy, HUB_D / 2 + .1, z1 - HUB_TH, z1 + 1)
    for sk, _ in reel_marks():
        r -= emboss(sk, z1)
    return r


def hub():
    cx, cy = REEL_C
    z1 = T + REEL_PROUD + .1
    h = cyl(cx, cy, HUB_D / 2, z1 - .1 - HUB_TH, z1)
    h = chamfer(h.faces().sort_by(Axis.Z)[-1].edges(), .2)
    for a in (105, 225, 345):
        h -= Pos(cx + 5.4 * cos(a * pi / 180), cy + 5.4 * sin(a * pi / 180), z1 + .25) * Rot(90, 0, 0) * Sphere(.75)
    return h


def keys():
    outline = slab(0, CORNER_R, 0, T + 5)
    out = []
    for i, x in enumerate(KEY_CX):
        k = box(x - KEY_W / 2, x + KEY_W / 2, 0, KEYS_Y1, KEY_Z0, KEY_Z1) & outline
        k = chamfer(k.faces().sort_by(Axis.Z)[-1].edges(), .45)
        k += box(x - TONGUE_W / 2, x + TONGUE_W / 2, KEYS_Y1 - 4, KEYS_Y1 + 1.4, Z_IN - 1.5, Z_IN - .15)
        k += cyl(KEY_PLUNGE_X[i], KEY_PLUNGE_Y, 2.0, KPCB_TOP + SW_H + .08, KEY_Z0 + .1)
        k += cyl(x, KEY_LEG_Y, 2.0, SHELF_Z0 - .05, KEY_Z0 + .1)
        k -= cyl(x, KEY_LEG_Y, .85, SHELF_Z0 - 1, KEY_Z1 - 1)
        k -= emboss(key_marks()[i][0], KEY_Z1)
        out.append(k)
    return out


def plus_minus():
    out = []
    for i, (x, y) in enumerate(PM):
        z1 = T + .3
        b = cyl(x, y, PM_D / 2, Z_IN - .1, z1)
        b = chamfer(b.faces().sort_by(Axis.Z)[-1].edges(), .3)
        b += cyl(x, y, 3.2, Z_IN - 1.2, Z_IN - .1) + cyl(x, y, 1.5, KPCB_TOP + SW_H + .08, Z_IN - 1.1)
        b -= emboss(Pos(x, y) * Rectangle(2.2, .35), z1)
        if i:
            b -= emboss(Pos(x, y) * Rectangle(.35, 2.2), z1)
        out.append(b)
    return out


def side_buttons():
    xi = W - WALL - .1
    return [pill_x(y, SIDE_Z, l, h, xi - .1, W + 1.0) + pill_x(y, SIDE_Z, l + 1.5, h + 1.4, xi - .92, xi)
            for y, l, h in SIDE]


def mode_button():
    xi = WALL + .1
    y, l, h = MODE
    return pill_x(y, MODE_Z, l, h, -1.0, xi + .1) + pill_x(y, MODE_Z, l + 1.6, h + 1.6, xi, xi + 1)


def rocker():
    x, z0, z1 = ROCK_X, 1.0, T - 1.0
    r = Pos(-5.2, ROCK_Y, z0) * extrude(SlotOverall(ROCK_L, 3.0, rotation=90), z1 - z0)
    r = chamfer(r.faces().filter_by(Axis.Z).edges(), .3)
    r += cyl(x, ROCK_Y, 3.0, z0, z1)
    r -= cyl(x, ROCK_Y, 3.5, ROCK_Z - 3.2, ROCK_Z + 3.2)
    r -= cyl(x, ROCK_Y, 1.05, 0, T)                            # 2 mm steel pin, 16 long
    for d in (-ROCK_PIN, ROCK_PIN):
        r += cyl_x(ROCK_Y + d, ROCK_Z, 1.25, -4.2, WALL + .3)
    return r


def rocker_mount():
    z0, z1 = ROCK_Z - 3, ROCK_Z + 3
    m = cyl(ROCK_X, ROCK_Y, 2.9, z0, z1) + box(ROCK_X, 0, ROCK_Y - 2.9, ROCK_Y + 2.9, z0, z1)
    m += box(-1.0, 0, ROCK_Y - 4.6, ROCK_Y + 4.6, z0, z1)
    m -= cyl(ROCK_X, ROCK_Y, 1.0, 0, T)
    for d in (-2.6, 2.6):
        m -= cyl_x(ROCK_Y + d, ROCK_Z, .85, -3.2, 1)
    return m


def knob():
    y0 = H + .3
    k = cyl_y(KNOB_X, KNOB_Z, KNOB_D / 2, y0, y0 + 3.2)
    tab = cyl_y(KNOB_X, KNOB_Z, KNOB_D / 2, y0 + 3.1, y0 + 6.6) & box(KNOB_X - 1.2, KNOB_X + 1.2, y0, y0 + 9, 0, T)
    k += tab
    return k - cyl_y(KNOB_X, KNOB_Z, 3.7, y0 - 1, H + 3.2) - cyl_y(KNOB_X, KNOB_Z, 3.05, H, H + 4.6) \
        + (box(KNOB_X - 3, KNOB_X + 3, H + 3.2, H + 4.7, KNOB_Z - 3.2, KNOB_Z - 1.55) & cyl_y(KNOB_X, KNOB_Z, 3.2, H, H + 9))


def back_pad():
    return Pos(37, H / 2, -.8) * extrude(RectangleRounded(58, H - 4, 2), .8)


def marks():
    """Paint / inlay volumes sitting in the engravings: [(solid, colour)]."""
    out = []
    for group, z in ((face_marks(), T), (key_marks(), KEY_Z1), (reel_marks(), T + REEL_PROUD)):
        for sk, c in group:
            out += [(s, c) for s in (Pos(0, 0, z - .29) * extrude(sk, .24)).solids()]
    return out


def printed():
    k, pm, sb = keys(), plus_minus(), side_buttons()
    return {"top_shell": top_shell(), "back_plate": back_plate(), "reel_deck": reel_deck(), "reel": reel(),
            "hub": hub(), "key_rec": k[0], "key_play": k[1], "key_stop": k[2], "btn_minus": pm[0], "btn_plus": pm[1],
            "btn_memo": sb[0], "btn_user_1": sb[1], "btn_user_2": sb[2], "btn_mode": mode_button(),
            "rocker": rocker(), "rocker_mount": rocker_mount(), "knob": knob(),
            "back_pad": back_pad()}
