# keymo recorder

A pocket field recorder with a turning reel, inspired by the Teenage Engineering TP-7.
Designed in Python, to be 3D printed in PLA first and machined in aluminium later.

![keymo recorder](out/hero.png)

| | |
|---|---|
| Size | 68 x 100 x 18 mm, without the knob and rocker |
| Printed parts | 18, about 8 h and 70 g of PLA |
| Controls | reel, 11 buttons (two of them under the rocker), knob |
| Connectors | USB-C, three 3.5 mm jacks on top, one 3.5 mm headphone socket at the bottom |
| Screen | 0.91" OLED, 128x32 |

## Status: design only, nothing has been printed yet

Checked on the computer: every part is one valid solid, no parts overlap, all print files are
watertight, and all parts slice for a Kobra 2 Neo.

Still open:

- [ ] Measure the real USB-C board, OLED and jack. The CAD uses standard sizes.
- [ ] Confirm the main chip. An ATmega32U4 can't record usable audio; a Seeed XIAO ESP32S3 Sense fits the same slot.
- [ ] Choose an audio board for the jacks and make space for it.
- [ ] Design the four small switch boards and the wiring.
- [ ] Choose the screen: keep the 0.91" OLED or use a 0.49" one.
- [ ] Write firmware.
- [ ] Print the two fit tests, then the full case.

## Where things are

| Path | What it is |
|---|---|
| `out/stl/` | Files to print, already turned the right way up |
| `out/step/` | Files for CNC or other CAD programs; `assembly.step` is the whole device |
| `out/recorder.blend` | Blender scene with materials, lights and exploded view |
| `out/*.png` | Rendered pictures |
| `cad/` | Source code for all of the above |
| `cad/vendor/` | 3D models of bought parts, with [sources and licences](cad/vendor/SOURCES.md) |
| `archive/v1/` | First version, before the redesign |

## Guides

- [Parts to buy](docs/parts.md)
- [Printing](docs/printing.md)
- [Assembly](docs/assembly.md)
- [Changing the design](docs/design.md)

## Rebuild

Needs [uv](https://docs.astral.sh/uv/) and, for the pictures, Blender 5.3.

```sh
uv run python cad/build.py                          # checks everything, writes out/stl and out/step
uv run --with pillow python cad/oled_image.py       # screen picture
blender --background --factory-startup --python cad/make_blend.py
blender --background out/recorder.blend --python cad/render.py            # all pictures
blender --background out/recorder.blend --python cad/render.py -- hero    # just one
```

On a Mac, `blender` is `/Applications/Blender.app/Contents/MacOS/Blender`.

## Note

A personal project, not connected to Teenage Engineering. The look is close to the TP-7,
so get legal advice before selling it. No licence has been chosen for this repository yet.
