# Changing the design

All sizes are in `cad/params.py`, in millimetres. X goes right, Y goes up towards the USB-C end,
Z comes out of the face. Lines marked `MEASURE` depend on the part you bought.

| File | Job |
|---|---|
| `cad/params.py` | all sizes and positions |
| `cad/parts.py` | printed parts |
| `cad/components.py` | bought parts, from vendor models or built from sizes |
| `cad/build.py` | checks for bad solids and overlaps, writes STL and STEP; exits with 1 if something is wrong |
| `cad/oled_image.py` | what the screen shows in pictures |
| `cad/make_blend.py` | builds the Blender scene |
| `cad/look.py` | materials, lights, camera |
| `cad/render.py` | renders the pictures |
| `cad/render_v1.py` | renders the archived first version with the same look |

`out/recorder.blend` is overwritten by `make_blend.py`. Save your own Blender edits under another name.

To add a printed part: write a function in `parts.py`, list it in `printed()`, set its print
direction in `ORIENT` in `build.py`, and give it a material and an exploded-view move in `make_blend.py`.

## Decisions

- **Layout** is scaled from photos of the TP-7 (68 x 96 x 16 mm). Ours is 4 mm longer and 2 mm
  thicker to fit off-the-shelf parts.
- **Reel** turns by hand on a bearing. A sensor reads a magnet on its shaft; there is no motor.
- **Bottom socket** is 3.5 mm. The TP-7 uses 6.35 mm, which would need the inside rearranged.
- **USB-C** ends flush with the case, with a narrow slot instead of a large opening.
- **All buttons** use the same low switch, because the reel leaves little height.
