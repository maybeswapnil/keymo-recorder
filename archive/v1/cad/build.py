"""Build, clash-check and export:  uv run python cad/build.py"""
import itertools
import json
import sys
from pathlib import Path

from build123d import *
import params as P
import parts
import components

OUT = Path(__file__).resolve().parent.parent / "out"
FACE_DOWN = {"top_shell", "reel_deck", "reel"}   # keys print flange-down as modelled


def for_print(name, s):
    if name in FACE_DOWN:
        s = Rot(180, 0, 0) * s
    elif name == "memo_button":
        s = Rot(0, -90, 0) * s                 # flange on the bed
    b = s.bounding_box()
    return Pos(-b.center().X, -b.center().Y, -b.min.Z) * s


def volume(s):
    return sum(x.volume for x in s.solids()) if s is not None else 0.0


def boxed(s):
    b = s.bounding_box()
    return s, (*b.min, *b.max)


def overlap(a, b):
    """Shared volume of two (solid, box) pairs, skipping the boolean when the boxes are apart."""
    (s, p), (t, q) = a, b
    if any(p[k] >= q[k + 3] or q[k] >= p[k + 3] for k in range(3)):
        return 0.0
    return volume(s & t)


def by_design(na, nb):
    pair, names = {na, nb}, na + nb
    return ("inserts_m2" in pair and "screws" in names                      # threads engage
            or pair == {"screws_keys_m2x5", "top_shell"}
            or "key_board" in pair and "switch" in names                    # legs through the board
            or pair == {"pro_micro", "xiao_sense"})                         # one or the other


def clashes(made, bought):
    solids = {n: [boxed(s)] for n, s in made.items()} | {n: [boxed(s) for s, _ in v] for n, v in bought.items()}
    hits = []
    for (na, sa), (nb, sb) in itertools.combinations(solids.items(), 2):
        if not by_design(na, nb):
            v = sum(overlap(a, b) for a in sa for b in sb)
            if v > 0.05:
                hits.append((na, nb, round(v, 2)))
    return hits


def main():
    made, bought = parts.printed(), components.real_parts()
    bad = 0
    for n, s in made.items():
        b, k = s.bounding_box().size, len(s.solids())
        ok = s.is_valid and k == 1
        bad += not ok
        print(f"{n:12s} {b.X:6.1f} x {b.Y:6.1f} x {b.Z:5.1f} mm  {volume(s)/1000:6.2f} cm3  {'ok' if ok else 'BAD'}")
    bought["xiao_sense"] = components.xiao()          # upgrade option, checked in the same bay
    hits = clashes(made, bought)
    for n, v in components.usb_plugs().items():
        hits += clashes({k: made[k] for k in ("top_shell", "back_plate")}, {n: v})
    print("CLASHES", hits)
    bad += len(hits)
    for d in ("step", "stl", "render"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    for f in (OUT / "render").glob("*.stl"): f.unlink()
    for n, s in made.items():
        export_step(s, str(OUT / "step" / f"{n}.step"))
        export_stl(for_print(n, s), str(OUT / "stl" / f"{n}.stl"), 0.02, 0.2)
        export_stl(s, str(OUT / "render" / f"{n}.stl"), 0.02, 0.15)
    crop = parts.box(-1, P.W + 1, 76, P.H + 1, -1, P.T + 1)
    for n in ("top_shell", "back_plate"):     # quick test of screen, USB and jack fit
        export_stl(for_print(n, made[n] & crop), str(OUT / "stl" / f"fit_test_{n}.stl"), 0.02, 0.2)
    # one mesh per component and colour, for Blender
    index, tree = [], [*made.values()]
    for n, s in made.items(): s.label = n
    for n, items in bought.items():
        by_col = {}
        for s, c in items: by_col.setdefault(tuple(round(v, 3) for v in c), []).append(s)
        for i, (c, ss) in enumerate(by_col.items()):
            f = f"{n}__{i}.stl"
            export_stl(Compound(children=[Solid(x.wrapped) for s in ss for x in s.solids()]), str(OUT / "render" / f), 0.03, 0.3)
            index.append({"part": n, "file": f, "color": c})
        if n != "xiao_sense": tree.append(Compound(label=n, children=[Solid(x.wrapped) for s, _ in items for x in s.solids()]))
    (OUT / "render" / "index.json").write_text(json.dumps(index))
    export_step(Compound(label="recorder", children=tree), str(OUT / "step" / "assembly.step"))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
