# First-build follow-up: try one M2 joint before reprinting the bell

**December 2 result:** the owner printed both stations; both worked, and A
handled more torque by feel. The [four-part K2 fit revision](../2026-12-02-k2-fit/README.md)
uses A. The original coupon and pre-test evidence follow unchanged.

**Original test: print only the [front-lug coupon (STL)](INERT-front-lug-coupon.stl).**
It is a freestanding test of two nut pockets with the existing M2 hardware,
not a replacement part. The first bell combined [September 24 four-layer
CAD (`d2a098b0`)](../2026-09-13-printed-bell/imu-four-layer-review/extended-run/)
with the [JLCPCB six-layer board (`2f738ccb`)](../../../hardware/handbell/iterations/printed-bell-six-layer-review/).
Neither source has been changed. There is no new six-layer assembly or print set yet.

## What happened on the first build

Owner report, November 30; one assembled bell, not dimensional or acoustic measurements:

| Interface | As assembled |
|---|---|
| Fasteners | Sturdy once assembled. Nuts often stopped short in the side slots; stray strands joined floor to roof. Most screw holes contained material and needed clearing or enlarging, with little solid plastic around them. Similar difficulty across joints; use a front M2 shell lug first. Creality Print 7.2, default K2 settings; actual support generation and printed dimensions unknown. |
| USB-C | Difficult to seat a cable through the assembled enclosure. The owner suspects the plastic shoulder contacted near the shelf; the contact point and the cable dimensions are not established. |
| Speaker | Cupping the grille perimeter made it sound almost twice as loud to the listener, less hollow and stronger in the lows. This is not a measured SPL change or proof of a particular leak. |
| Battery | The cell felt secure in the two board clips. The normal strike pushes its mass toward the board. The owner would prefer not to assemble a second printed holder. |

## K2 coupon: one print, two options

The old shell lug had an AF4.2 x 1.9 mm pocket for a nominal AF4 x 1.6 mm nut
and a 2.2 mm through-hole. The coupon keeps its 3.7 mm load-bearing floor and
3.3 mm entry-face-to-screw-axis distance. Both stations have a flared entrance,
opposing flats, a positive end stop, and 2.1 mm height at the guide flats.
The roof rises at 45 degrees across the straight guide, leaving a 1.6 mm
bridge at the ridge instead of a flat ceiling spanning the nut. No sacrificial
skin is modelled in either bore.

| Station | How to identify it | Guide across flats | Screw through-hole |
|---|---|---:|---:|
| A | Clipped back corner | 4.35 mm | 2.4 mm |
| B | Square back corner | 4.45 mm | 2.6 mm |

1. Import at **100%, mm**, flat base on the bed as supplied, screw axes vertical.
   The whole piece is 9.6 x 15.2 x 8.2 mm. Use the same filament, nozzle and
   K2 material profile as the shell. For this coupon turn **supports off**;
   start with **four wall loops** rather than relying on sparse infill around
   the bore. Leave XY compensation at its previous setting. In layer preview
   verify that both bores are open, the pocket floors are solid around them,
   and the slots have no support or infill inside. This is a starting setup
   for the coupon, **not** a global support-off recipe for the shell.
2. With no nut installed, pass the M2x8 screw through each bore from the
   bed face. It should slide, not cut its own thread. Then push a real nut,
   flats parallel to the guide, into each entrance to the stop. It should
   seat by fingertip, without pliers, drilling or picking out strands.
3. Start the screw by hand from below, snug lightly, undo it and repeat.
   Record **A / B / neither**, and separately whether the bore dragged, the
   nut stopped short, the threads missed or the nut spun. Prefer the tighter
   station that passes. If neither passes, note the first failure instead
   of forcing it or reprinting the full bell.

This tests fit with access to the slot, not the strength or accessibility
of a curved shell lug. Before transferring the winner, check in-shell
finger/tool access, nut retention during inversion/service (no loose metal
near the board), boss perimeters, clamp thickness, exterior skin, and the
actual slice under the elevated lug. Don't transfer an M2 allowance to the
M4 handle joint without a separate check.

