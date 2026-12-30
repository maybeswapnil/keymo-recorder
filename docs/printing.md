# Printing

Times are PrusaSlicer estimates for an Anycubic Kobra 2 Neo: PLA, 0.4 mm nozzle, 0.16 mm layers,
3 perimeters, 20% infill. Nothing has been test printed yet.

**Print the two fit tests first** (about 1.5 h, 10 g). Check that the board, USB-C socket, screen
and jacks fit. If not, change the sizes in `cad/params.py` and rebuild.

Files in `out/stl/` are already in the right orientation. Don't rotate them.

| File | Time | Supports |
|---|---|---|
| `fit_test_top_shell` | 1 h 4 min | yes |
| `fit_test_back_plate` | 24 min | no |
| `top_shell` | 3 h 44 min | yes |
| `back_plate` | 1 h 24 min | no |
| `reel_deck` | 59 min | yes |
| `reel` | 28 min | no |
| `rocker` | 19 min | no |
| `key_rec`, `key_play`, `key_stop` | 11 min each | yes |
| `back_pad` | 14 min | no |
| `rocker_mount` | 6 min | no |
| `knob` | 5 min | no |
| `btn_mode`, `btn_memo`, `btn_user_1`, `btn_user_2`, `hub` | 2-3 min each | no |
| `btn_plus`, `btn_minus` | 2 min each | no, but add a brim |

The slicer warns about long bridges on `reel`, loose extrusions on `knob`, `btn_plus` and
`btn_minus`, and gives an unspecified stability warning on `rocker_mount`. Look at these in the
preview, and add a brim if a part comes loose.

Print `back_pad` in orange. The icons are 0.3 mm deep, so they can be filled with paint.

## Aluminium, later

Use the files in `out/step/`. Before sending them to a machine shop:

- Replace the 3.2 mm insert holes with M2 threads.
- Ask the shop about inside corners and thin walls; the model is drawn for printing.
- Keep circuit boards from touching the metal.
- A metal case blocks Wi-Fi and Bluetooth, so plan a plastic window or outside antenna.
