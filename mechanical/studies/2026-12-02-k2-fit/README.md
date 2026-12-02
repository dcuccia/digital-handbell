# K2 fit print R1 — December 2, 2026

**Four structural prints, one gasket, no separate cell cradle or cover.**
Use these four pieces together. The USB surround is now part of the shell,
not the removable carrier. Do not mix the two revisions. This is a bench
fit set for six-layer PCB `2f738ccb`, not a strength, acoustic, battery or
child-use qualification.

| Print one of each (STL, mm) | Colour | Orientation / slicer check |
|---|---|---|
| [Shell](INERT-shell.stl) | Bronze | Mouth down, crown up. Inspect the inward gasket ledge, lug starts, port and crown bridges. If supports are needed, keep them accessible from the mouth, out of the nut tunnels, bores and gasket groove. |
| [Handle](INERT-black-handle.stl) | Black | Keyed base down; preview the key shoulder and the flared M4 entry. Dry-fit the M4 before installing the handle. |
| [Grille/carrier](INERT-flush-carrier.stl) | Black | Grille face down. Keep the two open-top USB support rails and the speaker rim clear. |
| [Yoke](INERT-yoke.stl) | Black | Start with the broad speaker capture ring down and mounting posts up. Inspect the screw seats and tunnel bridges; keep support out of the pockets. |

Use **100% model scale**, not 100% infill. Drop each STL onto the bed;
coordinates are stored in assembly position. Start from the K2 profile
that printed coupon A, with four wall loops around the bosses. Check the
layer preview for actual walls, open bores and clean pocket floors. The
coupon's support-off result is **not** a support-off claim for the shell.

**Hardware for this set:** 4 M2x6, 3 M2x8, 7 AF4 x 1.6 M2 nuts; 2 M2
washers (model: OD5, ID2.2, thickness 0.5 mm; use insulating washers on
the battery side); existing M4x16 pan head, AF7 x 3.2 nut and DIN 9021
washer (OD12, approximately 1 mm thick). Check the dimensions of your
actual hardware. Longer screws or thicker washers change engagement.

## What changed, and how to try it

**Fasteners.** Both coupons worked on the owner's K2; A tolerated more
tightening by feel, not by torque measurement. The three front shell lugs
use A's 4.35 mm guide, 2.4 mm screw bore, flared entry, sloped roof and
end stop. The four internal M2 joints keep those allowances but add flat
lands under the roof: their screws pull the nut *up*, unlike the front
screws. The M4 uses the actual larger hex and nut height, plus the same
absolute allowances: 7.35 mm across the guide, 3.7 mm at the flats and a
4.4 mm shank bore. The M4 transfer is a first trial, not a coupon result.
Test all pockets outside the assembly; a nut should slide to the stop,
start by hand and not spin. Do not force a stuck nut or tighten to failure.