[STEP](front-lug-coupon.step) · [FreeCAD builder](build_lug_coupon.py) ·
[completion / fit report](completion.json). To reproduce on the documented
Windows FreeCAD 1.1.3 install, run `python .\build_lug_coupon.py` from this
directory. It publishes only after a fresh isolated run: one valid solid,
nominal nut insertion and bore clear, a 30-degree turned nut blocked, STEP
round-trip and a single closed STL. No printer result is implied.

## USB: board location checked; physical seating still open

The six-layer KiCad file places X6 (HRO TYPE-C-31-M-12) at `(100, 77.18)`,
F, 180 degrees; MH1/MH2 are `(110, 115.7)` and `(90, 84.3)` mm. Subtract
the `(100, 100)` board datum: all three match the [printed model's placement
snapshot](../2026-09-13-printed-bell/imu-four-layer-review/extended-run/placement-snapshot.json)
(180 and -180 are the same pose). There is **no nominal in-plane connector
shift relative to the mounts** to correct. This does not measure board
seating height, as-soldered position, tilt, or print distortion.

The [old fit report, `usb` and `assembly_paths`](../2026-09-13-printed-bell/imu-four-layer-review/extended-run/fit-report.json)
has a 9.2 x 3.1 mm aperture centered at X0/Z23.25. Around the assumed
8.8 x 2.6 mm metal nose that leaves **0.20 mm per side and 0.25 mm top/bottom**.
The front face of the bezel (Y -29.25) is **1.35 mm ahead of the nominal
receptacle mouth** (Y -27.90); the conservative front body bound (-28.05)
is not the mouth. The tested nose stopped at the mouth: the model did not
insert it or include its shoulder. A centered opening can still stop a
cable short.

For the next USB check, use one cable that seats fully on the bare board.
Compare how much metal remains exposed bare versus assembled and which
face touches first; measure shoulder width/height and exposed nose length.
Use those dimensions for a carrier/bezel section with the lower shelf and
the full insertion **and withdrawal** path. Try a local shoulder recess
or lead-in if warranted, keeping the support under X6. Do not shift the
PCB, use a V-scored ear as a datum, or assume enlarging the shell channel
will fix a collision with the carrier.

## Seal and cell: two decisions independent of the coupon

- **Isolate the sound change before changing the grille pattern.** At the
  same modest playback level, same note, bell position and listening or mic
  position, compare bare / removable tape over **only the stationary
  carrier-to-shell seam** / tape removed, without cupping the bell or
  covering any grille slots. The CAD allows 0.3 mm nominal radial clearance
  at the register; a sliding fit isn't an acoustic seal. If taping reproduces
  the change, try a removable, continuous closed-cell face gasket with a
  compression stop. Separately check the rigid speaker rim-to-carrier seat:
  rear sound leaking to the front can weaken bass. Keep the cone, surround,
  vents and leads clear; account for compressed gasket thickness so the yoke
  and PCB do not shift. Don't seal the battery compartment to test this.
  A later response model could sweep assumed driver resonance, Q, equivalent
  compliance volume, net rear volume and leakage; it would be a sensitivity
  study, not a predicted response of this speaker.
- **Evaluate clip-only retention, not deletion of every cradle function.**
  The existing cradle and its screws also clamp the PCBA; retain that load
  path with insulating clamps or spacers if the cradle/cover go. Keep both
  Keystone 254 contact envelopes, insulation from fasteners and protection
  against a loose nut bridging the cell. Nonconductive plastic does not
  keep a displaced cell away from exposed metal. Check service access,
  rebound, inversion and off-axis motion with a nonconductive, mass-matched
  dummy before accepting the change. The integrated revision also needs
  the mated J1 ACHLR-02V-S and wire exit, not just the unmated header.
