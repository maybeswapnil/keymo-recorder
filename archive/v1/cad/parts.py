"""Solid models. Every part is built in its assembled position."""
from math import atan2, degrees

from build123d import *
from params import *


def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cyl(x, y, r, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def slab(inset, r, z0, z1):
    return Pos(W / 2, H / 2, z0) * extrude(RectangleRounded(W - 2 * inset, H - 2 * inset, r), z1 - z0)


def engrave(sketch, z_top, depth=0.4):
    return Pos(0, 0, z_top - depth) * extrude(sketch, depth + 0.1)


def top_shell():
    s = slab(0, CORNER_R, PLATE, T)
    s = chamfer(s.faces().sort_by(Axis.Z)[-1].edges(), EDGE)
    s -= slab(WALL, CORNER_R - WALL, PLATE - 1, Z_IN)
    cavity = slab(WALL, CORNER_R - WALL, PLATE, Z_IN)
    bosses = [cyl(x, y, BOSS_R, PLATE, Z_IN) for x, y in PLATE_SCREWS]
    bosses += [cyl(x, y, 2.5, Z_IN - DECK_TH, Z_IN) for x, y in DECK_SCREWS]
    bosses += [cyl(x, y, 2.2, KPCB_TOP, Z_IN) for x, y in KPCB_POSTS]
    # bosses next to a wall are webbed into it, so no thin slots are left
    for x, y in PLATE_SCREWS:
        if x < 10 or x > W - 10:
            x0, x1 = (1, x) if x < 10 else (x, W - 1)
            bosses.append(box(x0, x1, y - BOSS_R, y + BOSS_R, PLATE, Z_IN))
        if y > H - 10:
            bosses.append(box(x - BOSS_R, x + BOSS_R, y, H - 1, PLATE, Z_IN))
    ox, oy = OLED_XY
    c, r = 0.2, 1.0
    rib = box(ox - c - r, ox + 8, oy - c - r, oy - c, Z_IN - 2, Z_IN)
    rib += box(ox + OLED[0] - 5, ox + OLED[0] + c, oy - c - r, oy - c, Z_IN - 2, Z_IN)
    for b in bosses:
        s += b & cavity if not isinstance(b, Cylinder) else b
    s += rib
    for x, y in PLATE_SCREWS:
        s -= cyl(x, y, INSERT_D / 2, PLATE - 1, PLATE + 5)
    for x, y in DECK_SCREWS:
        s -= cyl(x, y, INSERT_D / 2, Z_IN - DECK_TH - 1, Z_IN - DECK_TH + INSERT_DEPTH)
    for x, y in KPCB_POSTS:
        s -= cyl(x, y, 0.85, KPCB_TOP - 1, KPCB_TOP + 5)      # M2 self-tapping
    s -= cyl(*REEL_C, REEL_HOLE_D / 2, Z_IN - 1, T + 1)
    s -= box(KEY_X0, KEY_X1, KEY_Y0, KEY_Y1, Z_IN - 1, T + 1)
    wx, wy = ox + OLED[0] / 2 + OLED_WIN_DX, oy + OLED[1] / 2 + OLED_WIN_DY
    s -= Pos(wx, wy, Z_IN - 1) * extrude(RectangleRounded(*OLED_WIN, 1.0), SKIN + 2)
    s -= Pos(wx, wy, T - 0.8) * extrude(RectangleRounded(OLED_WIN[0] + 1.6, OLED_WIN[1] + 1.6, 1.6), 1)
    for dx in (58.0, 62.0):                                    # level-meter LED slots
        s -= Pos(dx, 13.0, Z_IN - 1) * extrude(SlotOverall(12, 1.2, rotation=90), SKIN + 2)
    s -= cyl(8.0, 87.0, 0.6, Z_IN - 1, T + 1)                  # microphone
    s -= box(MCU_X - 0.25, MCU_X + MCU[0] + 0.25, H - WALL - 1, MCU_RELIEF_Y, PLATE - 1, MCU_RELIEF_Z)
    s -= Pos(MCU_X + MCU[0] / 2, H, USB_Z) * Rot(90, 0, 0) * extrude(
        RectangleRounded(*USB_OPEN, 1.6), 2 * WALL, both=True)
    s -= Pos(JACK_X, H, JACK_Z) * Rot(90, 0, 0) * Cylinder(JACK_HOLE / 2, 4 * WALL)
    s -= Pos(W, MEMO_Y, MEMO_Z) * Rot(0, 90, 0) * extrude(
        RectangleRounded(MEMO[1], MEMO[0], 2.0), 2 * WALL, both=True)
    s -= engrave(Pos(14.5, 91.0) * Text("keymo", 5.5, font="Helvetica"), T)
    return s


def back_plate():
    p = slab(0, CORNER_R, 0, PLATE)
    p = chamfer(p.faces().sort_by(Axis.Z)[0].edges(), EDGE)
    for x, y in KPCB_PILLARS:
        p += cyl(x, y, 1.6, PLATE, KPCB_TOP - KPCB_TH)
    # encoder board: four corner posts with a locating lip
    ex, ey = REEL_C
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = ex + sx * ENC[0] / 2, ey + sy * ENC[1] / 2
            post = box(cx - 2, cx + 2, cy - 2, cy + 2, PLATE, ENC_Z + 1.2)
            p += post - box(ex - ENC[0] / 2 - FIT, ex + ENC[0] / 2 + FIT,
                            ey - ENC[1] / 2 - FIT, ey + ENC[1] / 2 + FIT, ENC_Z, ENC_Z + 5)
    # controller cradle: two ledges plus a side rail and a rear stop
    y1 = H - WALL - 0.3
    y0 = MCU_Y1 - MCU[1]
    xr = MCU_X + MCU[0]
    for x in (MCU_X + 3.4, xr - 5.0):                          # inboard of the solder joints
        p += box(x, x + 1.6, y0, y1, PLATE, MCU_Z)
    p += box(xr + FIT, xr + FIT + 1.2, y0 + 5, y1 - 8, PLATE, MCU_Z + 2.2)
    p += box(MCU_X + 4, xr - 4, y0 - FIT - 1.4, y0 - FIT, PLATE, MCU_Z + 2.2)
    # jack cradle
    jx, jy1 = JACK_X, H - WALL
    jy0 = jy1 - JACK[1]
    jz = JACK_Z - JACK[2] / 2
    p += box(jx - 4.6, jx + 4.6, jy0 - 1.8, jy1 - 0.3, PLATE, jz)
    for sx in (-1, 1):
        a, b = jx + sx * (JACK[0] / 2 + 0.15), jx + sx * 4.6
        p += box(min(a, b), max(a, b), jy0 - 1.8, jy1 - 0.3, jz, JACK_Z + 1)
    p += box(jx - 1.5, jx + 1.5, jy0 - 1.8, jy0 - 0.2, jz, JACK_Z + 1)
    p -= box(jx - 2.6, jx + 2.6, jy0 - 0.2, H, PLATE, jz + 0.01)          # room for solder legs
    # memo switch backstop with side cheeks
    x_back = W - WALL - 0.2 - 1.2 - TACT_H
    p += box(x_back - 2, x_back, MEMO_Y - 2.5, MEMO_Y + 2.5, PLATE, MEMO_Z + 3)   # legs pass either side
    p += box(x_back - 2, x_back + 3, MEMO_Y - 5.4, MEMO_Y + 5.4, PLATE, MEMO_Z - 3.1)
    for sy in (-1, 1):
        a, b = MEMO_Y + sy * 4.0, MEMO_Y + sy * 5.4
        p += box(x_back - 2, x_back + 3, min(a, b), max(a, b), PLATE, MEMO_Z + 2)
    # battery fence corners
    bx, by = BAT_XY
    p += box(bx - 1.6, bx - 0.4, by + 6, by + BAT[1] - 6, PLATE, PLATE + 3)
    p += box(bx + BAT[0] + 0.4, bx + BAT[0] + 1.6, by + 6, by + BAT[1] - 6, PLATE, PLATE + 3)
    for x, y in PLATE_SCREWS:
        p -= cyl(x, y, 1.15, -1, PLATE + 1)
        p -= Pos(x, y, 0.65) * Cone(2.15, 1.1, 1.3)             # M2 countersunk head
    return p


def reel_deck():
    cx, cy = REEL_C
    z0, z1 = Z_IN - DECK_TH, Z_IN
    d = cyl(cx, cy, DECK_D / 2, z0, z1)
    ear0 = z0 - 2.0
    ox, oy = OLED_XY
    for x, y in DECK_SCREWS:
        v = Vector(cx - x, cy - y).normalized() * 10
        arm = Pos(x + v.X / 2, y + v.Y / 2, ear0) * Rot(0, 0, degrees(atan2(v.Y, v.X))) \
            * extrude(SlotOverall(15.0, 5.0), 3.0)
        # 2 mm ear outside the disc; keyed into the disc where they overlap
        d += arm - (box(0, W, 0, H, z0, z1) - cyl(cx, cy, DECK_D / 2 - 0.5, z0, z1))
    # keep the disc clear of the bosses, screen and key flanges
    d -= box(0, W, 0, KEY_Y1 + KEY_FLANGE + 0.5, ear0 - 1, z1 + 1)
    d -= box(ox - 1.4, ox + OLED[0] + 1.4, oy - 1.4, H, z0 - 0.01, z1 + 1)
    d += cyl(cx, cy, 10.0, BRG_TOP - BRG_H - 1.0, z0)
    d -= cyl(cx, cy, BRG_OD / 2 + 0.05, BRG_TOP - BRG_H, z1 + 1)
    d -= cyl(cx, cy, 6.4, 0, z1 + 1)
    for x, y in DECK_SCREWS:
        d -= cyl(x, y, 1.15, ear0 - 1, z0 + 0.01)
    return d


def reel():
    cx, cy = REEL_C
    z1 = T + REEL_PROUD
    z0 = z1 - REEL_TH
    r = cyl(cx, cy, REEL_D / 2, z0, z1)
    r = chamfer(r.faces().sort_by(Axis.Z)[-1].edges(), 0.5)
    r += cyl(cx, cy, 5.75, BRG_TOP, z0)                        # shoulder on inner race
    r += cyl(cx, cy, BRG_ID / 2 - 0.03, SHAFT_END, BRG_TOP)
    r -= cyl(cx, cy, MAG_D / 2 + 0.05, SHAFT_END - 1, SHAFT_END + MAG_H)
    ring = Circle(7.6) - Circle(7.2)
    line = (Rectangle(REEL_D + 2, 0.4) - Circle(7.4)) & Circle(REEL_D / 2 - 2)
    marks = [Pos(cx, cy) * ring, Pos(cx, cy) * Rot(0, 0, 45) * line]
    for m in marks:
        r -= engrave(m, z1, 0.3)
    for a in (100, 220, 340):
        r -= Pos(cx, cy, z1) * Rot(0, 0, a) * Pos(5, 0, 0) * Cylinder(0.6, 1.2)
    r -= Pos(cx, cy, z1) * Rot(0, 0, 135) * Pos(19, 0, 16.6) * Rot(90, 0, 0) * Sphere(17.6)  # finger dimple
    return r


def keys():
    span = KEY_X1 - KEY_X0 - 2 * KEY_CLR - 2 * KEY_GAP
    w = span / 3
    icons = [Circle(1.5), Triangle(a=3.2, b=3.2, c=3.2, rotation=-90), Rectangle(2.6, 2.6)]
    out = []
    for i, icon in enumerate(icons):
        x0 = KEY_X0 + KEY_CLR + i * (w + KEY_GAP)
        y0, y1 = KEY_Y0 + KEY_CLR, KEY_Y1 - KEY_CLR
        z0, z1 = Z_IN - KEY_FLANGE_TH, T + KEY_PROUD
        k = box(x0, x0 + w, y0, y1, z0, z1)
        k = chamfer(k.faces().sort_by(Axis.Z)[-1].edges(), 0.4)
        # flanges front and back only, so neighbouring keys keep a hairline gap
        k += box(x0, x0 + w, KEY_Y0 - KEY_FLANGE, KEY_Y1 + KEY_FLANGE, z0, Z_IN)
        k -= engrave(Pos(x0 + w / 2, y1 - 4) * icon, z1)
        out.append(k)
    return out


def memo_button():
    x_in = W - WALL - 0.2
    face = Pos(x_in - 0.01, MEMO_Y, MEMO_Z) * Rot(0, 90, 0)
    b = face * extrude(RectangleRounded(MEMO[1] - 2 * FIT, MEMO[0] - 2 * FIT, 1.75), WALL + 1.2)
    b += box(x_in - 1.2, x_in, MEMO_Y - MEMO[0] / 2 - 1, MEMO_Y + MEMO[0] / 2 + 1,
             MEMO_Z - MEMO[1] / 2 - 1, MEMO_Z + MEMO[1] / 2 + 1)
    return b


def printed():
    k = keys()
    return {"top_shell": top_shell(), "back_plate": back_plate(), "reel_deck": reel_deck(),
            "reel": reel(), "key_rec": k[0], "key_play": k[1], "key_stop": k[2], "memo_button": memo_button()}
