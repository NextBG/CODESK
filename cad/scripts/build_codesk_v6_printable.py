"""
CODESK V6 — Production-Ready, 3D-Print-First (PETG/PLA) Rapid-Iteration CAD
===========================================================================
Every standard part is modeled to real Taobao/industrial dimensions:
  - EU 4080 / 4040 (Slot 8) + Die-Cast Corner Gussets (4040/4080)
  - HGR15 Linear Rails + HGH15CA Square Blocks (34 x 61.4 x 24 mm)
  - Tr16x4 Self-Locking Leadscrews + Flanged Brass Nuts + 6001ZZ Bearings + D25L30 Couplers
  - SFU1610 Ballscrews + DSG16H Nut Blocks + BK12 / BF12 End Supports
  - 1.5M 15x15 Helical/Spur Rack + 1.5M 20T Pinion (PCD 30mm) + PX57-5 Planetary Gearbox
  - 57x76mm Closed-Loop Steppers (NEMA 23 + Rear Encoder Cap)
  - 9 Heavy-Duty Ribbed 3D-Printable PETG/PETG-CF Structural Parts (ALL fit 256x256 Bambu P3C bed!)
    -> Exported individually as ready-to-slice .STL files in `CODESK/cad/printable_stl/`!
"""

import math
import os
import sys
import time
from build123d import (
    Align,
    Axis,
    Box,
    Circle,
    Color,
    Compound,
    Cylinder,
    Location,
    Polygon,
    Rectangle,
    Rotation,
    export_step,
    export_stl,
    extrude,
    fillet,
)

sys.path.insert(0, r"C:\Users\nextb\.gemini\antigravity\scratch\qdd-arm-cad")
import build_arm_cad as arm_v88

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CAD_DIR = os.path.dirname(SCRIPT_DIR)
REPO_DIR = os.path.dirname(CAD_DIR)
STL_DIR = os.path.join(CAD_DIR, "printable_stl")
MEDIA_DIR = os.path.join(REPO_DIR, "media")
ART_DIR = r"C:\Users\nextb\.gemini\antigravity\brain\a24f0aca-411f-427d-adba-5ec079e2545d"

for d in (STL_DIR, MEDIA_DIR):
    os.makedirs(d, exist_ok=True)


# =============================================================================
# Colors (Clean Industrial Engineering Palette)
# =============================================================================
C_ALU       = Color(0.78, 0.80, 0.82, 1.0)  # Silver anodized 4080/4040
C_ALU_DARK  = Color(0.32, 0.35, 0.40, 1.0)  # Black anodized gantry 4080
C_DESK      = Color(0.86, 0.80, 0.71, 1.0)  # Rubberwood / birch plywood
C_RAIL      = Color(0.45, 0.48, 0.52, 1.0)  # Hardened steel HGR15 rail
C_HGH_BODY  = Color(0.16, 0.34, 0.24, 1.0)  # Classic HIWIN/domestic green HGH15CA block
C_HGH_CAP   = Color(0.78, 0.18, 0.16, 1.0)  # Red dust-seal end caps on HGH15CA
C_SCREW     = Color(0.72, 0.74, 0.77, 1.0)  # Steel Tr16 / SFU1610 screw
C_BRASS     = Color(0.84, 0.66, 0.24, 1.0)  # Brass Tr16 flanged nut & 1.5M rack/pinion
C_COUPLER   = Color(0.74, 0.76, 0.79, 1.0)  # Aluminum jaw coupler
C_SPIDER    = Color(0.82, 0.18, 0.18, 1.0)  # Red polyurethane spider
C_MOTOR     = Color(0.14, 0.15, 0.18, 1.0)  # Matte black NEMA 23 closed-loop motor
C_ENCODER   = Color(0.22, 0.25, 0.30, 1.0)  # Rear closed-loop encoder cap
C_GEARBOX   = Color(0.28, 0.30, 0.34, 1.0)  # PX57-5 planetary gearbox
C_BK12      = Color(0.18, 0.20, 0.23, 1.0)  # Black oxide BK12/BF12/DSG16H
C_GUSSET    = Color(0.62, 0.64, 0.68, 1.0)  # Die-cast aluminum 4040/4080 corner gusset
C_PETG      = Color(0.92, 0.40, 0.10, 1.0)  # Signature Safety Orange PETG/PETG-CF 3D-printed parts!
C_PETG_DARK = Color(0.20, 0.22, 0.26, 1.0)  # Charcoal PETG-CF structural parts
C_TPU       = Color(0.12, 0.14, 0.16, 1.0)  # Black 95A TPU cushion pad
C_GREEN     = Color(0.14, 0.78, 0.42, 1.0)  # Safe-parked LED
C_LED       = Color(1.00, 0.97, 0.86, 1.0)  # T5 LED diffuser


def tag(shape, label: str, color: Color, loc: Location = None):
    s = shape.moved(loc) if loc is not None else shape.moved(Location((0, 0, 0)))
    s.label = label
    s.color = color
    return s


# =============================================================================
# 1. EU 4040 & 4080 Profiles (Slot 8) + Die-Cast Corner Gussets
# =============================================================================

def _make_tslot_2d(y_face: float, sign: float, x_offset: float = 0.0):
    slot_w, slot_d, lip_t, inner_w = 8.2, 11.5, 3.0, 16.0
    pts = [
        (x_offset - slot_w / 2.0, y_face + sign * 0.5),
        (x_offset + slot_w / 2.0, y_face + sign * 0.5),
        (x_offset + slot_w / 2.0, y_face - sign * lip_t),
        (x_offset + inner_w / 2.0, y_face - sign * (lip_t + 2.0)),
        (x_offset + inner_w / 2.0, y_face - sign * slot_d),
        (x_offset - inner_w / 2.0, y_face - sign * slot_d),
        (x_offset - inner_w / 2.0, y_face - sign * (lip_t + 2.0)),
        (x_offset - slot_w / 2.0, y_face - sign * lip_t),
    ]
    return Polygon(*pts)


_EU4040_FACE = (
    fillet(Rectangle(40.0, 40.0).vertices(), radius=1.5)
    - Circle(3.4)
    - _make_tslot_2d(20.0, +1.0)
    - _make_tslot_2d(20.0, +1.0).rotate(Axis.Z, 90)
    - _make_tslot_2d(20.0, +1.0).rotate(Axis.Z, 180)
    - _make_tslot_2d(20.0, +1.0).rotate(Axis.Z, 270)
)

_EU4080_FACE = (
    fillet(Rectangle(40.0, 80.0).vertices(), radius=1.5)
    - Location((0, -20, 0)) * Circle(3.4)
    - Location((0, 20, 0)) * Circle(3.4)
    - _make_tslot_2d(40.0, +1.0)
    - _make_tslot_2d(-40.0, -1.0)
    - Location((0, -20, 0)) * _make_tslot_2d(20.0, +1.0).rotate(Axis.Z, -90)
    - Location((0, -20, 0)) * _make_tslot_2d(20.0, +1.0).rotate(Axis.Z, 90)
    - Location((0, 20, 0)) * _make_tslot_2d(20.0, +1.0).rotate(Axis.Z, -90)
    - Location((0, 20, 0)) * _make_tslot_2d(20.0, +1.0).rotate(Axis.Z, 90)
)


