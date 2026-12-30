"""All dimensions in mm. Origin = bottom-left-back corner; +Z points out of the face.

Face layout is scaled from photos of the TP-7 (68 x 96 x 16). MEASURE = typical size
for the part: check yours with calipers before printing the full shell.
"""
# ---- body
W, H, T = 68.0, 100.0, 18.0
WALL, SKIN, PLATE = 2.0, 2.5, 2.0
CORNER_R, EDGE = 3.0, 0.5
FIT = 0.25
Z_IN = T - SKIN                         # underside of the face

# ---- reel, bearing 6700ZZ (10x15x4), diametric magnet 6x2.5
REEL_C = (34.0, 57.4)
REEL_D, REEL_HOLE_D, REEL_TH, REEL_PROUD = 62.2, 63.0, 2.5, 0.4
HUB_D, HUB_TH = 16.2, 0.9               # polished centre disc
DECK_D, DECK_TH = 64.0, 2.5
BRG_ID, BRG_OD, BRG_H, BRG_TOP = 10.0, 15.0, 4.0, 14.0
SHAFT_END, MAG_D, MAG_H = 9.2, 6.0, 2.5
ENC, ENC_Z = (23.0, 23.0, 1.6), 4.9     # AS5600 board                    MEASURE

# ---- OLED 0.91" SSD1306 128x32 board, pins on the left                  MEASURE
OLED = (37.95, 12.05, 2.5)
OLED_XY = (28.25, H - WALL + 0.85 - 12.05)
OLED_ACTIVE = (OLED_XY[0] + 19.29, OLED_XY[1] + 6.025 + 0.86)   # centre, from panel datasheet
OLED_WIN = (24.0, 6.6)
LENS = (OLED_ACTIVE[0] - 12.2, W - 2.8, OLED_ACTIVE[1] - 3.7, OLED_ACTIVE[1] + 3.7, 1.0)  # x0 x1 y0 y1 depth

# ---- Pro Micro, USB-C version (also takes a Seeed XIAO ESP32S3)         MEASURE
MCU = (18.0, 33.0, 1.6)
MCU_X, MCU_Z = 47.6, 3.5
USB_C_OVERHANG = 1.3                    # socket past the board edge      MEASURE
MCU_Y1 = H - USB_C_OVERHANG             # socket ends flush with the case
USB_OPEN, USB_Z = (9.5, 3.8), MCU_Z + 1.6 + 1.7
MCU_RELIEF_Y, MCU_RELIEF_Z = MCU_Y1 + 0.25, 6.2
XIAO_SHIM, XIAO_OVERHANG = 0.5, 1.53
USB_C_PLUG = (12.35, 6.5)

# ---- jacks PJ-320A: three on top, headphone out at the bottom           MEASURE
JACK, JACK_HOLE = (6.0, 12.55, 5.0), 5.4
JACKS_X, JACK_Z = (22.6, 33.0, 43.4), 6.8
OUT_X, OUT_Z = 57.9, 6.1

# ---- top knob on an EC11 encoder
KNOB_X, KNOB_Z, KNOB_D = 9.5, 8.5, 11.0

# ---- LiPo 503040
BAT, BAT_XY = (40.0, 30.0, 5.0), (12.5, 10.0)

# ---- switches: every button uses a KMR2-style 4.2 x 2.8 x 1.9 mm SMD tact
SW_H = 1.9
KPCB_TOP, KPCB_TH = 10.4, 1.6
KPCB_POSTS = [(16.8, 19.5), (33.7, 19.5), (33.7, 5.5), (54.0, 20.0)]

# ---- transport keys: run off the bottom-left corner
KEYS_X1, KEYS_Y1, KEY_GAP = 50.5, 23.7, 0.45
SHELF_Z0, SHELF_Z1 = 12.6, 14.6
KEY_Z0, KEY_Z1 = 15.2, T + 0.2
KEY_W = (KEYS_X1 - 2 * KEY_GAP) / 3
KEY_CX = [KEY_W / 2 + i * (KEY_W + KEY_GAP) for i in range(3)]
KEY_PLUNGE_X, KEY_PLUNGE_Y, KEY_LEG_Y = [10.6, KEY_CX[1], KEY_CX[2]], 12.5, 5.0
TONGUE_W = 9.0

# ---- plus / minus, level meter, record lamp dimple
PM = [(56.0, 28.8), (62.2, 34.7)]
PM_D = 5.2
VU_X, VU_Y = (57.2, 61.3), (4.1, 23.4)
DIMPLE = (8.0, 30.0)

# ---- right side: memo plus two user buttons (y, length, height)
SIDE_Z = 9.6
SIDE = [(70.6, 11.5, 4.8), (58.6, 5.0, 5.0), (50.0, 5.0, 5.0)]
SIDE_PCB_X = W - WALL - 0.1 - 0.95 - SW_H - 1.0
# ---- left side: mode button and rocker
MODE = (14.0, 14.0, 3.6)                # y, length, height
MODE_Z = 6.8
ROCK_Y, ROCK_L, ROCK_Z, ROCK_X = REEL_C[1], 50.8, 9.0, -3.7
ROCK_PIN = 15.0                         # switch plunger distance from the pivot

# ---- fasteners: M2 heat-set inserts (3.2 mm hole)
INSERT_D, INSERT_DEPTH, BOSS_R = 3.2, 3.5, 2.6
SHELL_SCREWS = [(16.8, 5.5), (64.6, 4.6), (64.6, 26.5)]      # plate into shell
DECK_POSTS = [(57.0, 50.0), (14.0, 68.0), (34.0, 75.5)]      # plate into reel deck
PLATE_SCREWS = SHELL_SCREWS + DECK_POSTS
DECK_SCREWS = [(5.5, 33.0), (49.8, 26.3), (63.9, 40.2), (5.3, 80.5)]
