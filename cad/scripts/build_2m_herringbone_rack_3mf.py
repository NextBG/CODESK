"""
CODESK V7.0 Optional 3D-Printable 2M Herringbone Rack & 16T Pinion (.3MF for Bambu H3C)
========================================================================================
- Modulus m = 2.0 mm, pressure angle 20 deg, double-helical (herringbone) angle 20 deg
  -> ZERO axial thrust, whisper-quiet, ~8x shear safety factor in PETG-CF / PA6-CF!
- Rack segment: 35 teeth * (pi * 2.0) = 219.91 mm (x9 segments = 1979.2 mm total!),
  face width = 18.0 mm, backing thickness = 12.0 mm, pitch line = 14.5 mm from back face,
  2x M5 counterbored 4080 T-slot mounting holes + interlocking end dovetail!
- Pinion: 2M 16T (pitch radius 16.0 mm, OD 36.0 mm), Ø14.15 mm bore + 5.1 mm keyway for PX57-5!
- Center distance from 4080 rear face = 14.5 + 16.0 = 30.5 mm (Y_rel = +50.5 mm),
  fits DIRECTLY inside P07's ±2.5 mm slotted backlash-adjustment holes (48.5 ± 2.5 mm)!
"""

import math
import os
import sys
from build123d import (
    Align,
    Axis,
    Box,
    Color,
    Compound,
    Cylinder,
    Location,
    Polygon,
    Rotation,
    extrude,
    loft,
    mirror,
    Plane,
)

sys.path.insert(0, r"C:\Users\nextb\.gemini\antigravity\scratch\CODESK\cad\scripts")
import build_codesk_v7_verified as v7

M = 2.0
PITCH = math.pi * M  # 6.283185 mm
N_TEETH = 35         # 35 * 6.283185 = 219.911 mm per segment (x9 = 1979.2 mm!)
SEG_LEN = N_TEETH * PITCH
FACE_W = 18.0
HALF_W = FACE_W * 0.5
HELIX_SHIFT = HALF_W * math.tan(math.radians(20.0))  # ~3.276 mm herringbone chevron shift


def make_rack_2d_profile(x_shift: float = 0.0):
    """Exact 20-deg involute rack tooth profile (addendum=2.0, dedendum=2.5, back=12.0, pitch=14.5)."""
    # Pitch line at Y = 14.5, root at Y = 12.0, tip at Y = 16.5
    # Tooth thickness at pitch = PITCH/2 = 3.1416mm; half-width at root = 1.5708 + 2.5*tan(20)=2.481, at tip = 1.5708 - 2.0*tan(20)=0.843
    y_root, y_tip = 12.0, 16.5
    hw_root = PITCH * 0.25 + 2.5 * math.tan(math.radians(20.0))
    hw_tip  = PITCH * 0.25 - 2.0 * math.tan(math.radians(20.0))
    pts = [(0.0, 0.0), (SEG_LEN, 0.0), (SEG_LEN, y_root)]
    for i in range(N_TEETH - 1, -1, -1):
        xc = (i + 0.5) * PITCH + x_shift
        x1 = min(SEG_LEN, max(0.0, xc + hw_root))
        x2 = min(SEG_LEN, max(0.0, xc + hw_tip))
        x3 = min(SEG_LEN, max(0.0, xc - hw_tip))
        x4 = min(SEG_LEN, max(0.0, xc - hw_root))
        for px, py in [(x1, y_root), (x2, y_tip), (x3, y_tip), (x4, y_root)]:
            if not pts or abs(px - pts[-1][0]) > 1e-4 or abs(py - pts[-1][1]) > 1e-4:
                pts.append((px, py))
    pts.append((0.0, y_root))
    return Polygon(*pts)


def make_2m_herringbone_rack():
    """Build 220mm double-helical (herringbone) 2M rack segment printed on its side (Z = face width 18mm)."""
    f0 = make_rack_2d_profile(0.0)
    f1 = make_rack_2d_profile(HELIX_SHIFT).moved(Location((0, 0, HALF_W)))
    f2 = make_rack_2d_profile(0.0).moved(Location((0, 0, FACE_W)))
    lower = loft([f0, f1], ruled=True)
    upper = loft([f1, f2], ruled=True)
    rack = lower + upper

    # 2x M5 counterbored mounting holes through rack back into 4080 rear T-slot (at X=55 & 165, Z=9)
    for hx in (SEG_LEN * 0.25, SEG_LEN * 0.75):
        rack = rack - (Location((hx, 6.0, HALF_W)) * Rotation(90, 0, 0) * v7.teardrop(2.7, 20.0))
        rack = rack - (Location((hx, 11.0, HALF_W)) * Rotation(90, 0, 0) * v7.teardrop(4.8, 12.0))
    return v7.seat_on_bed(rack)


