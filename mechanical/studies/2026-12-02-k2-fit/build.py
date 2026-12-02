"""Rebuild the four K2 fit prints in a fresh FreeCADCmd process."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OLD = HERE.parent / "2026-09-13-printed-bell/imu-four-layer-review/extended-run"
BOARD = ROOT / "hardware/handbell/iterations/printed-bell-six-layer-review/handbell.kicad_pcb"
FITTED = ROOT / "hardware/handbell/quote-prep/2026-11-09-six-layer/inventory.json"
sys.path.insert(0, str(ROOT / "tools"))
import build_printed_bell as original
from build_quote_package import parse_board


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def build(out):
    import FreeCAD as App
    import Mesh
    import MeshPart
    import Part
    V = App.Vector
    eps = 1e-5
    old = json.loads((OLD / "placement-snapshot.json").read_text())
    board = parse_board(BOARD)
    fp = {f.ref: f for f in board.footprints}
    inventory = json.loads(FITTED.read_text())
    if board.sha256 != inventory["pcb_sha256"] or board.sha256 != (
            "2f738ccbae390424b7248feb94bac5e0c677b81224d5d8f8b290bbb0cc6792e2"):
        raise ValueError("Wrong six-layer board / inventory")
    if {r["ref"] for r in inventory["fitted"]} != {c["reference"] for c in old["components"]}:
        raise ValueError("Reconcile fitted population before using inherited body dimensions")
    report = {"scope": "Inert K2 fit iteration; nominal body and harness envelopes, not loaded fit.",
              "FreeCAD": App.Version()[:3], "inputs": {}, "checks": {}}
    for path in [Path(__file__), Path(original.__file__), Path(original.helpers.__file__), BOARD, FITTED,
                 OLD / "placement-snapshot.json", OLD / "printed-bell.FCStd"]:
        report["inputs"][path.relative_to(ROOT).as_posix()] = sha(path)

    def cylinder(r, z, h, x=0, y=0):
        return Part.makeCylinder(r, h, V(x, y, z))

    def box(w, d, z, h, x=0, y=0):
        return Part.makeBox(w, d, h, V(x-w/2, y-d/2, z))

    def ring(inner, outer, z, h):
        return cylinder(outer, z, h).cut(cylinder(inner, z-1, h+2))

    def wire(pts):
        vs = [V(*p) for p in pts]
        return Part.makePolygon(vs + [vs[0]])

    def placed(s, angle=0, x=0, y=0, z=0):
        s = s.copy()
        s.rotate(V(), V(0, 0, 1), angle)
        s.translate(V(x, y, z))
        return s

    def profile(curves):
        edges = [Part.makeLine(V(0, 0, curves[0][0][1]), V(curves[0][0][0], 0, curves[0][0][1]))]
        for poles in curves:
            c = Part.BezierCurve()
            c.setPoles([V(r, 0, z) for r, z in poles])
            edges.append(c.toShape())
        r, z = curves[-1][-1]
        if r:
            edges.append(Part.makeLine(V(r, 0, z), V(0, 0, z)))
        edges.append(Part.makeLine(V(0, 0, z), V(0, 0, curves[0][0][1])))
        return Part.Face(Part.Wire(edges)).revolve(V(), V(0, 0, 1), 360)

    collisions = {}

    def clear(label, a, b):
        v = max(0, a.common(b).Volume) if a.BoundBox.intersect(b.BoundBox) else 0
        if v > eps:
            collisions[label] = round(v, 6)
        return v

    def contains(label, part, required):
        missing = required.cut(part).Volume
        if missing > eps:
            raise ValueError(f"{label}: {missing:.6f} mm3 missing")

    pockets, fasteners = [], {}

    def joint(s, name, x, y, angle, floor, entry, m=2, top_loaded=False):
        # Local +X goes from the entrance through the seated nut to its stop.
        af, nh = (4, 1.6) if m == 2 else (7, 3.2)
        half, low = (af+.35)/2, nh+.5
        shoulder = 1.45 if top_loaded else half
        ridge, r = .8, af/math.sqrt(3)

        def section(xx, flare):
            w, shoulder_y = half+flare, shoulder+flare
            yz = [(-w, 0), (w, 0), (w, low)]
            if top_loaded:
                yz.append((shoulder_y, low))
            yz.extend([(ridge+flare, low+shoulder-ridge),
                       (-ridge-flare, low+shoulder-ridge)])
            if top_loaded:
                yz.append((-shoulder_y, low))
            yz.append((-w, low))
            return wire([(xx, yy, floor+zz) for yy, zz in yz])

        tunnel = Part.makeLoft([section(-entry-2, .7), section(-entry, .7),
                                section(-entry+1.2, 0), section(r+1, 0)], True, True)
        stop = Part.Face(wire([(a, b, floor-1) for a, b in
                              [(-entry-3, -6), (r-6/math.sqrt(3), -6), (r, 0),
                               (r-6/math.sqrt(3), 6), (-entry-3, 6)]])).extrude(V(0, 0, 12))
        cut = placed(tunnel.common(stop), angle, x, y)
        s = s.cut(cut)
        points = [(-entry-2, -af/2), (r/2, -af/2), (r, 0), (r/2, af/2), (-entry-2, af/2)]
        sweep = Part.Face(wire([(a, b, floor) for a, b in points])).extrude(V(0, 0, nh))
        clear(name+" nut slide", s, placed(sweep, angle, x, y))
        nut = Part.Face(wire([(r*math.cos(i*math.pi/3), r*math.sin(i*math.pi/3), floor)
                              for i in range(6)])).extrude(V(0, 0, nh))
        if s.common(placed(nut, angle+30, x, y)).Volume < .01:
            raise ValueError(name+" has no anti-rotation stop")
        # A top-loaded screw pulls its nut up against the two flat lands.
        nut = nut.cut(cylinder(m/2, floor-1, nh+2))
        fasteners[name+"Nut"] = placed(nut, angle, x, y, .5 if top_loaded else 0)
        pockets.append(name)
        return s

    print("Constructing fixed USB surround, seal land and seven M2 joints", flush=True)
    ext = profile(original.OUTER)
    wall = ext.cut(profile(original.INNER))
    shell = wall.cut(cylinder(6.3, 43.3, 8)).cut(cylinder(2.2, 50, 12))
    shell = shell.cut(box(12.3, 10.3, 53.65, 3))
    seal = ring(28.85, 34, 2, 3.2).common(ext)
    shell = shell.fuse(seal)
    angles = (90, 210, 330)
    def polar(r, a):
        return r*math.cos(math.radians(a)), r*math.sin(math.radians(a))
    for a in angles:
        x, y = polar(26.5, a)
        shell = shell.fuse(placed(box(9.6, 7.2, 3.3, 8.2, 28), a).common(ext))
        shell = joint(shell, f"Shell{a}", x, y, a, 7.0, 3.3)
        shell = shell.cut(cylinder(1.2, 3.29, 8.23, x, y))
    groove = ring(29.0, 31.1, 2, 1.2)
    shell = shell.cut(groove)
    # Fixed port: outer pad, a shoulder counterbore and a recessed nose lip.
    # Two distinct inner rebates follow the receptacle and the wider PCB tongue
    # all the way to the mouth. The moving cartridge carries only the support.
    shell = shell.fuse(box(16, 5.2, 19.2, 8.3, y=-27.4))
    shell = shell.cut(box(10.4, 12, 0, 25.1, y=-22.25))
    shell = shell.cut(box(14.8, 12, 0, 26.95, y=-21.18))
    shell = shell.cut(box(13.4, 8, 20.05, 6.8, y=-32.85))
    shell = shell.cut(box(9.6, 10, 21.85, 3.2, y=-29)).removeSplitter()
    # The complete annular groove must still have both sidewalls and a ceiling
    # after USB rebates and the lug operations.
    contains("seal inner wall", shell, ring(28.92, 29, 2, 1.2))
    contains("seal outer wall", shell, ring(31.1, 31.25, 2, 1.2))
    contains("seal roof", shell, ring(29, 31.1, 3.2, .6))
    clear("empty seal groove", shell, groove)

    handle = profile(original.HANDLE).fuse(box(12, 10, 53.8, 2))
    handle = handle.cut(cylinder(2.2, 53.7, 14.3))
    handle = joint(handle, "HandleM4", 0, 0, -90, 59.65, 9.6, m=4).removeSplitter()

    register = profile([[(r-.3, z) for r, z in c] for c in original.INNER])
    carrier = cylinder(40, 0, 3.3).common(register).cut(cylinder(18, 0, 4))
    carrier = carrier.cut(ring(28.55, 40, 2, 2))
    contains("carrier gasket face", carrier, ring(29, 31.1, 1.8, .2))
    grille = cylinder(19, 0, 1.8)
    for x in range(-16, 17, 4):
        grille = grille.cut(box(2.8, 36, -.2, 2.2, x=x).common(cylinder(17, -.2, 2.2)))
    carrier = carrier.fuse(grille).fuse(ring(18, 20.2, 3.3, 1.2))
    mount_angle = math.degrees(math.atan2(15.7, 10))
    for a in (mount_angle, mount_angle+180):
        x, y = polar(23.5, a)
        boss = placed(box(6.4, 7.4, 3.3, 9.2, 23.5), a)
        boss = joint(boss, f"Carrier{round(a)}", x, y, a+180, 8.95, 3.2, top_loaded=True)
        carrier = carrier.fuse(boss.cut(cylinder(1.2, 7.3, 6, x, y)))
    # Open-top support still reacts cable insertion; no cosmetic bezel moves
    # through the continuous ring on the fixed shell.
    for sign in (-1, 1):
        carrier = carrier.fuse(box(1.5, 4, 3.3, 18, x=sign*5.95, y=-24.5))
    carrier = carrier.fuse(box(13.4, 4, 20.1, 1.2, y=-24.5))
    for a in angles:
        x, y = polar(26.5, a)
        carrier = carrier.cut(cylinder(1.2, -.1, 4, x, y)).cut(cylinder(2.15, -.1, 2.4, x, y))
    carrier = carrier.removeSplitter()

    src = App.openDocument(str(OLD / "printed-bell.FCStd"))
    def source(name):
        return src.getObject(name).Shape.copy()
    yoke = source("RetainedSpeakerCaptureYoke")
    for h in old["mounting_holes"]:
        ref, x, y = h["reference"], h["x_mm"], h["y_mm"]
        f = fp[ref]
        if math.dist((f.x-100, f.y-100), (x, y)) > 1e-6 or f.pads[0].drill[-1] != 2.2:
            raise ValueError(ref+" board mount changed")
        a = math.degrees(math.atan2(y, x))
        # Restore the machined portion of the original cylindrical post before
        # cutting the new slot; do not stack two intersecting nut profiles.
        yoke = yoke.fuse(cylinder(3.2, 20.25, 4.75, x, y))
        yoke = joint(yoke, ref+"Yoke", x, y, a+180, 21.5, 3.2, top_loaded=True)
        yoke = yoke.cut(cylinder(1.2, 20.24, 5, x, y))
    for a in (mount_angle, mount_angle+180):
        x, y = polar(23.5, a)
        yoke = yoke.cut(cylinder(1.2, 12.45, 3, x, y))
    yoke = yoke.removeSplitter()
    prints = {"shell": shell, "black-handle": handle, "flush-carrier": carrier, "yoke": yoke}
    for key, shape in prints.items():
        if not shape.isValid() or len(shape.Solids) != 1:
            raise ValueError(key+" is not one valid solid")

    print("Rebinding six-layer board, mounts, components, clips and harness envelope", flush=True)
    # Verify the complete native Edge.Cuts against the polygon actually used
    # for the printed model, allowing 20 nm for coordinate rounding.
    pts = old["board"]["outline_common_xy_mm"]
    edge = lambda p, q: tuple(sorted((tuple(round(v, 5) for v in p), tuple(round(v, 5) for v in q))))
    board_edges = []
    for n in board.root.children():
        if n.head.startswith("gr_") and n.value("layer") == "Edge.Cuts":
            if n.head != "gr_line":
                raise ValueError("Unexpected outline primitive")
            board_edges.append(edge(*[[float(v)-100 for v in n.child(k).atoms()[1:3]] for k in ("start", "end")]))
    # Compare endpoints directly rather than snapping both sides to a grid.
    if len(pts) != len(board_edges) or any(
        not any(max(math.dist(p, a), math.dist(q, b)) < .00002
                for a, b in board_edges for p, q in [(u, v), (v, u)])
        for u, v in zip(pts, pts[1:] + pts[:1])):
        raise ValueError("Native outline differs from printed model")
    substrate = source("PCBExactSuppliedOutlineAndMounts")
    if float(board.root.child("general").value("thickness")) != round(substrate.BoundBox.ZLength, 6):
        raise ValueError("Board thickness changed")
    bodies = {"Substrate": substrate}
    for c in old["components"]:
        ref = c["reference"]
        f = fp[ref]
        if f.layer != c["side"]+".Cu":
            raise ValueError(ref+" changed face")
        if ref == "J1":
            if f.rot != 0 or f.lib.split(":")[-1] != "JST_ACHL_BM02B-ACHLKS-GAN-ETF":
                raise ValueError("Reinspect J1 drawing frame")
            bodies[ref] = box(4.2, 4.4, 23.8, 1.2, f.x-100, f.y-100+2.05)
            continue
        if f.lib.split(":")[-1] != c["footprint"].split(":")[-1]:
            raise ValueError(ref+" footprint requires a new body envelope")
        ox, oy = c["native_origin_common_xy_mm"]
        role = "ContactMetal_" if ref in ("BT1", "BT2") else "Component_"
        body = placed(source(role+ref), x=-ox, y=-oy)
        bodies[ref] = placed(body, -f.rot-c["rotation_deg"], f.x-100, f.y-100)
    # On the six-layer placement three clock-cell envelopes enter the old
    # MH2 post. Relieve only these bodies, not the complete load-bearing face.
    for ref in ("C2", "C3", "Y1"):
        relief = bodies[ref].makeOffsetShape(.22, .001)
        yoke = yoke.cut(relief)
    yoke = yoke.removeSplitter()
    contains("MH2 top bearing annulus", yoke, placed(ring(1.2, 2.3, 24.7, .3), x=-10, y=-15.7))
    prints["yoke"] = yoke
    # Conservative external reservation: 4.2 x 4.4 x 2.4 mated stack from F,
    # plus a 2.2 mm wide, 8 mm long two-lead exit in BOTH possible Y senses.
    j = fp["J1"]
    hx, hy = j.x-100, j.y-100+2.05
    harness = box(4.2, 4.4, 22.6, 1.2, hx, hy).fuse(box(2.2, 20.4, 22.6, .7, hx, hy))
    speaker, cell = source("ConservativeMeasuredSpeakerBody"), source("INERTUnqualifiedFullCellD16p4L34")
    washers = {}
    for h in old["mounting_holes"]:
        x, y = h["x_mm"], h["y_mm"]
        washers[h["reference"]] = placed(ring(1.1, 2.5, 26.6, .5), x=x, y=y)
        fasteners[h["reference"]+"M2x6"] = cylinder(1, 21.1, 6, x, y).fuse(cylinder(1.9, 27.1, 2, x, y))
    for a in angles:
        x, y = polar(26.5, a)
        fasteners[f"Front{a}M2x8"] = cylinder(1, 2.3, 8, x, y).fuse(cylinder(1.9, .3, 2, x, y))
    for a in (mount_angle, mount_angle+180):
        x, y = polar(23.5, a)
        fasteners[f"Yoke{round(a)}M2x6"] = cylinder(1, 7.9, 6, x, y).fuse(cylinder(1.9, 13.9, 2, x, y))
    fasteners["HandleScrew"] = source("M4x16WorkingPanHeadScrew")
    fasteners["HandleWasher"] = source("M4LargeSeriesWasher12x4p3x1")
    for name, body in {**bodies, "Harness": harness, "Speaker": speaker, "Cell": cell,
                       **washers}.items():
        for key, shape in prints.items():
            clear(name+" vs "+key, body, shape)
    for name, washer in washers.items():
        for ref in ("BT1", "BT2"):
            clear(name+" washer vs "+ref, washer, bodies[ref])
        clear(name+" washer vs cell", washer, cell)
    for name, part in fasteners.items():
        for key, shape in {**prints, **bodies, "Harness": harness, "Speaker": speaker, "Cell": cell,
                           **washers}.items():
            clear(name+" vs "+key, part, shape)
    for i, (name, s) in enumerate(prints.items()):
        for k, t in list(prints.items())[i+1:]:
            clear(name+" vs "+k, s, t)
    # Check fixed shell at intermediate cartridge withdrawal heights; the
    # gasket is removable and is not included in this rigid-body screen.
    moving = Part.makeCompound([carrier, yoke, speaker, cell, harness, *washers.values(), *bodies.values()])
    for dz in (.5, 2, 4, 8, 12, 18, 24, 32, 45):
        clear(f"withdrawal {dz} mm", placed(moving, z=-dz), shell)
    # A wider plastic shoulder can enter to the recessed face, while the
    # metal nose can reach the nominal mouth. Not a real cable mating test.
    shoulder = box(13, 8, 20.25, 6.4, y=-32.85)
    nose = box(8.8, 9, 21.95, 2.6, y=-32.4)
    for name, part in {"shell": shell, "carrier": carrier}.items():
        clear("USB shoulder vs "+name, shoulder, part)
        clear("USB nose vs "+name, nose, part)
    if collisions:
        raise ValueError("Unresolved interference (mm3): "+json.dumps(collisions))
    for name, s in prints.items():
        if not s.isValid() or len(s.Solids) != 1:
            raise ValueError(name+" failed final solid check")
    report["checks"].update(pockets=pockets, fitted=len(bodies)-1, edge_segments=len(board_edges),
                            rigid_withdrawal_samples_mm=[.5, 2, 4, 8, 12, 18, 24, 32, 45],
                            seal_ID_CS_mm=[58, 1.5], groove_ID_OD_depth_mm=[58, 62.2, 1.2],
                            usb_center_Z_mm=23.45, shoulder_to_mouth_mm=.95,
                            mh2_relief_refs=["C2", "C3", "Y1"], mh2_relief_mm=.22,
                            checked_nominal_solid_interferences=collisions)
    print("Exporting four prints and source-bound fit assembly", flush=True)
    doc = App.newDocument("K2Fit")
    doc.Label = "K2 fit R1 - six-layer 2f738ccb - inert bench review"
    doc.Comment = "Original mechanics MIT; adapted electronics CC BY-SA 3.0. Harness and contacts are envelopes."
    objects = {}
    for name, s in {**prints, **bodies, "MatedPlugAndWireReservation": harness, "Speaker": speaker,
                    "InertCell": cell, **fasteners, **{k+"Washer": v for k,v in washers.items()}}.items():
        obj = doc.addObject("Part::Feature", "Part_"+name.replace("-", "_"))
        obj.Label, obj.Shape = name, s
        objects[name] = obj
    doc.recompute()
    doc.saveAs(str(out / "k2-fit.FCStd"))
    report["roundtrips"] = {}
    for name, s in prints.items():
        report["roundtrips"][name] = {
            "step": original.helpers.export_step(out / (name+".step"), [objects[name]], Part),
            "stl": original.helpers.export_stl(out / ("INERT-"+name+".stl"), s, Part, Mesh, MeshPart)}
    report["exports"] = {p.name: sha(p) for p in sorted(out.iterdir())}
    (out/"completion.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


def main():
    cmd = Path(os.environ["LOCALAPPDATA"]) / "Programs/FreeCAD 1.1/bin/FreeCADCmd.exe"
    tmp = Path(tempfile.mkdtemp(prefix="handbell-k2-fit-"))
    out = tmp/"exports"
    out.mkdir()
    script = f"import runpy\nfrom pathlib import Path\nrunpy.run_path({str(Path(__file__).resolve())!r})['build'](Path({str(out)!r}))\n"
    print("Isolated working files:", tmp, flush=True)
    subprocess.run([str(cmd), "--user-cfg", str(tmp/"user.cfg"), "--system-cfg",
                    str(tmp/"system.cfg")], input=script, text=True, timeout=720, check=True)
    if not (out/"completion.json").is_file():
        raise RuntimeError(f"No fresh completion: partial work kept at {tmp}, no exports published")
    for p in out.iterdir():
        shutil.copyfile(p, HERE/p.name)
    shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
