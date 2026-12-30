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
FLIP = Rot(180, 0, 0)                      # face on the bed
ORIENT = {n: FLIP for n in ("top_shell", "reel_deck", "reel", "key_rec", "key_play", "key_stop", "btn_plus", "btn_minus")}
ORIENT |= {n: Rot(0, -90, 0) for n in ("btn_memo", "btn_user_1", "btn_user_2", "rocker")}
ORIENT |= {"btn_mode": Rot(0, 90, 0), "knob": Rot(90, 0, 0)}


def for_print(name, s):
    s = ORIENT.get(name, Location()) * s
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
    cut_thread = [{"screws_board_m2x5", "top_shell"}, {"screws_rocker_m2x5", "rocker_mount"}]
    return ("inserts_m2" in pair and "screws" in names or pair in cut_thread
            or "screws_keys_m2x4" in pair and "key_" in names and "key_board" not in pair
            or pair == {"pro_micro", "xiao_sense"})


def clashes(made, bought):
    """Every unintended overlap as (part, part, mm3, where)."""
    solids = {n: [boxed(s)] for n, s in made.items()} | {n: [boxed(s) for s, _ in v] for n, v in bought.items()}
    hits = []
    for (na, sa), (nb, sb) in itertools.combinations(solids.items(), 2):
        if by_design(na, nb):
            continue
        found = [(v, a, b) for a in sa for b in sb if (v := overlap(a, b)) > 0.02]
        if found:
            _, a, b = max(found, key=lambda f: f[0])
            q = (a[0] & b[0]).bounding_box()
            hits.append((na, nb, round(sum(f[0] for f in found), 2), [round(v, 1) for v in (*q.min, *q.max)]))
    return hits


def main():
    made, bought = parts.printed(), components.real_parts()
    bad = 0
    for n, s in made.items():
        b, k = s.bounding_box().size, len(s.solids())
        ok = s.is_valid and k == 1
        bad += not ok
        print(f"{n:13s} {b.X:6.1f} x {b.Y:6.1f} x {b.Z:5.1f} mm  {volume(s)/1000:6.2f} cm3  {'ok' if ok else 'BAD'}")
    bought["xiao_sense"] = components.xiao()          # upgrade option, checked in the same bay
    hits = clashes(made, bought)
    for n, v in components.usb_plugs().items():
        for k in ("top_shell", "back_plate"):
            hits += clashes({k: made[k]}, {n: v})
    print("CLASHES", len(hits), *hits, sep="\n  ")
    bad += len(hits)
    for d in ("step", "stl", "render"):
        (OUT / d).mkdir(parents=True, exist_ok=True)
    for f in (OUT / "render").glob("*.stl"): f.unlink()
    for n, s in made.items():
        export_step(s, str(OUT / "step" / f"{n}.step"))
        export_stl(for_print(n, s), str(OUT / "stl" / f"{n}.stl"), 0.02, 0.2)
        export_stl(s, str(OUT / "render" / f"{n}.stl"), 0.02, 0.15)
    crop = parts.box(-1, P.W + 1, 82, P.H + 1, -1, P.T + 1)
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
