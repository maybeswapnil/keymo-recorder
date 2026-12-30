"""All dimensions in mm. Origin = bottom-left-back corner; +Z points out of the face.

Values marked MEASURE are typical for the part, not taken from your actual part:
check them with calipers before printing the full shell.
"""
# ---- body
W, H, T = 70.0, 98.0, 18.0
WALL, SKIN, PLATE = 2.0, 2.5, 2.0
CORNER_R, EDGE = 4.0, 0.6
FIT = 0.25                      # general sliding clearance per side (PLA)
Z_IN = T - SKIN                 # underside of the face

# ---- reel, bearing 6700ZZ (10x15x4), diametric magnet 6x2.5
REEL_C = (35.0, 53.5)
REEL_D, REEL_HOLE_D, REEL_TH, REEL_PROUD = 56.0, 57.0, 2.5, 0.5
DECK_D, DECK_TH = 61.0, 2.5
BRG_ID, BRG_OD, BRG_H = 10.0, 15.0, 4.0
BRG_TOP = 14.0
SHAFT_END = 9.2
MAG_D, MAG_H = 6.0, 2.5

# ---- AS5600 board, chip centred on the reel axis          MEASURE
ENC = (23.0, 23.0, 1.6)
ENC_Z = 4.9

# ---- OLED 0.91" SSD1306 128x32 board, pins on the left     MEASURE
OLED = (38.0, 12.05, 2.5)
OLED_XY = (27.3, 83.8)          # lower-left corner
OLED_WIN = (24.0, 7.2)          # active area is 22.38 x 5.58
OLED_WIN_DX, OLED_WIN_DY = 0.3, 0.86   # active area is off-centre (panel datasheet)

# ---- Pro Micro, USB-C version (also takes a Seeed XIAO ESP32S3)           MEASURE
MCU = (18.0, 33.0, 1.6)
MCU_X, MCU_Z = 3.2, 3.5
USB_C_OVERHANG = 1.3                    # socket past the board edge              MEASURE
MCU_Y1 = H - USB_C_OVERHANG             # board edge, so the socket ends flush with the case
USB_OPEN, USB_Z = (9.5, 3.8), MCU_Z + 1.6 + 1.7   # snug on the 8.94 x 3.26 mm socket shell
MCU_RELIEF_Y, MCU_RELIEF_Z = MCU_Y1 + 0.25, 6.2   # pocket inside the wall for the board edge
XIAO_SHIM, XIAO_OVERHANG = 0.5, 1.53   # spacer that lifts a XIAO to the same socket height
USB_C_PLUG = (12.35, 6.5)               # maximum plug body, USB Type-C spec

# ---- TRRS jack PJ-320A                                    MEASURE
JACK = (6.0, 12.55, 5.0)
JACK_X, JACK_Z, JACK_HOLE = 48.0, 6.1, 5.4

# ---- LiPo 503040
BAT = (40.0, 30.0, 5.0)
BAT_XY = (14.0, 9.0)

# ---- front keys on 6x6x4.3 tact switches
TACT_H = 4.3
KEY_X0, KEY_X1, KEY_Y0, KEY_Y1 = 3.2, 52.7, 3.2, 20.5
KEY_GAP, KEY_CLR, KEY_PROUD = 0.5, 0.3, 0.4
KEY_FLANGE, KEY_FLANGE_TH = 0.9, 1.2
KPCB_X0, KPCB_X1, KPCB_Y0, KPCB_Y1, KPCB_TH = 8.0, 61.0, 4.0, 27.0, 1.6
KPCB_TOP = Z_IN - KEY_FLANGE_TH - TACT_H
KPCB_POSTS = [(12.0, 24.2), (50.0, 24.2)]
KPCB_PILLARS = [(17.0, 5.7), (47.0, 5.7)]

# ---- memo button, right side
MEMO_Y, MEMO_Z, MEMO = 66.0, 8.0, (14.0, 6.0)

# ---- fasteners: M2 heat-set inserts (3.2 mm hole) everywhere
INSERT_D, INSERT_DEPTH, BOSS_R = 3.2, 3.5, 2.6
PLATE_SCREWS = [(5.0, 24.3), (65.0, 24.3), (65.0, 5.0), (24.2, 93.2), (65.0, 80.0)]
DECK_SCREWS = [(6.5, 31.0), (63.5, 31.0), (5.2, 72.0), (57.0, 79.5)]