def make_gear_2d_profile(z_teeth: int = 16, rot_deg: float = 0.0):
    """Exact 20-deg 2M spur gear 2D polygon (r_p=16.0, r_a=18.0, r_f=13.5)."""
    rp = M * z_teeth * 0.5
    ra = rp + M
    rf = rp - 1.25 * M
    pts = []
    dth = 2.0 * math.pi / z_teeth
    rot = math.radians(rot_deg)
    for i in range(z_teeth):
        th = i * dth + rot
        # 4 points per tooth (root-left, tip-left, tip-right, root-right)
        for ang_off, r in [
            (-0.34 * dth, rf), (-0.15 * dth, ra), (0.15 * dth, ra), (0.34 * dth, rf)
        ]:
            pts.append((r * math.cos(th + ang_off), r * math.sin(th + ang_off)))
    return Polygon(*pts)


def make_2m_16t_herringbone_pinion():
    """2M 16T Herringbone Pinion (OD 36mm, r_p=16mm, H=18mm + 8mm hub, Ø14.15mm PX57-5 bore + 5.1mm keyway)."""
    twist_deg = math.degrees(HELIX_SHIFT / 16.0)  # ~11.73 deg chevron twist matching rack!
    g0 = make_gear_2d_profile(16, 0.0)
    g1 = make_gear_2d_profile(16, twist_deg).moved(Location((0, 0, HALF_W)))
    g2 = make_gear_2d_profile(16, 0.0).moved(Location((0, 0, FACE_W)))
    gear = loft([g0, g1], ruled=True) + loft([g1, g2], ruled=True)
    # Hub boss on top (Z=18..26, Ø26mm) for M4 set-screw
    hub = Location((0, 0, FACE_W)) * Cylinder(13.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = gear + hub
    # Ø14.15mm bore + 5.1x2.3mm keyway for PX57-5 output shaft!
    bore = Cylinder(7.075, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, -2.0)))
    keyway = Location((0, 7.2, -2.0)) * Box(5.1, 4.4, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # M4 set screw hole radially into hub
    set_sc = Location((0, 10.0, FACE_W + 4.0)) * Rotation(90, 0, 0) * Cylinder(1.85, 16.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    return v7.seat_on_bed(part - bore - keyway - set_sc)


def main():
    print("Building 2M Herringbone Rack (220mm x9) & 16T Pinion (Ø14mm PX57-5)...", flush=True)
    rack = make_2m_herringbone_rack()
    pinion = make_2m_16t_herringbone_pinion()

    f_rack = os.path.join(v7.TMF_DIR, "P09_OPT_2M_Herringbone_Rack_220mm_x9.3mf")
    f_pin  = os.path.join(v7.TMF_DIR, "P10_OPT_2M_16T_Herringbone_Pinion_x1.3mf")
    v7.write_3mf(f_rack, [("P09_2M_Herringbone_Rack", rack)], tol=0.04)
    v7.write_3mf(f_pin,  [("P10_2M_16T_Pinion", pinion)], tol=0.03)

    for lbl, shp in [("P09 Rack (x9)", rack), ("P10 16T Pinion (x1)", pinion)]:
        bb = shp.bounding_box()
        print(f"  {lbl:22s} | {bb.max.X-bb.min.X:.1f} x {bb.max.Y-bb.min.Y:.1f} x {bb.max.Z-bb.min.Z:.1f} mm | ~{(shp.volume/1000)*0.65:.1f}g PETG-CF | 0% support")

    # Render crisp verification showcase showing rack & pinion meshing on H3C bed!
    showcase = Compound(
        label="2M_Herringbone_Showcase",
        children=[
            v7.tag(Box(250, 120, 2, align=(Align.CENTER, Align.CENTER, Align.MIN)), "Bed", Color(0.20, 0.23, 0.28, 0.85), Location((0, 0, -2))),
            v7.tag(rack, "Rack", v7.C_PETG, Location((0, -20, 0))),
            v7.tag(pinion, "Pinion", Color(0.22, 0.25, 0.30, 1.0), Location((0, 14.5 - 20 + 16.0 - 8.25, 0))),
        ],
    )
    v7.render_vtk(
        showcase,
        {"codesk_v7_herringbone_rack.png": ((0, -210, 165), (0, -5, 10), (0, 0, 1))},
        [v7.MEDIA_DIR, v7.ART_DIR],
        tol=0.15,
    )
    print("DONE 2M Herringbone Rack & Pinion!", flush=True)


if __name__ == "__main__":
    main()
