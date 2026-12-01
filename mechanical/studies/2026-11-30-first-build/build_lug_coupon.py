"""Build the freestanding M2 shell-lug fit coupon, not an enclosure."""
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


HERE = Path(__file__).resolve().parent
BORE_X = 3.3  # Original shell lug: screw axis measured from the inward face.
FLOOR = 3.7
LUG_HEIGHT = 8.2
STATIONS = (("A", 4, 4.35, 2.4), ("B", -4, 4.45, 2.6))
STEP = "front-lug-coupon.step"
STL = "INERT-front-lug-coupon.stl"
REPORT = "completion.json"


def build(out):
    import FreeCAD as App
    import Mesh
    import Part

    V = App.Vector

    def wire(points):
        vs = [V(*p) for p in points]
        return Part.makePolygon(vs + vs[:1])

    def vertical_prism(points, z, height):
        return Part.Face(wire([(x, y, z) for x, y in points])).extrude(V(0, 0, height))

    # One flat bed face; the clipped back corner identifies A after slicing.
    stock = vertical_prism([(0, -7.6), (9.6, -7.6), (9.6, 6), (8, 7.6), (0, 7.6)],
                           0, LUG_HEIGHT)
    nominal_r = 4 / math.sqrt(3)  # AF4 hex, one vertex pointing into the stop.
    for _, y, af, diameter in STATIONS:
        def roof(x, flare):
            w = af / 2 + flare
            ridge = 0.8 + flare
            low = FLOOR + 2.1
            high = low + w - ridge
            return wire([(x, y-w, FLOOR), (x, y+w, FLOOR), (x, y+w, low),
                         (x, y+ridge, high), (x, y-ridge, high), (x, y-w, low)])

        tunnel = Part.makeLoft([roof(-0.2, 0.7), roof(1.0, 0), roof(8, 0)], True, True)
        # Two closed end faces register the nut on the screw axis. Widen
        # the guide flats without moving this nominal end stop.
        tip = BORE_X + nominal_r
        end_stop = vertical_prism([(-5, y-5), (tip-5/math.sqrt(3), y-5), (tip, y),
                                   (tip-5/math.sqrt(3), y+5), (-5, y+5)], 0, 10)
        bore = Part.makeCylinder(diameter / 2, 10, V(BORE_X, y, -0.5))
        stock = stock.cut(tunnel.common(end_stop)).cut(bore)
    stock = stock.removeSplitter()
    if not stock.isValid() or len(stock.Solids) != 1:
        raise ValueError("Coupon is not a single valid solid")

    results = {}
    for name, y, af, diameter in STATIONS:
        nut = [(BORE_X + nominal_r * math.cos(i*math.pi/3),
                y + nominal_r * math.sin(i*math.pi/3)) for i in range(6)]
        # Exact straight insertion envelope (convex hull of entry and seat)
        # for the nominal AF4 x 1.6 nut, with its bottom on the pocket floor.
        sweep = vertical_prism([(-5, y-2), nut[5], nut[0], nut[1], (-5, y+2)], FLOOR, 1.6)
        turned = vertical_prism(nut, FLOOR, 1.6)
        turned.rotate(V(BORE_X, y, 0), V(0, 0, 1), 30)
        probe = Part.makeCylinder(diameter / 2, 10, V(BORE_X, y, -0.5))
        overlaps = [stock.common(test).Volume for test in (sweep, probe, turned)]
        if max(overlaps[:2]) > 1e-6 or overlaps[2] < 0.01:
            raise ValueError(f"{name}: nut path, clear bore or anti-rotation check failed: {overlaps}")
        results[name] = dict(pocket_across_flats_mm=af, through_bore_mm=diameter,
                             nut_sweep_overlap_mm3=overlaps[0], bore_overlap_mm3=overlaps[1],
                             turned_nut_interference_mm3=overlaps[2])

    stock.exportStep(str(out / STEP))
    roundtrip = Part.read(str(out / STEP))
    if len(roundtrip.Solids) != 1 or abs(stock.Volume - roundtrip.Volume) > 1e-4:
        raise ValueError("STEP round trip failed")
    points, faces = stock.tessellate(0.02)
    Mesh.Mesh((points, faces)).write(str(out / STL))
    printed = Mesh.Mesh(str(out / STL))
    if not printed.isSolid() or printed.countComponents() != 1:
        raise ValueError("STL is not one closed mesh")
    report = dict(scope="Isolated lug coupon only; not a PCB fit or K2 print result.",
                  freecad=App.Version()[:3], stations=results,
                  sha256={p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                          for p in (Path(__file__), out / STEP, out / STL)})
    (out / REPORT).write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")


def main():
    cmd = Path(os.environ["LOCALAPPDATA"]) / "Programs/FreeCAD 1.1/bin/FreeCADCmd.exe"
    # A fresh directory is both the preferences sandbox and completion token.
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp)
        bootstrap = (f"import runpy\nfrom pathlib import Path\n"
                     f"runpy.run_path({str(Path(__file__).resolve())!r})['build'](Path({tmp!r}))\n")
        subprocess.run([str(cmd), "--user-cfg", str(out / "user.cfg"),
                        "--system-cfg", str(out / "system.cfg")], input=bootstrap,
                       text=True, timeout=90, check=True)
        if not (out / REPORT).is_file():
            raise RuntimeError("No fresh FreeCAD completion marker; not publishing exports")
        for name in (STEP, STL, REPORT):
            shutil.copyfile(out / name, HERE / name)


if __name__ == "__main__":
    main()