**Acoustic seal.** Tape over the outer grille seam made a significant
audible improvement on the first bell. This revision clamps a continuous
ring at that seam, not under the speaker cone. Try **one metric O-ring,
58 mm inside diameter x 1.5 mm cross-section** (61 mm outside diameter);
[example stock size, N1.50X058](https://www.theoringstore.com/store/index.php?main_page=product_info&products_id=22958).
No adhesive or laser is needed. The proposed [AS568-128](https://www.nationalrubber.com/product-catalog/product/AS568-128)
is 37.77 mm ID x 2.62 mm section and is too small for this interface.

The mouth-facing shell groove is ID58 / OD62.2 x 1.2 mm deep. The carrier
face seats against solid stops at Z2.0: nominal axial squeeze is 0.3 mm
(20%), not a change to speaker or board height. A DIY alternative is a
single unbroken ring knife-cut from soft closed-cell foam, **ID58.4 /
OD61.8 mm, 1.5 mm total including any one-sided adhesive**. Attach only
to the groove floor, never both service faces. Use one seal, not both.
Seat the carrier evenly; if it rocks, the ring rolls or seating needs
heavy screw force, stop and inspect the seat rather than applying torque.
Compare the same note with/without the gasket at unchanged volume and mic
position. Compression, sound change and rattle are not yet measured.

**USB-C.** With the grille down, **up is +Z toward the handle**. The aperture
centre rises from Z23.25 to **23.45 mm**; its 9.6 x 3.2 mm throat gives the
old centred metal-nose gauge room even after the nudge. A **13.4 x 6.8 mm**
shoulder recess moves the effective housing face 0.40 mm closer to X6.
The nominal receptacle mouth is now 0.95 mm behind it (was 1.35). The
under-connector support remains on the carrier. Try the same cable on the
bare board and in the shell: compare seating depth, rubbing edge, shoulder
contact and easy withdrawal. The CAD check uses a 13.0 x 6.4 mm shoulder;
your plug is not measured. Neither a USB connection nor a clear nose
approach alone proves full seating.

**Assembly and cell.** With the shell empty, fit the handle and its washer
and fit the three shell nuts. Assemble **speaker → yoke → PCBA** outside
the shell. Fit two carrier nuts for the yoke and two yoke nuts for the
board. Secure the board with the two washers under the M2x6 heads on the
battery-clip side. The owner recalls that a washer worked without the old
cradle; check that each washer bears only on the mounting land, the board
is flat, and the screws neither bottom out nor foul the speaker. Connect
J1 before inserting the cartridge; keep the two wires off the cone and
away from the seal. With USB unplugged, insert straight toward the handle,
align X6 with the fixed surround, and install the three M2x8 front screws.
Reverse for service; remove loose hardware before putting a cell near the
assembly.

Test clip-only retention first with a **nonconductive, mass-matched cell
dummy** through inversion, normal strike and rebound. Check cell wrap,
clips, exposed fasteners, insulation and lead clearance; do not infer drop
or electrical safety from a normal strike. The printed shell is not a
substitute for isolation of cell negative. See the [battery gates](../../../docs/build-a-handbell.md#battery-and-safety-gates).

**Future board only:** consider a PCB-rated threaded M2 standoff on the
battery side, with the screw entering from the speaker adapter. For a respin,
compare solder-on and manufacturer-approved installation methods, land/hole
and copper keepouts, clip and cell clearance, assembly tooling, pull-out and
anti-rotation before selecting hardware. Do not drill the assembled six-layer
board, press an ordinary sheet-metal PEM into FR-4, or fit an insert to this set.

## CAD and limits

[FreeCAD assembly](k2-fit.FCStd) · individual STEP: [shell](shell.step),
[handle](black-handle.step), [carrier](flush-carrier.step), [yoke](yoke.step)
· [source-bound completion report](completion.json) · [generator](build.py).
Rebuild with `python .\build.py` in this directory on the documented Windows
FreeCAD 1.1.3 installation. A fresh completion marker is required before
exports replace the previous set.

The generator takes the old measured speaker, full nominal contact solids
and body envelopes from the preserved assembly. It matches the six-layer
outline and mounts, then repositions the fitted bodies from the actual board
footprints (not render meshes or CPL body centres). The MH2 post has local
clearance for the relocated Y1/C2/C3 envelopes, retaining a continuous top
bearing annulus. J1 uses the ACHL header bounding box plus a conservative
mated-plug reservation and straight lead space along both board-Y directions;
verify the real lead bend and unplugging access. The reported cartridge
positions are discrete checks, not a continuous insertion proof. Body heights,
contact spring deflection, V-score burrs, real screw loads, as-printed
dimensions and cable behaviour still need bench checks.

The structural parts and generator are original project mechanics. The
assembly contains adapted electronics and retains their [CC BY-SA 3.0
license](../../../hardware/handbell/iterations/printed-bell-six-layer-review/LICENSE.txt)
and [source credits](../../../hardware/handbell/iterations/printed-bell-six-layer-review/NOTICE.md);
the root MIT license does not relicense that hardware.