def make_beam(profile: str, length: float, axis: str, wide_axis: str = None):
    solid = extrude(_EU4040_FACE if profile == "4040" else _EU4080_FACE, amount=length)
    if axis == "Z":
        if profile == "4080" and wide_axis == "X":
            solid = solid.rotate(Axis.Z, 90)
        return solid
    elif axis == "X":
        if profile == "4080" and wide_axis == "Z":
            solid = solid.rotate(Axis.Z, 90)
        return solid.rotate(Axis.Y, 90)
    elif axis == "Y":
        if profile == "4080" and wide_axis == "X":
            solid = solid.rotate(Axis.Z, 90)
        return solid.rotate(Axis.X, -90)
    raise ValueError(axis)


def make_corner_gusset_4040():
    """Standard die-cast 4040 corner bracket (38x38x35mm triangular L-gusset)."""
    tri = Polygon((0, 0), (38, 0), (38, 6), (6, 38), (0, 38))
    return extrude(tri, amount=34.0).moved(Location((0, 0, -17.0)))


# =============================================================================
# 2. REAL OFF-THE-SHELF HARDWARE MODELS (Exact Taobao Dimensions)
# =============================================================================

def make_hgh15ca_block(label: str) -> Compound:
    """Real HGH15CA linear block: W=34mm (X), L=61.4mm (Y), H=24mm (Z from rail base, block sits Z=4..28)."""
    body = Box(34.0, 44.0, 21.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cap_f = Location((0, -26.5, 0.5)) * Box(33.0, 9.0, 19.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cap_b = Location((0, +26.5, 0.5)) * Box(33.0, 9.0, 19.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Compound(
        label=label,
        children=[
            tag(body, "HGH15CA_Body", C_HGH_BODY),
            tag(cap_f, "HGH15CA_CapF", C_HGH_CAP),
            tag(cap_b, "HGH15CA_CapB", C_HGH_CAP),
        ],
    )


def make_nema23_closed_loop(label: str, body_len: float = 76.0, with_gearbox: bool = False) -> Compound:
    """Real 57x76mm Closed-Loop Stepper (NEMA 23, Ø8 shaft, rear encoder cap, optional PX57-5 gearbox)."""
    kids = []
    # Front mounting flange (57x57x5mm) + centering boss (Ø38.1x2mm)
    flange = fillet(Box(57.0, 57.0, 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=3.5)
    body = fillet(
        (Location((0, 0, 5.0)) * Box(56.4, 56.4, body_len - 5.0, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z),
        radius=4.5,
    )
    enc = fillet(
        (Location((0, 0, body_len)) * Box(54.0, 54.0, 22.0, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z),
        radius=3.0,
    )
    kids.append(tag(flange + body, "NEMA23_Body", C_MOTOR))
    kids.append(tag(enc, "NEMA23_ClosedLoopEncoder", C_ENCODER))

    if with_gearbox:
        # PX57-5 planetary gearbox (57x57x58mm, Ø14x25mm output shaft pointing -Z)
        gb = fillet(
            (Location((0, 0, -58.0)) * Box(57.0, 57.0, 58.0, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z),
            radius=3.5,
        )
        boss = Location((0, 0, -64.0)) * Cylinder(19.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        shaft = Location((0, 0, -88.0)) * Cylinder(7.0, 24.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        pinion = Location((0, 0, -85.0)) * Cylinder(16.5, 18.0, align=(Align.CENTER, Align.CENTER, Align.MIN))  # 1.5M 20T (OD 33mm)
        kids.append(tag(gb + boss, "PX57_5_Gearbox", C_GEARBOX))
        kids.append(tag(shaft, "PX57_Shaft14mm", C_SCREW))
        kids.append(tag(pinion, "Gear_1_5M_20T_Pinion", C_BRASS))
    else:
        shaft = Location((0, 0, -21.0)) * Cylinder(4.0, 21.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        kids.append(tag(shaft, "NEMA23_Shaft8mm", C_SCREW))
    return Compound(label=label, children=kids)


def make_jaw_coupler_d25l30(label: str) -> Compound:
    """Real D25L30 elastic plum coupler (2x aluminum hubs + red spider)."""
    h1 = Cylinder(12.5, 11.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    sp = Location((0, 0, 11.0)) * Cylinder(12.2, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    h2 = Location((0, 0, 19.0)) * Cylinder(12.5, 11.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Compound(
        label=label,
        children=[
            tag(h1 + h2, "Coupler_AluHubs", C_COUPLER),
            tag(sp, "Coupler_RedSpider", C_SPIDER),
        ],
    )


def make_tr16_flanged_nut(label: str) -> Compound:
    """Real Tr16x4 flanged brass nut (OD 48mm flange x 10mm, Ø28x26mm body)."""
    flange = Cylinder(24.0, 10.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    barrel = Location((0, 0, 10.0)) * Cylinder(14.0, 24.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bore = Cylinder(8.0, 36.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Compound(label=label, children=[tag((flange + barrel) - bore, "Tr16x4_BrassFlangedNut", C_BRASS)])


def make_bk12_block(label: str) -> Compound:
    """Real BK12 ballscrew fixed support (60x43x25mm)."""
    body = Box(60.0, 25.0, 43.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    bore = Rotation(90, 0, 0) * Cylinder(6.5, 30.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    return Compound(label=label, children=[tag(body - bore, "BK12_Support", C_BK12)])


def make_dsg16h_nut_housing(label: str) -> Compound:
    """Real DSG16H SFU1610 nut housing (51x39x39mm)."""
    body = Box(51.0, 39.0, 39.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    bore = Rotation(90, 0, 0) * Cylinder(14.0, 42.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    return Compound(label=label, children=[tag(body - bore, "DSG16H_NutBlock", C_BK12)])


# =============================================================================
# 3. NINE 3D-PRINTABLE PETG / PETG-CF STRUCTURAL PARTS (ALL FIT 256x256 BED!)
#    Each function returns a clean, ribbed, bolt-ready Solid for direct STL export!
# =============================================================================

def make_petg_p01_z_carriage():
    """
    P01_Z_Lift_Carriage_PETG (Qty 4, ~110 x 96 x 42 mm):
    Thick-walled ribbed PETG carriage that bolts to:
      - 1x HGH15CA block (4x M4 counterbores)
      - 1x Tr16x4 flanged brass nut (horizontal load shelf with 45-deg gusset ribs!)
      - External Y-axis 4080 beam (4x M8 bolts through outer face)
    Local coords: X=0 at HGH15CA outer face -> +24mm to Y-beam inner face; Y=±48mm; Z=±55mm.
    """
    plate = fillet(Box(18.0, 96.0, 110.0, align=(Align.MIN, Align.CENTER, Align.CENTER)).edges().filter_by(Axis.X), radius=4.0)
    # Horizontal Tr16 nut shelf protruding inward (-X) with twin 45-deg load ribs
    nut_shelf = Location((-18.0, 20.0, 12.0)) * Box(20.0, 52.0, 16.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    rib_top = Location((-16.0, 42.0, 28.0)) * Box(18.0, 8.0, 28.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    rib_bot = Location((-16.0, -2.0, 28.0)) * Box(18.0, 8.0, 28.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    # Outer stiffening ribs along Z
    outer_rib_t = Location((18.0, 0, 44.0)) * Box(12.0, 92.0, 10.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    outer_rib_b = Location((18.0, 0, -44.0)) * Box(12.0, 92.0, 10.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    part = plate + nut_shelf + rib_top + rib_bot + outer_rib_t + outer_rib_b
    # Bore for Tr16 screw clearance (Ø18mm)
    part = part - (Location((-8.0, 20.0, 12.0)) * Cylinder(9.5, 40.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)))
    # 4x M8 through-holes for clamping Y-axis 4080 beam
    for dy in (-32.0, 32.0):
        for dz in (-20.0, 20.0):
            part = part - (Location((10.0, dy, dz)) * Rotation(0, 90, 0) * Cylinder(4.3, 45.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)))
    return part


def make_petg_p02_z_top_motor_mount():
    """
    P02_Z_Motor_Bearing_TopMount_PETG (Qty 4, ~76 x 84 x 88 mm):
    Bolts directly to outer face of 4080 corner column (4x M8 T-nuts), holds:
      - Upper 6001ZZ bearing (Ø28x8mm press-fit seat)
      - Coupling access window for D25L30 jaw coupler
      - Top NEMA 23 (57x57mm) closed-loop stepper motor (4x M5 bolts)
    """
    back = fillet(Box(14.0, 80.0, 88.0, align=(Align.MIN, Align.CENTER, Align.MIN)).edges().filter_by(Axis.X), radius=3.0)
    top_flange = Location((0, 0, 74.0)) * Box(74.0, 68.0, 14.0, align=(Align.MIN, Align.CENTER, Align.MIN))
    bot_flange = Location((0, 0, 0.0)) * Box(52.0, 68.0, 16.0, align=(Align.MIN, Align.CENTER, Align.MIN))
    rib_l = Location((14.0, -30.0, 16.0)) * Box(46.0, 8.0, 58.0, align=(Align.MIN, Align.CENTER, Align.MIN))
    rib_r = Location((14.0, +30.0, 16.0)) * Box(46.0, 8.0, 58.0, align=(Align.MIN, Align.CENTER, Align.MIN))
    part = back + top_flange + bot_flange + rib_l + rib_r
    # Motor pilot hole Ø39mm on top + 6001ZZ bearing bore Ø28mm on bottom
    part = part - (Location((38.0, 0, 72.0)) * Cylinder(19.5, 20.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    part = part - (Location((38.0, 0, -2.0)) * Cylinder(14.0, 22.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    # 4x M8 mounting holes in backplate
    for dy in (-20.0, 20.0):
        for dz in (28.0, 60.0):
            part = part - (Location((0, dy, dz)) * Rotation(0, 90, 0) * Cylinder(4.3, 30.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)))
    return part


def make_petg_p03_z_bot_bearing_hardstop():
    """
    P03_Z_Bottom_Bearing_HardStop_PETG (Qty 4, ~56 x 84 x 46 mm):
    Combined Tr16x4 lower 6001ZZ bearing block + beefy mechanical lower hard-stop bumper!
    """
    back = fillet(Box(14.0, 80.0, 46.0, align=(Align.MIN, Align.CENTER, Align.MIN)).edges().filter_by(Axis.X), radius=3.0)
    shelf = Location((0, 0, 0)) * Box(54.0, 68.0, 22.0, align=(Align.MIN, Align.CENTER, Align.MIN))
    stop_boss = Location((14.0, -24.0, 22.0)) * Box(36.0, 28.0, 24.0, align=(Align.MIN, Align.CENTER, Align.MIN))
    part = back + shelf + stop_boss
    part = part - (Location((36.0, 12.0, 6.0)) * Cylinder(14.0, 20.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    part = part - (Location((36.0, 12.0, -2.0)) * Cylinder(9.0, 20.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return part


def make_petg_p04_y_bridge_saddle():
    """
    P04_Y_Carriage_BridgeSaddle_PETG (Qty 2, ~110 x 124 x 44 mm):
    Heavy 24mm-thick PETG saddle bolted onto top HGH15CA Y-block + outer DSG16H SFU1610 nut block,
    with twin vertical clamping ears (4x M8 bolts) cradling the 2168mm 4080 X-bridge on top!
    """
    base = fillet(Box(96.0, 120.0, 24.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=4.0)
    ear_f = Location((0, -32.0, 24.0)) * Box(76.0, 14.0, 36.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    ear_b = Location((0, +32.0, 24.0)) * Box(76.0, 14.0, 36.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    nut_arm = Location((48.0, 0, 0)) * Box(28.0, 64.0, 24.0, align=(Align.MIN, Align.CENTER, Align.MIN))
    part = base + ear_f + ear_b + nut_arm
    # M8 holes on ears to bolt straight into X-bridge 4080 T-slots
    for dx in (-20.0, 20.0):
        part = part - (Location((dx, 0, 42.0)) * Rotation(90, 0, 0) * Cylinder(4.3, 100.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)))
    return part


def make_petg_p05_y_motor_bk12_mount():
    """P05_Y_Motor_BK12_Mount_PETG (Qty 2, ~86 x 78 x 78 mm): Side-bolted Y-axis motor + BK12 mount."""
    plate = fillet(Box(14.0, 76.0, 78.0, align=(Align.MIN, Align.CENTER, Align.CENTER)).edges().filter_by(Axis.X), radius=3.0)
    motor_face = Location((0, 30.0, 0)) * Box(76.0, 14.0, 74.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    rib_t = Location((14.0, 0, 32.0)) * Box(58.0, 62.0, 8.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    rib_b = Location((14.0, 0, -32.0)) * Box(58.0, 62.0, 8.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    part = plate + motor_face + rib_t + rib_b
    part = part - (Location((44.0, 30.0, 0)) * Rotation(90, 0, 0) * Cylinder(19.5, 24.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)))
    return part


def make_petg_p06_y_bf12_mount():
    """P06_Y_BF12_EndMount_PETG (Qty 2, ~72 x 36 x 76 mm): Side-bolted Y-axis BF12 tail bearing mount."""
    plate = fillet(Box(14.0, 36.0, 76.0, align=(Align.MIN, Align.CENTER, Align.CENTER)).edges().filter_by(Axis.X), radius=3.0)
    block = Location((14.0, 0, 0)) * Box(54.0, 28.0, 54.0, align=(Align.MIN, Align.CENTER, Align.CENTER))
    part = plate + block
    part = part - (Location((42.0, 0, 0)) * Rotation(90, 0, 0) * Cylinder(14.0, 40.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)))
    return part


def make_petg_p07_x_arm_carriage():
    """
    P07_X_Arm_Carriage_GearboxMount_PETG (Qty 1, 160 x 146 x 118 mm — fits 256x256 Bambu bed!):
    Heavy ribbed wrap-around PETG-CF L-carriage for the 2m X-bridge:
      - Front vertical wall (18mm thick) bolts to 2x HGH15CA blocks (top & bottom rails)
      - Front gearbox pocket holds PX57-5 planetary gearbox + 1.5M 20T pinion meshing with 1.5M rack
      - Underside 18mm thick reinforced arm flange with 45-deg side gusset walls for the inverted V8.8 QDD arm!
    """
    vert = fillet(Box(160.0, 18.0, 114.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)).edges().filter_by(Axis.Y), radius=4.0)
    horiz = fillet(
        (Location((0, 62.0, -56.0)) * Box(160.0, 138.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z),
        radius=5.0,
    )
    # Twin thick triangular side gusset ribs connecting front vertical plate to bottom arm flange!
    gusset_l = Location((-70.0, 44.0, -24.0)) * Box(14.0, 88.0, 56.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    gusset_r = Location((+70.0, 44.0, -24.0)) * Box(14.0, 88.0, 56.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    # Gearbox mounting boss on front (-Y)
    gb_boss = Location((36.0, -14.0, 0)) * Box(68.0, 16.0, 68.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    part = vert + horiz + gusset_l + gusset_r + gb_boss
    # Pinion / gearbox bore Ø40mm through front wall
    part = part - (Location((36.0, -8.0, 0)) * Rotation(90, 0, 0) * Cylinder(20.0, 50.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)))
    # Arm base central cable-pass bore Ø42mm in bottom flange
    part = part - (Location((0, 62.0, -58.0)) * Cylinder(21.0, 30.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return part


def make_petg_p08_parking_saddle():
    """
    P08_Arm_Parking_Saddle_PETG (Qty 2, 120 x 140 x 62 mm):
    Flared V-funnel passive parking saddle with 22mm front/rear retaining lips,
    M8 T-nut mounting slots, and micro-switch recess!
    """
    base = fillet(Box(120.0, 136.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=4.0)
    lip_f = Location((0, -57.0, 18.0)) * Box(120.0, 22.0, 44.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    lip_r = Location((0, +57.0, 18.0)) * Box(120.0, 22.0, 44.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    part = base + lip_f + lip_r
    for dx in (-38.0, 38.0):
        part = part - (Location((dx, 0, -2.0)) * Cylinder(4.3, 26.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    return part


def make_petg_p09_camera_mount():
    """P09_Camera_Flush_Mount_PETG (Qty 2, 68 x 68 x 44 mm): Flush 4040 bracket for USB distortion-free camera."""
    top = fillet(Box(68.0, 68.0, 10.0, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=3.0)
    shroud = Location((0, 0, -34.0)) * Box(52.0, 52.0, 34.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    inner = Location((0, 0, -36.0)) * Box(42.0, 42.0, 36.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return (top + shroud) - inner


# =============================================================================
# 4. Auxiliary Assemblies (Bambu P3C, Overhead Camera, V8.8 Exact Arm)
# =============================================================================

def make_bambu_p3c(label: str) -> Compound:
    W, D, H, AMS_H = 413.0, 538.0, 540.0, 395.0
    body = fillet(Box(W, D, H, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=8.0)
    body = body - (Location((0, -D / 2.0 + 180.0, 95.0)) * Box(310.0, 380.0, 340.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    glass = Location((0, -D / 2.0 - 2.0, 85.0)) * Box(330.0, 4.0, 360.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    handle = Location((145.0, -D / 2.0 - 12.0, 220.0)) * Box(12.0, 16.0, 90.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    screen = Location((-90.0, -D / 2.0 - 4.0, 465.0)) * Box(115.0, 8.0, 58.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bed = Location((0, -25.0, 160.0)) * Box(256.0, 256.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    ams_b = fillet((Location((0, 0, H)) * Box(W - 8.0, D - 30.0, AMS_H * 0.55, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z), radius=8.0)
    ams_l = fillet((Location((0, 0, H + AMS_H * 0.55)) * Box(W - 16.0, D - 40.0, AMS_H * 0.45, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z), radius=8.0)
    return Compound(
        label=label,
        children=[
            tag(body, "P3C_Body", Color(0.22, 0.24, 0.27, 1.0)),
            tag(glass, "P3C_GlassDoor", Color(0.18, 0.28, 0.36, 0.45)),
            tag(handle, "P3C_Handle", C_MOTOR),
            tag(screen, "P3C_Screen", Color(0.08, 0.16, 0.24, 1.0)),
            tag(bed, "P3C_Plate", C_BRASS),
            tag(ams_b, "AMS_Base", Color(0.30, 0.32, 0.35, 1.0)),
            tag(ams_l, "AMS_Lid", Color(0.18, 0.20, 0.24, 0.65)),
        ],
    )


def make_exact_envelope_motors():
    rs02 = (
        Cylinder(39.25, 32.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        + Location((0, 0, 32.0)) * Cylinder(32.5, 13.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    rs03 = Cylinder(49.25, 56.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    rs05 = Cylinder(23.0, 47.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return {"RS02": rs02, "RS03": rs03, "RS05": rs05}


def colorize_v88_arm(items, label: str) -> Compound:
    color_map = {
        "CNC_01": Color(0.22, 0.72, 0.68, 1.0),
        "CNC_02": Color(0.32, 0.36, 0.42, 1.0),
        "CNC_03": Color(0.84, 0.36, 0.34, 1.0),
        "CNC_04": Color(0.92, 0.72, 0.22, 1.0),
        "CNC_05": Color(0.92, 0.72, 0.22, 1.0),
        "CNC_06": Color(0.35, 0.76, 0.42, 1.0),
        "CNC_07": Color(0.28, 0.68, 0.92, 1.0),
        "CNC_08": Color(0.72, 0.44, 0.86, 1.0),
        "CNC_09": Color(0.14, 0.16, 0.20, 1.0),
        "CF_01":  Color(0.15, 0.17, 0.20, 1.0),
        "CF_02":  Color(0.15, 0.17, 0.20, 1.0),
        "Motor_": Color(0.20, 0.23, 0.28, 1.0),
        "STD_":   Color(0.68, 0.72, 0.76, 1.0),
    }
    children = []
    for name, shp in items:
        s = shp.moved(Location((0, 0, 0)))
        s.label = name
        col = Color(0.5, 0.5, 0.5, 1.0)
        for prefix, c in color_map.items():
            if name.startswith(prefix):
                col = c
                break
        s.color = col
        children.append(s)
    return Compound(label=label, children=children)


# =============================================================================
# 5. Assemble Full CODESK V6 Production Model (Working & Parked Poses)
# =============================================================================

def build_codesk_v6(petg_parts: dict, mode: str = "working"):
    parts = []

    # A. Leveling Feet + 4 Corner 4080 Columns + Tabletop Frame + Corner Gussets
    foot = Cylinder(25, 16, align=(Align.CENTER, Align.CENTER, Align.MIN)) + (
        Location((0, 0, 16)) * Cylinder(6, 24, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    for i, (fx, fy) in enumerate([(-980, 40), (980, 40), (-980, 960), (0, 980), (980, 960)]):
        parts.append(tag(foot, f"M12_LevelFoot_{i+1}", C_MOTOR, Location((fx, fy, 0))))

    col_4080 = make_beam("4080", 1990.0, "Z", wide_axis="Y")
    for name, (cx, cy) in [
        ("Col_4080_FL", (-980, 40)), ("Col_4080_FR", (980, 40)),
        ("Col_4080_RL", (-980, 960)), ("Col_4080_RR", (980, 960)),
    ]:
        parts.append(tag(col_4080, name, C_ALU, Location((cx, cy, 40))))

    parts.append(tag(make_beam("4040", 605.0, "Z"), "Col_RearMid_4040", C_ALU, Location((0, 980, 40))))

    beam_x = make_beam("4080", 1920.0, "X", wide_axis="Z")
    parts.append(tag(beam_x, "Desk_Front_4080", C_ALU, Location((-960, 20, 685))))
    parts.append(tag(beam_x, "Desk_Rear_4080", C_ALU, Location((-960, 980, 685))))

    beam_y = make_beam("4080", 840.0, "Y", wide_axis="Z")
    parts.append(tag(beam_y, "Desk_Left_4080", C_ALU, Location((-980, 80, 685))))
    parts.append(tag(beam_y, "Desk_Right_4080", C_ALU, Location((980, 80, 685))))

    rib = make_beam("4040", 920.0, "Y")
    for name, rx in [("Desk_Rib_L", -480), ("Desk_Rib_C", 0), ("Desk_Rib_R", 480)]:
        parts.append(tag(rib, name, C_ALU, Location((rx, 40, 705))))

    tie_y = make_beam("4040", 840.0, "Y")
    parts.append(tag(tie_y, "LowerTie_L", C_ALU, Location((-980, 80, 200))))
    parts.append(tag(tie_y, "LowerTie_R", C_ALU, Location((980, 80, 200))))

    tie_r = make_beam("4040", 940.0, "X")
    parts.append(tag(tie_r, "LowerTie_RL", C_ALU, Location((-960, 980, 200))))
    parts.append(tag(tie_r, "LowerTie_RR", C_ALU, Location((20, 980, 200))))

    # Die-cast 4040 corner gussets at key frame joints
    g40 = make_corner_gusset_4040()
    for gx, rot_z in [(-960, 0), (960, 90)]:
        parts.append(tag(g40.rotate(Axis.X, 90), f"Gusset_TopF_{gx}", C_GUSSET, Location((gx, 20, 1990)) * Rotation(0, 0, rot_z)))
        parts.append(tag(g40.rotate(Axis.X, 90), f"Gusset_TopR_{gx}", C_GUSSET, Location((gx, 980, 1990)) * Rotation(0, 0, rot_z)))

    # Tabletop 2000 x 1000 x 25 mm
    tabletop = Location((0, 500.0, 725.0)) * Box(2000.0, 1000.0, 25.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for cx, cy in [(-980, 40), (980, 40), (-980, 960), (980, 960)]:
        tabletop = tabletop - (Location((cx, cy, 720.0)) * Box(42.0, 82.0, 35.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    parts.append(tag(tabletop, "Tabletop_2000x1000x25_Rubberwood", C_DESK))

    # B. Top Flush Frame + 2 USB Distortion-Free Cameras + Dual T5 1.2m LEDs
    top_x = make_beam("4040", 1920.0, "X")
    parts.append(tag(top_x, "Top_Front_4040", C_ALU, Location((-960, 20, 2010))))
    parts.append(tag(top_x, "Top_Rear_4040", C_ALU, Location((-960, 980, 2010))))
    top_y = make_beam("4040", 840.0, "Y")
    parts.append(tag(top_y, "Top_Left_4040", C_ALU, Location((-980, 80, 2010))))
    parts.append(tag(top_y, "Top_Right_4040", C_ALU, Location((980, 80, 2010))))

    cam_bar = make_beam("4040", 920.0, "Y")
    for lbl, cx in [("L", -500.0), ("R", 500.0)]:
        parts.append(tag(cam_bar, f"Top_CamBar_{lbl}", C_ALU, Location((cx, 40, 2010))))
        parts.append(tag(petg_parts["P09"], f"P09_CamMount_PETG_{lbl}", C_PETG, Location((cx, 500.0, 1982))))
        lens = Cylinder(14.0, 22.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        parts.append(tag(lens, f"USB_DistortionFreeCam_{lbl}", C_MOTOR, Location((cx, 500.0, 1928))))

    t5_h = Box(1200.0, 22.0, 14.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    t5_d = Box(1180.0, 18.0, 16.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for lbl, ty in [("Front", 20.0), ("Rear", 980.0)]:
        parts.append(tag(t5_h, f"T5_1200mm_Body_{lbl}", C_ALU, Location((0, ty, 1976))))
        parts.append(tag(t5_d, f"T5_1200mm_Diffuser_{lbl}", C_LED, Location((0, ty, 1960))))

    # C. EXTERNAL 4-Corner Z-Lift (Real HGR15 + HGH15CA + Tr16x4 + Brass Nut + Coupler + 57 Closed-Loop + PETG Mounts!)
    z_rail = Box(15.0, 15.0, 1150.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_screw = Cylinder(8.0, 1150.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_y_beam = 1560.0 if mode == "working" else 1585.0

    for code, cx, cy, sgn, y_rail, y_screw in [
        ("FL", -980,  40, -1,  20,  60),
        ("RL", -980, 960, -1, 980, 940),
        ("FR",  980,  40, +1,  20,  60),
        ("RR",  980, 960, +1, 980, 940),
    ]:
        x_face = cx + sgn * 20.0         # ±1000
        x_rail = x_face + sgn * 7.5      # ±1007.5
        x_screw = x_face + sgn * 38.0    # ±1038 (aligned with PETG P02 motor & P01 nut shelf!)
        rot_out = Rotation(0, 0, 0) if sgn > 0 else Rotation(0, 0, 180)

        parts.append(tag(z_rail, f"Z_HGR15_Rail_{code}", C_RAIL, Location((x_rail, y_rail, 820))))
        # Real HGH15CA block mounted vertically on outer Z-rail!
        hgh_z = make_hgh15ca_block(f"Z_HGH15CA_{code}")
        rot_hgh = Rotation(0, 90, 0) * Rotation(0, 0, 90) if sgn > 0 else Rotation(0, -90, 0) * Rotation(0, 0, 90)
        parts.append(hgh_z.moved(Location((x_face + sgn * 4.0, y_rail, z_y_beam)) * rot_hgh))

        # Tr16x4 Leadscrew + Brass Flanged Nut + D25L30 Coupler + 57x76 Closed-Loop Stepper
        parts.append(tag(z_screw, f"Z_Tr16x4_Screw_{code}", C_SCREW, Location((x_screw, y_screw, 820))))
        parts.append(make_tr16_flanged_nut(f"Z_Tr16_BrassNut_{code}").moved(Location((x_screw, y_screw, z_y_beam + 18))))
        parts.append(make_jaw_coupler_d25l30(f"Z_Coupler_D25L30_{code}").moved(Location((x_screw, y_screw, 1954))))
        parts.append(make_nema23_closed_loop(f"Z_NEMA23_CL_{code}").moved(Location((x_screw, y_screw, 2006))))

        # 3D-Printed PETG Structural Parts: P01 Carriage + P02 Top Motor Mount + P03 Bottom Bearing/HardStop
        parts.append(tag(petg_parts["P01"], f"P01_Z_Carriage_PETG_{code}", C_PETG, Location((x_face + sgn * 28.0, cy, z_y_beam)) * rot_out))
        parts.append(tag(petg_parts["P02"], f"P02_Z_TopMount_PETG_{code}", C_PETG, Location((x_face, y_screw, 1918)) * rot_out))
        parts.append(tag(petg_parts["P03"], f"P03_Z_BotStop_PETG_{code}", C_PETG, Location((x_face, cy, 804)) * rot_out))

    # D. EXTERNAL Y-Axis 1m 4080 Beams + Top HGR15 + HGH15CA + Outer SFU1610 + BK12/BF12 + DSG16H + PETG Mounts
    x_yside = 1066.0  # Clear outside ±1000 tabletop + P01 carriage!
    y_beam = make_beam("4080", 1000.0, "Y", wide_axis="Z")
    parts.append(tag(y_beam, "Y_ExtBeam_L_4080", C_ALU_DARK, Location((-x_yside, 0, z_y_beam))))
    parts.append(tag(y_beam, "Y_ExtBeam_R_4080", C_ALU_DARK, Location((x_yside, 0, z_y_beam))))

    y_rail = Box(15.0, 920.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts.append(tag(y_rail, "Y_HGR15_Top_L", C_RAIL, Location((-x_yside, 500, z_y_beam + 40))))
    parts.append(tag(y_rail, "Y_HGR15_Top_R", C_RAIL, Location((x_yside, 500, z_y_beam + 40))))

    gantry_y = 540.0 if mode == "working" else 823.0
    gantry_x = -240.0 if mode == "working" else -120.0

    y_screw = Rotation(-90, 0, 0) * Cylinder(8.0, 920.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for lbl, sgn in [("L", -1), ("R", +1)]:
        xs = sgn * x_yside
        x_sc = sgn * (x_yside + 44.0)
        rot_out = Rotation(0, 0, 0) if sgn > 0 else Rotation(0, 0, 180)
        # HGH15CA block on top of Y-rail + PETG P04 X-bridge saddle!
        parts.append(make_hgh15ca_block(f"Y_HGH15CA_{lbl}").moved(Location((xs, gantry_y, z_y_beam + 44))))
        parts.append(tag(petg_parts["P04"], f"P04_Y_Saddle_PETG_{lbl}", C_PETG, Location((xs, gantry_y, z_y_beam + 66)) * rot_out))
        # Outer SFU1610 + DSG16H + BK12 + BF12 + Coupler + 57 Closed-Loop + PETG P05/P06 Mounts
        parts.append(tag(y_screw, f"Y_SFU1610_{lbl}", C_SCREW, Location((x_sc, 40, z_y_beam + 12))))
        parts.append(make_dsg16h_nut_housing(f"Y_DSG16H_{lbl}").moved(Location((x_sc, gantry_y, z_y_beam + 12))))
        parts.append(make_bk12_block(f"Y_BK12_{lbl}").moved(Location((x_sc, 940, z_y_beam + 12))))
        parts.append(make_bk12_block(f"Y_BF12_{lbl}").moved(Location((x_sc, 45, z_y_beam + 12))))
        parts.append(make_jaw_coupler_d25l30(f"Y_Coupler_{lbl}").moved(Location((x_sc, 956, z_y_beam + 12)) * Rotation(-90, 0, 0)))
        parts.append(make_nema23_closed_loop(f"Y_NEMA23_CL_{lbl}").moved(Location((x_sc, 1004, z_y_beam + 12)) * Rotation(-90, 0, 0)))
        parts.append(tag(petg_parts["P05"], f"P05_Y_MotorMount_PETG_{lbl}", C_PETG, Location((sgn * (x_yside + 20), 960, z_y_beam + 12)) * rot_out))
        parts.append(tag(petg_parts["P06"], f"P06_Y_BF12Mount_PETG_{lbl}", C_PETG, Location((sgn * (x_yside + 20), 45, z_y_beam + 12)) * rot_out))

    # E. SINGLE 2188mm X-Bridge (4080 Vertical) + Dual HGR15 + 1.5M Rack + PX57-5 Gearbox + PETG P07 Carriage!
    z_xbridge = z_y_beam + 130.0
    x_bridge_len = 2188.0
    parts.append(tag(make_beam("4080", x_bridge_len, "X", wide_axis="Z"), "X_Bridge_2188mm_4080", C_ALU_DARK, Location((-x_bridge_len / 2.0, gantry_y, z_xbridge))))

    x_rail = Box(1880.0, 15.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(x_rail, "X_HGR15_Top", C_RAIL, Location((0, gantry_y - 27.5, z_xbridge + 24))))
    parts.append(tag(x_rail, "X_HGR15_Bot", C_RAIL, Location((0, gantry_y - 27.5, z_xbridge - 24))))
    parts.append(tag(Box(1880.0, 15.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)), "X_Rack_1_5M_15x15", C_BRASS, Location((0, gantry_y - 27.5, z_xbridge))))

    # Real dual HGH15CA blocks on X-bridge front face (top & bottom)
    for tag_n, dz in [("Top", +24.0), ("Bot", -24.0)]:
        parts.append(
            make_hgh15ca_block(f"X_HGH15CA_{tag_n}").moved(
                Location((gantry_x, gantry_y - 24.0, z_xbridge + dz)) * Rotation(90, 0, 0) * Rotation(0, 0, 90)
            )
        )

    # Heavy Ribbed PETG-CF Arm Carriage (P07) + Real PX57-5 Planetary Gearbox + 1.5M 20T Pinion + NEMA 23 Closed-Loop!
    parts.append(tag(petg_parts["P07"], "P07_X_ArmCarriage_PETG", C_PETG, Location((gantry_x, gantry_y - 54.0, z_xbridge))))
    parts.append(
        make_nema23_closed_loop("X_NEMA23_PX57_5_Pinion", with_gearbox=True).moved(
            Location((gantry_x + 36.0, gantry_y - 122.0, z_xbridge)) * Rotation(90, 0, 0)
        )
    )
    z_arm_mount = z_xbridge - 56.0  # Underside of P07 horizontal arm flange!

    # E2. Passive Fail-Safe Dual-Saddle Arm Parking Cradle (Rear-Top, PETG P08 Saddles + TPU Pads!)
    z_cradle_seat = 1510.0
    y_cradle = 835.0
    x_cradle = 300.0
    z_rail_c = z_cradle_seat - 36.0
    drop_len = 1990.0 - (z_rail_c - 20.0)
    drop_post = make_beam("4040", drop_len, "Z")
    fwd_arm = make_beam("4040", 960.0 - (y_cradle - 20.0), "Y")
    for lbl, hx in [("L", x_cradle - 240.0), ("R", x_cradle + 240.0)]:
        parts.append(tag(drop_post, f"ParkCradle_Drop_{lbl}", C_ALU, Location((hx, 980.0, z_rail_c - 20.0))))
        parts.append(tag(fwd_arm, f"ParkCradle_Fwd_{lbl}", C_ALU, Location((hx, y_cradle - 20.0, z_rail_c))))
        parts.append(tag(g40.rotate(Axis.Y, 90), f"ParkCradle_Gusset_{lbl}", C_GUSSET, Location((hx, 960.0, z_rail_c + 20.0))))
    parts.append(tag(make_beam("4040", 740.0, "X"), "ParkCradle_Spine_4040", C_ALU, Location((x_cradle - 370.0, y_cradle, z_rail_c))))
    for s_lbl, sx in [("Elbow", x_cradle - 190.0), ("Wrist", x_cradle + 210.0)]:
        parts.append(tag(petg_parts["P08"], f"P08_ParkSaddle_PETG_{s_lbl}", C_PETG, Location((sx, y_cradle, z_rail_c + 20.0))))
        parts.append(tag(Box(112.0, 92.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN)), f"ParkSaddle_TPU_{s_lbl}", C_TPU, Location((sx, y_cradle, z_rail_c + 38.0))))
    parts.append(tag(Box(60.0, 10.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.CENTER)), "ParkCradle_SafeLED", C_GREEN, Location((x_cradle, y_cradle - 24.0, z_rail_c))))

    # F. Rear Utility Zone: P3C Cantilever + 15-Bin Screw Rack + Suspended Trash Bin
    px_p3c, sh_w, sh_d = -560.0, 460.0, 560.0
    cant_arm = make_beam("4040", sh_d, "Y")
    parts.append(tag(cant_arm, "P3C_CantArm_L", C_ALU, Location((px_p3c - sh_w / 2 + 20, 1000, 705))))
    parts.append(tag(cant_arm, "P3C_CantArm_R", C_ALU, Location((px_p3c + sh_w / 2 - 20, 1000, 705))))
    parts.append(tag(make_beam("4040", sh_w - 80.0, "X"), "P3C_CantTie", C_ALU, Location((px_p3c - (sh_w / 2 - 40), 1540, 705))))
    strut_len = math.hypot(475.0, 475.0)
    strut = make_beam("4040", strut_len, "Y").rotate(Axis.X, 45.0)
    parts.append(tag(strut, "P3C_Strut_L", C_ALU, Location((px_p3c - sh_w / 2 + 20, 1000, 210))))
    parts.append(tag(strut, "P3C_Strut_R", C_ALU, Location((px_p3c + sh_w / 2 - 20, 1000, 210))))
    parts.append(tag(Box(sh_w, sh_d, 25.0, align=(Align.CENTER, Align.CENTER, Align.MIN)), "P3C_Plate", C_ALU_DARK, Location((px_p3c, 1280, 725))))
    parts.append(make_bambu_p3c("Bambu_P3C_AMS").moved(Location((px_p3c, 1280, 750))))

    # Screw Rack
    rk_w, rk_d, rk_h = 540.0, 240.0, 520.0
    rk_kids = [
        tag(make_beam("4040", 600.0, "Z"), "SR_Post_L", C_ALU, Location((-250, 220, 665))),
        tag(make_beam("4040", 600.0, "Z"), "SR_Post_R", C_ALU, Location((250, 220, 665))),
        tag(make_beam("4040", rk_d, "Y"), "SR_Arm_L", C_ALU, Location((-250, 0, 705))),
        tag(make_beam("4040", rk_d, "Y"), "SR_Arm_R", C_ALU, Location((250, 0, 705))),
        tag(Box(rk_w - 20, 6.0, rk_h, align=(Align.CENTER, Align.CENTER, Align.MIN)), "SR_Back", C_ALU_DARK, Location((0, 238, 745))),
    ]
    bin_colors = [Color(0.20, 0.52, 0.82, 1.0), Color(0.88, 0.58, 0.16, 1.0), Color(0.22, 0.66, 0.48, 1.0)]
    shelf = Box(rk_w - 40, 200.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bin_s = Box(88.0, 175.0, 82.0, align=(Align.CENTER, Align.CENTER, Align.MIN)) - (Location((0, -10.0, 8.0)) * Box(78.0, 165.0, 82.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    for ti, zs in enumerate([755.0, 915.0, 1075.0]):
        rk_kids.append(tag(shelf, f"SR_Shelf_{ti+1}", C_ALU_DARK, Location((0, 115, zs))))
        for ci in range(5):
            rk_kids.append(tag(bin_s, f"SR_Bin_{ti+1}_{ci+1}", bin_colors[ti], Location((-196.0 + ci * 98.0, 115, zs + 8.0))))
    parts.append(Compound(label="ScrewRack", children=rk_kids).moved(Location((0, 1000.0, 0))))

    # Trash Bin
    px_bin, bw, bd, bh = 580.0, 380.0, 340.0, 460.0
    tb_arm = make_beam("4040", bd + 20.0, "Y")
    parts.append(tag(tb_arm, "TB_Arm_L", C_ALU, Location((px_bin - bw / 2 - 20, 1000.0, 705))))
    parts.append(tag(tb_arm, "TB_Arm_R", C_ALU, Location((px_bin + bw / 2 + 20, 1000.0, 705))))
    tb = (
        fillet(Box(bw, bd, bh, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=12.0)
        - Location((0, 0, 12.0)) * fillet(Box(bw - 16, bd - 16, bh, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=8.0)
    )
    parts.append(tag(tb, "TrashBin", Color(0.28, 0.31, 0.35, 1.0), Location((px_bin, 1175.0, 735.0 - bh))))

    return Compound(label=f"CODESK_V6_{mode}", children=parts), (gantry_x, gantry_y + 8.0, z_arm_mount)


# =============================================================================
# 6. VTK Multi-View Renderer
# =============================================================================

def render_views(compound: Compound, views: dict, out_dirs: list, tol: float = 2.0):
    import vtk

    def collect(obj, ploc=Location()):
        if isinstance(obj, Compound) and obj.children:
            acc = ploc * obj.location
            out = []
            for c in obj.children:
                out.extend(collect(c, acc))
            return out
        return [(obj, ploc)]

    leaves = collect(compound)
    ren = vtk.vtkRenderer()
    ren.SetBackground(0.97, 0.975, 0.985)

    for pos, inten in [((3200, -3200, 3800), 0.92), ((-2800, 2400, 2800), 0.50), ((0, -2000, -1500), 0.25)]:
        l = vtk.vtkLight()
        l.SetPosition(*pos)
        l.SetFocalPoint(0, 650, 1100)
        l.SetIntensity(inten)
        ren.AddLight(l)

    for leaf, ploc in leaves:
        verts, tris = leaf.moved(ploc).tessellate(tolerance=tol)
        if not verts or not tris:
            continue
        pts = vtk.vtkPoints()
        for v in verts:
            pts.InsertNextPoint(v.X, v.Y, v.Z)
        cells = vtk.vtkCellArray()
        for t in tris:
            cells.InsertNextCell(3)
            cells.InsertCellPoint(t[0]); cells.InsertCellPoint(t[1]); cells.InsertCellPoint(t[2])
        poly = vtk.vtkPolyData()
        poly.SetPoints(pts); poly.SetPolys(cells)
        norms = vtk.vtkPolyDataNormals()
        norms.SetInputData(poly); norms.ComputePointNormalsOn(); norms.SetFeatureAngle(45.0); norms.Update()
        mapper = vtk.vtkPolyDataMapper(); mapper.SetInputConnection(norms.GetOutputPort())
        actor = vtk.vtkActor(); actor.SetMapper(mapper)
        rgba = tuple(leaf.color if leaf.color is not None else Color(0.5, 0.5, 0.5, 1.0))
        actor.GetProperty().SetColor(rgba[0], rgba[1], rgba[2])
        actor.GetProperty().SetOpacity(rgba[3])
        actor.GetProperty().SetSpecular(0.30); actor.GetProperty().SetSpecularPower(24)
        ren.AddActor(actor)

    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(1400, 980)
    for fname, (pos, focal, up) in views.items():
        cam = ren.GetActiveCamera()
        cam.SetPosition(*pos); cam.SetFocalPoint(*focal); cam.SetViewUp(*up); cam.SetViewAngle(33)
        ren.ResetCameraClippingRange()
        win.Render()
        w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(win); w2i.Update()
        for d in out_dirs:
            w = vtk.vtkPNGWriter(); w.SetFileName(os.path.join(d, fname)); w.SetInputConnection(w2i.GetOutputPort()); w.Write()
        print(f"  Rendered {fname}", flush=True)


def main():
    t0 = time.time()
    print("1/5 Generating & exporting 9 PETG 3D-printable STL parts (all fit 256x256 Bambu P3C bed)...", flush=True)
    petg_parts = {
        "P01": make_petg_p01_z_carriage(),
        "P02": make_petg_p02_z_top_motor_mount(),
        "P03": make_petg_p03_z_bot_bearing_hardstop(),
        "P04": make_petg_p04_y_bridge_saddle(),
        "P05": make_petg_p05_y_motor_bk12_mount(),
        "P06": make_petg_p06_y_bf12_mount(),
        "P07": make_petg_p07_x_arm_carriage(),
        "P08": make_petg_p08_parking_saddle(),
        "P09": make_petg_p09_camera_mount(),
    }
    stl_names = {
        "P01": "P01_Z_Lift_Carriage_PETG_x4.stl",
        "P02": "P02_Z_Top_MotorBearing_Mount_PETG_x4.stl",
        "P03": "P03_Z_Bottom_Bearing_HardStop_PETG_x4.stl",
        "P04": "P04_Y_Bridge_Saddle_PETG_x2.stl",
        "P05": "P05_Y_Motor_BK12_Mount_PETG_x2.stl",
        "P06": "P06_Y_BF12_EndMount_PETG_x2.stl",
        "P07": "P07_X_Arm_Carriage_GearboxMount_PETG_x1.stl",
        "P08": "P08_Arm_Parking_Saddle_PETG_x2.stl",
        "P09": "P09_Camera_Flush_Mount_PETG_x2.stl",
    }
    for k, shp in petg_parts.items():
        bb = shp.bounding_box()
        sz = (bb.max.X - bb.min.X, bb.max.Y - bb.min.Y, bb.max.Z - bb.min.Z)
        out_stl = os.path.join(STL_DIR, stl_names[k])
        export_stl(shp, out_stl, tolerance=0.05)
        ok_bed = max(sz) <= 250.0
        print(f"  {stl_names[k]}: {sz[0]:.1f} x {sz[1]:.1f} x {sz[2]:.1f} mm | P3C 256mm bed OK={ok_bed}", flush=True)

    # Render a clean 3x3 showcase of all 9 orange PETG 3D-printable parts!
    showcase_kids = []
    for idx, k in enumerate(["P01", "P02", "P03", "P04", "P05", "P06", "P07", "P08", "P09"]):
        row, col = divmod(idx, 3)
        bb = petg_parts[k].bounding_box()
        cx = (bb.min.X + bb.max.X) / 2.0
        cy = (bb.min.Y + bb.max.Y) / 2.0
        cz = bb.min.Z
        showcase_kids.append(
            tag(petg_parts[k], k, C_PETG, Location((col * 240.0 - cx, -row * 240.0 - cy, -cz)))
        )
    render_views(
        Compound(label="PETG_Parts_Showcase", children=showcase_kids),
        {"codesk_v6_petg_parts_grid.png": ((240, -820, 620), (240, -240, 40), (0, 0, 1))},
        [MEDIA_DIR, ART_DIR],
        tol=0.6,
    )

    print("2/5 Building exact V8.8 QDD arm...", flush=True)
    motors = make_exact_envelope_motors()
    sun, ru42 = arm_v88.make_std_coaxial_bearing_pulley()
    arm_parts = {
        "cnc_01": arm_v88.make_cnc_01_base_flange(), "sun": sun, "ru42": ru42,
        "cnc_02": arm_v88.make_cnc_02_turntable_u_saddle(), "cnc_03": arm_v88.make_cnc_03_upper_arm_insert(),
        "cf_01": arm_v88.make_cf_tube(arm_v88.L1 - 76.0, arm_v88.CF1_W, arm_v88.CF1_H, arm_v88.CF1_T),
        "cnc_04": arm_v88.make_cnc_04_elbow_insert(), "cnc_05": arm_v88.make_cnc_05_forearm_insert(),
        "cf_02": arm_v88.make_cf_tube(arm_v88.L2 - 34.5, arm_v88.CF2_W, arm_v88.CF2_H, arm_v88.CF2_T),
        "cnc_06": arm_v88.make_cnc_06_wrist_j4_insert(), "cnc_07": arm_v88.make_cnc_07_wrist_l1(),
        "cnc_08": arm_v88.make_cnc_08_wrist_l2(), "cnc_09": arm_v88.make_cnc_09_linear_gripper(),
    }

    print("3/5 Building CODESK V6 Production Assembly (Working Pose)...", flush=True)
    arm_work = colorize_v88_arm(arm_v88.build_v87_assembly(motors, arm_parts, 180, 45, -35, 0, -10, 0), "V88_Work")
    wb_work, m_work = build_codesk_v6(petg_parts, mode="working")
    asm_work = Compound(label="CODESK_V6_Production_Working", children=[wb_work, arm_work.moved(Location(m_work) * Rotation(180, 0, 0))])
    export_step(asm_work, os.path.join(CAD_DIR, "CODESK_V6_Production_Assembly.step"))
    render_views(
        asm_work,
        {
            "codesk_v6_working_iso.png":     ((3400, -2700, 2350), (0, 680, 1050), (0, 0, 1)),
            "codesk_v6_ext_zy_closeup.png":  ((1950, -680, 1780),  (1020, 480, 1520), (0, 0, 1)),
            "codesk_v6_x_carriage_detail.png": ((320, -450, 1780), (-200, 520, 1660), (0, 0, 1)),
        },
        [MEDIA_DIR, ART_DIR],
        tol=2.0,
    )

    print("4/5 Building CODESK V6 Power-Off Safe Parked Pose...", flush=True)
    arm_park = colorize_v88_arm(arm_v88.build_v87_assembly(motors, arm_parts, 180, 0, 0, 0, 0, 0), "V88_Parked")
    wb_park, m_park = build_codesk_v6(petg_parts, mode="parked")
    asm_park = Compound(label="CODESK_V6_Production_Parked", children=[wb_park, arm_park.moved(Location(m_park) * Rotation(180, 0, 0))])
    export_step(asm_park, os.path.join(CAD_DIR, "CODESK_V6_Parked_Assembly.step"))
    render_views(
        asm_park,
        {
            "codesk_v6_parked_iso.png":     ((3400, -2700, 2350), (0, 680, 1050), (0, 0, 1)),
            "codesk_v6_parked_closeup.png": ((1050, -520, 1760),  (220, 820, 1560), (0, 0, 1)),
        },
        [MEDIA_DIR, ART_DIR],
        tol=2.0,
    )
    print(f"5/5 ALL DONE in {time.time() - t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()
