"""
AI Collaborative Workbench V4 (FINAL POLISHED DESIGN: 1m x 2m x 75cm)
===============================================================================
All User Updates Integrated:
  1. 4 Corner Columns (EU 4080) go STRAIGHT TO THE VERY TOP (Z = 40..2030 mm).
  2. Top fixed 4040 perimeter beams + 2 overhead distortion-free camera bars
     sit FLUSH IN THE SAME TOP PLANE (Z = 1990..2030 mm, sleek 2030 mm total H).
  3. Tabletop (2000 x 1000 x 25 mm, top at Z = 750 mm) supported on ALL 4 SIDES
     by Heavy EU 4080 vertical beams.
  4. Single 2m X-Axis Bridge (Heavy EU 4080 VERTICAL) sits ON TOP (正压上置!)
     of the Left & Right 1m elevating Y-axis side beams (HGR15 rails on top,
     dual SFU1610 ball screws on inner faces).
  5. Single Bambu Lab P3C + AMS 3P cantilevered behind the workbench (centered
     at X = 0) supported by 2x 45-deg diagonal 4040 struts (NO rear floor legs!).
  6. FULL-DETAIL V8.8 1.02m Ultra-Slim QDD Arm (from qdd-arm-cad/mesh_deployed.json
     for crisp full-detail preview, + real QDD_Arm_V88_Final_Deployed.step link).
"""

import json
import math
import os
from collections import defaultdict
import numpy as np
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
    extrude,
    fillet,
)

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
ASM_DIR = os.path.join(OUT_DIR, "assembly")
PREVIEW_DIR = os.path.join(OUT_DIR, "preview")
ART_DIR = r"C:\Users\nextb\.gemini\antigravity\brain\a24f0aca-411f-427d-adba-5ec079e2545d"
ARM_MESH_JSON = r"C:\Users\nextb\.gemini\antigravity\scratch\qdd-arm-cad\mesh_deployed.json"

for d in (ASM_DIR, PREVIEW_DIR):
    os.makedirs(d, exist_ok=True)

BOM_ITEMS = []


def record_bom(section: str, profile: str, length_mm: float, qty: int, note: str):
    BOM_ITEMS.append((section, profile, round(length_mm, 1), qty, note))


# =============================================================================
# 1. EU 4040 & EU 4080 Profiles (Slot 8)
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


def _make_eu4040_face():
    face = fillet(Rectangle(40.0, 40.0).vertices(), radius=1.5) - Circle(3.4)
    base_slot = _make_tslot_2d(20.0, +1.0)
    for ang in (0, 90, 180, 270):
        face = face - base_slot.rotate(Axis.Z, ang)
    return face


def _make_eu4080_face():
    face = fillet(Rectangle(40.0, 80.0).vertices(), radius=1.5)
    face = face - Location((0, -20, 0)) * Circle(3.4) - Location((0, 20, 0)) * Circle(3.4)
    face = face - _make_tslot_2d(40.0, +1.0) - _make_tslot_2d(-40.0, -1.0)
    base_slot = _make_tslot_2d(20.0, +1.0)
    for yc in (-20.0, 20.0):
        face = face - (Location((0, yc, 0)) * base_slot.rotate(Axis.Z, -90))
        face = face - (Location((0, yc, 0)) * base_slot.rotate(Axis.Z, 90))
    return face


_EU4040_FACE = _make_eu4040_face()
_EU4080_FACE = _make_eu4080_face()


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


def tag(shape, label: str, color: Color, loc: Location = None):
    s = shape.moved(loc) if loc is not None else shape.moved(Location((0, 0, 0)))
    s.label = label
    s.color = color
    return s


# =============================================================================
# 2. Bambu Lab P3C + AMS 3P & Overhead Camera
# =============================================================================

def make_bambu_p3c(label: str) -> Compound:
    W, D, H, AMS_H = 413.0, 538.0, 540.0, 395.0
    body = fillet(Box(W, D, H, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=8.0)
    body = body - (Location((0, -D / 2.0 + 180.0, 95.0)) * Box(310.0, 380.0, 340.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    glass = Location((0, -D / 2.0 - 2.0, 85.0)) * Box(330.0, 4.0, 360.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    handle = Location((145.0, -D / 2.0 - 12.0, 220.0)) * Box(12.0, 16.0, 90.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    screen = Location((-90.0, -D / 2.0 - 4.0, 465.0)) * Box(115.0, 8.0, 58.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bed = Location((0, -25.0, 160.0)) * Box(256.0, 256.0, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    rack = Location((0, 60.0, 395.0)) * Box(280.0, 45.0, 35.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    ams_b = fillet((Location((0, 0, H)) * Box(W - 8.0, D - 30.0, AMS_H * 0.55, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z), radius=8.0)
    ams_l = fillet((Location((0, 0, H + AMS_H * 0.55)) * Box(W - 16.0, D - 40.0, AMS_H * 0.45, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z), radius=8.0)
    return Compound(
        label=label,
        children=[
            tag(body, "P3C_Body", Color(0.22, 0.24, 0.27, 1.0)),
            tag(glass, "P3C_FrontGlassDoor", Color(0.18, 0.28, 0.36, 0.45)),
            tag(handle, "P3C_DoorHandle", Color(0.10, 0.10, 0.12, 1.0)),
            tag(screen, "P3C_Touchscreen", Color(0.08, 0.16, 0.24, 1.0)),
            tag(bed, "P3C_BuildPlate_256x256", Color(0.78, 0.60, 0.18, 1.0)),
            tag(rack, "P3C_SwapTek_Rack", Color(0.18, 0.65, 0.42, 1.0)),
            tag(ams_b, "AMS_3P_Base", Color(0.30, 0.32, 0.35, 1.0)),
            tag(ams_l, "AMS_3P_Lid", Color(0.18, 0.20, 0.24, 0.65)),
        ],
    )


def make_overhead_camera(label: str) -> Compound:
    bracket = Location((0, 0, -8.0)) * Box(56.0, 56.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    body = fillet((Location((0, 0, -44.0)) * Box(44.0, 44.0, 36.0, align=(Align.CENTER, Align.CENTER, Align.MIN))).edges().filter_by(Axis.Z), radius=3.0)
    lens = Location((0, 0, -72.0)) * Cylinder(16.0, 28.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    glass = Location((0, 0, -74.0)) * Cylinder(13.0, 2.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return Compound(
        label=label,
        children=[
            tag(bracket, "Cam_MountPlate", Color(0.25, 0.25, 0.28, 1.0)),
            tag(body, "Cam_Body", Color(0.12, 0.14, 0.18, 1.0)),
            tag(lens, "Cam_DistortionFree_Lens", Color(0.08, 0.08, 0.10, 1.0)),
            tag(glass, "Cam_GlassElement", Color(0.12, 0.58, 0.90, 1.0)),
        ],
    )


# =============================================================================
# 3. V4 Workbench Frame + Cantilevered Single P3C + Top-Mounted 2m X-Bridge
# =============================================================================

def build_workbench_v4():
    BOM_ITEMS.clear()

    c_alu = Color(0.76, 0.78, 0.80, 1.0)
    c_alu_gantry = Color(0.40, 0.44, 0.50, 1.0)
    c_desk = Color(0.86, 0.82, 0.75, 1.0)
    c_rail = Color(0.28, 0.32, 0.36, 1.0)
    c_screw = Color(0.65, 0.67, 0.70, 1.0)
    c_rack = Color(0.78, 0.60, 0.22, 1.0)
    c_motor = Color(0.14, 0.15, 0.18, 1.0)
    c_bracket = Color(0.22, 0.25, 0.30, 1.0)
    c_foot = Color(0.14, 0.14, 0.16, 1.0)
    c_led = Color(1.0, 0.97, 0.85, 1.0)

    parts = []

    # -------------------------------------------------------------------------
    # A. 4 Corner EU 4080 Columns STRAIGHT TO THE VERY TOP (Z = 40 .. 2030, L = 1990 mm)
    #    40mm in X (X = [-1000..-960], [+960..+1000]), 80mm in Y (Y = [0..80], [920..1000])
    # -------------------------------------------------------------------------
    foot_solid = Cylinder(24, 18, align=(Align.CENTER, Align.CENTER, Align.MIN)) + (
        Location((0, 0, 18)) * Cylinder(8, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    for i, (fx, fy) in enumerate([
        (-980, 40), (980, 40), (-980, 960), (0, 980), (980, 960),
    ]):
        parts.append(tag(foot_solid, f"Desk_Foot_{i+1}", c_foot, Location((fx, fy, 0))))

    col_4080 = make_beam("4080", 1990.0, "Z", wide_axis="Y")
    record_bom("主工作台框架", "欧标 4080 (重型)", 1990.0, 4, "4 根主立柱直通到顶（80mm 朝前后，内侧并排装 Z 轴导轨 + Tr16 丝杆）")
    for name, (cx, cy) in [
        ("Col_4080_FrontLeft", (-980, 40)),
        ("Col_4080_FrontRight", (980, 40)),
        ("Col_4080_RearLeft", (-980, 960)),
        ("Col_4080_RearRight", (980, 960)),
    ]:
        parts.append(tag(col_4080, name, c_alu, Location((cx, cy, 40))))

    # Rear-center lower support leg (also carries cantilevered P3C load cleanly!)
    col_rear_mid = make_beam("4040", 605.0, "Z")
    record_bom("主工作台框架", "欧标 4040", 605.0, 1, "后方居中辅助支撑短腿（承托后悬挑 P3C 载荷，前方无中腿）")
    parts.append(tag(col_rear_mid, "Col_RearCenter_Lower_4040", c_alu, Location((0, 980, 40))))

    # ALL 4 PERIMETER BEAMS SUPPORTING TABLETOP = EU 4080 VERTICAL (Z = 645..725)
    beam_desk_x = make_beam("4080", 1920.0, "X", wide_axis="Z")
    record_bom("桌面四边承重框", "欧标 4080 (重型)", 1920.0, 2, "桌面前后两条 2m 承重主梁（竖放 80mm 高）")
    parts.append(tag(beam_desk_x, "Desk_Perimeter_Front_4080", c_alu, Location((-960, 20, 685))))
    parts.append(tag(beam_desk_x, "Desk_Perimeter_Rear_4080", c_alu, Location((-960, 980, 685))))

    beam_desk_y_side = make_beam("4080", 840.0, "Y", wide_axis="Z")
    record_bom("桌面四边承重框", "欧标 4080 (重型)", 840.0, 2, "桌面左右两条 1m 承重侧梁（四边全 4080！）")
    parts.append(tag(beam_desk_y_side, "Desk_Perimeter_Left_4080", c_alu, Location((-980, 80, 685))))
    parts.append(tag(beam_desk_y_side, "Desk_Perimeter_Right_4080", c_alu, Location((980, 80, 685))))

    beam_desk_rib = make_beam("4040", 920.0, "Y")
    record_bom("桌面四边承重框", "欧标 4040", 920.0, 3, "桌面内部横向加强筋")
    for name, rx in [("Desk_Rib_MidLeft", -480), ("Desk_Rib_Center", 0), ("Desk_Rib_MidRight", 480)]:
        parts.append(tag(beam_desk_rib, name, c_alu, Location((rx, 40, 705))))

    # Lower tie-beams (EU 4040, Z = 200)
    tie_y = make_beam("4040", 840.0, "Y")
    record_bom("主工作台框架", "欧标 4040", 840.0, 2, "左右下侧拉杆")
    parts.append(tag(tie_y, "Desk_LowerTie_Left", c_alu, Location((-980, 80, 200))))
    parts.append(tag(tie_y, "Desk_LowerTie_Right", c_alu, Location((980, 80, 200))))

    tie_rear_half = make_beam("4040", 940.0, "X")
    record_bom("主工作台框架", "欧标 4040", 940.0, 2, "后方下侧拉杆（同时作为后悬挑斜撑的受力锚点）")
    parts.append(tag(tie_rear_half, "Desk_LowerTie_RearLeft", c_alu, Location((-960, 980, 200))))
    parts.append(tag(tie_rear_half, "Desk_LowerTie_RearRight", c_alu, Location((20, 980, 200))))

    # Tabletop 2000 x 1000 x 25 mm (Z = 725..750), corner notched around 40x80 columns
    tabletop = Location((0, 500.0, 725.0)) * Box(2000.0, 1000.0, 25.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for cx, cy in [(-980, 40), (980, 40), (-980, 960), (980, 960)]:
        tabletop = tabletop - (Location((cx, cy, 720.0)) * Box(42.0, 82.0, 35.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    parts.append(tag(tabletop, "Workbench_Tabletop_2000x1000x25", c_desk))

    # -------------------------------------------------------------------------
    # B. Top Fixed Perimeter + 2 Camera Bars ALL FLUSH IN SAME PLANE (Z = 1990..2030)
    #    Columns go straight to Z = 2030; top beams fit cleanly BETWEEN columns!
    # -------------------------------------------------------------------------
    top_x = make_beam("4040", 1920.0, "X")
    record_bom("顶部齐平固定相机框", "欧标 4040", 1920.0, 2, "顶部前后固定横梁（与立柱顶面齐平 Z=2030）")
    parts.append(tag(top_x, "TopFlush_Beam_Front_4040", c_alu, Location((-960, 20, 2010))))
    parts.append(tag(top_x, "TopFlush_Beam_Rear_4040", c_alu, Location((-960, 980, 2010))))

    top_y = make_beam("4040", 840.0, "Y")
    record_bom("顶部齐平固定相机框", "欧标 4040", 840.0, 2, "顶部左右固定侧梁（与立柱顶面齐平）")
    parts.append(tag(top_y, "TopFlush_Beam_Left_4040", c_alu, Location((-980, 80, 2010))))
    parts.append(tag(top_y, "TopFlush_Beam_Right_4040", c_alu, Location((980, 80, 2010))))

    # Two camera bars FLUSH in the exact same Z = 1990..2030 plane (between Front & Rear top beams!)
    cam_bar = make_beam("4040", 920.0, "Y")
    record_bom("顶部齐平固定相机框", "欧标 4040", 920.0, 2, "顶部双无畸变相机安装横梁（与顶框同一平面齐平！）")
    for label, cx in [("Left", -500.0), ("Right", 500.0)]:
        parts.append(tag(cam_bar, f"TopFlush_CameraBar_{label}_4040", c_alu, Location((cx, 40, 2010))))
        parts.append(make_overhead_camera(f"Overhead_DistortionFree_Camera_{label}").moved(Location((cx, 500.0, 1990))))

    # Two T5 1.2m (1200 mm) Integrated LED Tubes hung directly UNDER front & rear top 4040 beams (Z = 1958..1990)
    t5_base = Box(1200.0, 22.0, 14.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    t5_diffuser = Box(1180.0, 18.0, 16.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for lbl, ty in [("Front", 20.0), ("Rear", 980.0)]:
        parts.append(tag(t5_base, f"Overhead_LED_T5_1200mm_{lbl}_Housing", c_alu, Location((0, ty, 1976))))
        parts.append(tag(t5_diffuser, f"Overhead_LED_T5_1200mm_{lbl}_Diffuser", c_led, Location((0, ty, 1960))))

    # -------------------------------------------------------------------------
    # C. 4-Corner Tr16x4 Leadscrew + HGR15 Z-Lift System (on inner ±X 80mm faces)
    # -------------------------------------------------------------------------
    z_rail_solid = Box(15.0, 15.0, 1150.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_screw_solid = Cylinder(8.0, 1150.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_bearing = Box(32.0, 36.0, 22.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_motor = Box(57.0, 57.0, 76.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    # Working elevation of Left & Right Y-axis side beams
    z_y_beam = 1560.0
    z_carrier_plate = Box(16.0, 84.0, 96.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))

    for code, cx, cy, x_in_sign, y_rail, y_screw in [
        ("FL", -980,  40, +1,  20,  60),
        ("RL", -980, 960, +1, 980, 940),
        ("FR",  980,  40, -1,  20,  60),
        ("RR",  980, 960, -1, 980, 940),
    ]:
        x_face = cx + x_in_sign * 20.0
        x_rail = x_face + x_in_sign * 7.5
        x_screw = x_face + x_in_sign * 18.0
        x_plate = x_face + x_in_sign * 28.0

        parts.append(tag(z_rail_solid, f"Z_HGR15_Rail_{code}", c_rail, Location((x_rail, y_rail, 820))))
        parts.append(tag(z_screw_solid, f"Z_Tr16_Leadscrew_{code}", c_screw, Location((x_screw, y_screw, 820))))
        parts.append(tag(z_bearing, f"Z_Bearing_Bot_{code}", c_bracket, Location((x_screw, y_screw, 810))))
        parts.append(tag(z_bearing, f"Z_Bearing_Top_{code}", c_bracket, Location((x_screw, y_screw, 1968))))
        # Z steppers sit cleanly on top of the inner slot of the 4080 columns or on top bracket
        parts.append(tag(z_motor, f"Z_Stepper57_{code}", c_motor, Location((x_screw, y_screw, 1995))))
        parts.append(tag(z_carrier_plate, f"Z_LiftCarrier_{code}", c_bracket, Location((x_plate, cy, z_y_beam))))

    # -------------------------------------------------------------------------
    # D. Elevating Y-Axis Side Beams (LEFT & RIGHT, 1m) + TOP-MOUNTED HGR15 RAILS!
    # -------------------------------------------------------------------------
    x_yside = 904.0
    y_side_beam = make_beam("4080", 1000.0, "Y", wide_axis="Z")
    record_bom("升降 Y 轴两侧导轨梁", "欧标 4080 (重型)", 1000.0, 2, "左右两侧 1m 升降纵梁（顶面装 HGR15 导轨，内侧装双边 SFU1610 滚珠丝杆）")
    parts.append(tag(y_side_beam, "Gantry_Y_SideBeam_Left_4080", c_alu_gantry, Location((-x_yside, 0, z_y_beam))))
    parts.append(tag(y_side_beam, "Gantry_Y_SideBeam_Right_4080", c_alu_gantry, Location((x_yside, 0, z_y_beam))))

    # HGR15 rails mounted ON TOP of Left & Right Y-axis 4080 side beams (Z = z_y_beam + 40 .. +55)
    y_rail = Box(15.0, 920.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts.append(tag(y_rail, "Gantry_Y_HGR15_Top_Left", c_rail, Location((-x_yside, 500, z_y_beam + 40))))
    parts.append(tag(y_rail, "Gantry_Y_HGR15_Top_Right", c_rail, Location((x_yside, 500, z_y_beam + 40))))

    # Dual SFU1610 ball screws on inner faces of Left & Right Y-beams + rear motors
    y_screw = Rotation(-90, 0, 0) * Cylinder(8.0, 900.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    y_motor = Box(57.0, 76.0, 57.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(y_screw, "Gantry_Y_SFU1610_Left", c_screw, Location((-x_yside + 34, 50, z_y_beam + 15))))
    parts.append(tag(y_screw, "Gantry_Y_SFU1610_Right", c_screw, Location((x_yside - 34, 50, z_y_beam + 15))))
    parts.append(tag(y_motor, "Gantry_Y_Stepper57_Left", c_motor, Location((-x_yside + 34, 985, z_y_beam + 15))))
    parts.append(tag(y_motor, "Gantry_Y_Stepper57_Right", c_motor, Location((x_yside - 34, 985, z_y_beam + 15))))

    # -------------------------------------------------------------------------
    # E. SINGLE 2m Moving X-Bridge (4080 VERTICAL) MOUNTED ON TOP (正压上置!)
    #    Y-carriages sit on top of Y-rails: Z = z_y_beam + 55 .. z_y_beam + 79
    #    2m X-bridge sits ON TOP of Y-carriages: Z = z_y_beam + 79 .. z_y_beam + 159 (center = z_y_beam + 119)
    # -------------------------------------------------------------------------
    gantry_y = 580.0
    gantry_x = -260.0

    y_car = Box(56.0, 110.0, 24.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts.append(tag(y_car, "Gantry_Y_Carriage_Left", c_bracket, Location((-x_yside, gantry_y, z_y_beam + 55))))
    parts.append(tag(y_car, "Gantry_Y_Carriage_Right", c_bracket, Location((x_yside, gantry_y, z_y_beam + 55))))

    z_xbridge = z_y_beam + 119.0  # = 1679 mm (top at 1719 mm, well below 1916 mm camera lenses!)
    x_bridge = make_beam("4080", 1860.0, "X", wide_axis="Z")
    record_bom("移动 X 轴单根 2m 主横梁", "欧标 4080 (重型)", 1860.0, 1, "单根 2m X 轴移动横梁（正压架在 Y 轴上方，立放 80mm 高，侧面双导轨 + 1.5M 齿条）")
    parts.append(tag(x_bridge, "Gantry_X_Bridge_2m_4080_TopMounted", c_alu_gantry, Location((-930, gantry_y, z_xbridge))))

    # Dual HGR15 rails + centered 1.5M helical gear rack on front (-Y) vertical face of X-bridge
    x_rail = Box(1740.0, 15.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(x_rail, "Gantry_X_HGR15_Top", c_rail, Location((0, gantry_y - 27.5, z_xbridge + 20))))
    parts.append(tag(x_rail, "Gantry_X_HGR15_Bot", c_rail, Location((0, gantry_y - 27.5, z_xbridge - 20))))

    x_rack = Box(1740.0, 15.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(x_rack, "Gantry_X_HelicalRack_1_5M", c_rack, Location((0, gantry_y - 27.5, z_xbridge))))

    # 10mm L-shaped carrier plate wrapping underneath the 2m X-bridge + single X motor
    l_vert = Box(140.0, 14.0, 94.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    l_horiz = Box(140.0, 130.0, 12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_arm_mount = z_xbridge - 58.0  # = 1621 mm
    parts.append(tag(l_vert, "Gantry_X_LPlate_Vert", c_bracket, Location((gantry_x, gantry_y - 46, z_xbridge - 6))))
    parts.append(tag(l_horiz, "Gantry_X_LPlate_Horiz", c_bracket, Location((gantry_x, gantry_y + 12, z_arm_mount))))

    x_motor = Box(57.0, 88.0, 57.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(x_motor, "Gantry_X_Stepper57_Gearbox", c_motor, Location((gantry_x + 42, gantry_y - 95, z_xbridge))))

    # -------------------------------------------------------------------------
    # F. Rear Utility Zone (behind Y = 1000, zero tabletop footprint lost!)
    #    1) LEFT  (X = -560): Single Bambu Lab P3C + AMS 3P (4040 cantilever + 45° struts)
    #    2) CENTER (X =   0): 3-Tier Modular Screw & Parts Organizer Rack (15 bins)
    #    3) RIGHT  (X = +580): Suspended Trash / Desk-Sweep Waste Bin (rim flush below desk!)
    # -------------------------------------------------------------------------
    # --- F1. LEFT REAR: Single Bambu Lab P3C + AMS 3P (X = -560) ---
    px_p3c = -560.0
    sh_w, sh_d = 460.0, 560.0
    sh_y_start = 1000.0
    sh_y_center = sh_y_start + sh_d / 2.0  # 1280.0

    cant_arm = make_beam("4040", sh_d, "Y")
    record_bom("左后方 P3C 侧挂悬挑架", "欧标 4040", sh_d, 2, "后悬挑水平承重臂（4040，配底部 45° 斜撑）")
    parts.append(tag(cant_arm, "P3C_Cantilever_Arm_Left_4040", c_alu, Location((px_p3c - sh_w / 2 + 20, sh_y_start, 705))))
    parts.append(tag(cant_arm, "P3C_Cantilever_Arm_Right_4040", c_alu, Location((px_p3c + sh_w / 2 - 20, sh_y_start, 705))))

    cant_tie = make_beam("4040", sh_w - 80.0, "X")
    record_bom("左后方 P3C 侧挂悬挑架", "欧标 4040", sh_w - 80.0, 1, "悬挑架后端拉杆")
    parts.append(tag(cant_tie, "P3C_Cantilever_RearTie_4040", c_alu, Location((px_p3c - (sh_w / 2 - 40), sh_y_start + sh_d - 20, 705))))

    dy_s, dz_s = 475.0, 475.0
    strut_len = math.hypot(dy_s, dz_s)
    strut_ang = math.degrees(math.atan2(dz_s, dy_s))
    strut_solid = make_beam("4040", strut_len, "Y").rotate(Axis.X, strut_ang)
    record_bom("左后方 P3C 侧挂悬挑架", "欧标 4040", strut_len, 2, "45° 斜撑杆（撑在后方下横梁与悬挑臂之间）")
    parts.append(tag(strut_solid, "P3C_Diagonal_Strut_Left_4040", c_alu, Location((px_p3c - sh_w / 2 + 20, 1000, 210))))
    parts.append(tag(strut_solid, "P3C_Diagonal_Strut_Right_4040", c_alu, Location((px_p3c + sh_w / 2 - 20, 1000, 210))))

    cant_plate = Box(sh_w, sh_d, 25.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts.append(tag(cant_plate, "P3C_Cantilever_TopPlate", c_alu_gantry, Location((px_p3c, sh_y_center, 725))))
    parts.append(make_bambu_p3c("Bambu_P3C_LeftRear").moved(Location((px_p3c, sh_y_center, 750))))

    # --- F2. CENTER REAR: 3-Tier Modular Screw & Parts Organizer Rack (X = 0, Y = 1000..1240) ---
    rk_w, rk_d, rk_h = 540.0, 240.0, 520.0
    rk_children = []
    # Two vertical 4040 uprights bolted to rear 4080 beam (Z = 665 .. 1265)
    rk_post = make_beam("4040", 600.0, "Z")
    record_bom("中后方螺丝/零件架", "欧标 4040", 600.0, 2, "螺丝架左右立柱（锁在桌面后 4080 主梁上）")
    rk_children.append(tag(rk_post, "ScrewRack_Post_L", c_alu, Location((-rk_w / 2 + 20, 220, 665))))
    rk_children.append(tag(rk_post, "ScrewRack_Post_R", c_alu, Location((rk_w / 2 - 20, 220, 665))))

    # Base support arms (Y = 0..240) + back panel
    rk_arm = make_beam("4040", rk_d, "Y")
    record_bom("中后方螺丝/零件架", "欧标 4040", rk_d, 2, "螺丝架底部短悬挑支撑")
    rk_children.append(tag(rk_arm, "ScrewRack_Arm_L", c_alu, Location((-rk_w / 2 + 20, 0, 705))))
    rk_children.append(tag(rk_arm, "ScrewRack_Arm_R", c_alu, Location((rk_w / 2 - 20, 0, 705))))

    back_panel = Box(rk_w - 20, 6.0, rk_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    rk_children.append(tag(back_panel, "ScrewRack_BackPanel", c_alu_gantry, Location((0, 238, 745))))

    # 3 shelves x 5 color-coded open-front screw bins (tilted slightly forward for easy picking!)
    bin_colors = [
        Color(0.20, 0.52, 0.82, 1.0),  # Blue (M3/M4 screws)
        Color(0.88, 0.58, 0.16, 1.0),  # Amber (T-nuts & washers)
        Color(0.22, 0.66, 0.48, 1.0),  # Green (connectors & inserts)
    ]
    shelf_plate = Box(rk_w - 40, 200.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bin_outer = Box(88.0, 175.0, 82.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bin_inner = Location((0, -10.0, 8.0)) * Box(78.0, 165.0, 82.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bin_solid = bin_outer - bin_inner

    for tier_idx, z_shelf in enumerate([755.0, 915.0, 1075.0]):
        rk_children.append(tag(shelf_plate, f"ScrewRack_Shelf_{tier_idx+1}", c_alu_gantry, Location((0, 115, z_shelf))))
        for col_idx in range(5):
            bx = -196.0 + col_idx * 98.0
            rk_children.append(
                tag(
                    bin_solid,
                    f"ScrewBin_T{tier_idx+1}_C{col_idx+1}",
                    bin_colors[tier_idx],
                    Location((bx, 115, z_shelf + 8.0)),
                )
            )
    parts.append(Compound(label="CenterRear_ScrewOrganizerRack", children=rk_children).moved(Location((0, 1000.0, 0))))

    # --- F3. RIGHT REAR: Suspended Trash / Desk-Sweep Waste Bin (X = +580, Y = 1005..1365) ---
    px_bin = 580.0
    bin_w, bin_d, bin_h = 380.0, 340.0, 460.0
    bin_y_center = 1005.0 + bin_d / 2.0  # 1175.0
    bin_z_top = 735.0  # 15mm below 750mm tabletop so AI can sweep scraps straight into the bin!
    bin_z_bot = bin_z_top - bin_h

    # Two short 4040 side rails holding the bin rim
    tb_arm = make_beam("4040", bin_d + 20.0, "Y")
    record_bom("右后方垃圾桶挂架", "欧标 4040", bin_d + 20.0, 2, "垃圾桶侧挂托架（桶口略低于桌面 15mm，方便直接清扫进桶）")
    parts.append(tag(tb_arm, "TrashBin_Bracket_L_4040", c_alu, Location((px_bin - bin_w / 2 - 20, 1000.0, 705))))
    parts.append(tag(tb_arm, "TrashBin_Bracket_R_4040", c_alu, Location((px_bin + bin_w / 2 + 20, 1000.0, 705))))

    # Hollow rectangular industrial trash bin with rim lip
    tb_outer = fillet(Box(bin_w, bin_d, bin_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=12.0)
    tb_inner = Location((0, 0, 12.0)) * fillet(Box(bin_w - 16, bin_d - 16, bin_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=8.0)
    tb_rim = Location((0, 0, bin_h - 14.0)) * Box(bin_w + 32, bin_d + 16, 14.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tb_rim_cut = Location((0, 0, bin_h - 16.0)) * Box(bin_w - 16, bin_d - 16, 20.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    trash_bin = (tb_outer - tb_inner) + (tb_rim - tb_rim_cut)
    parts.append(tag(trash_bin, "RightRear_TrashBin", Color(0.28, 0.31, 0.35, 1.0), Location((px_bin, bin_y_center, bin_z_bot))))

    arm_mount_pos = (gantry_x, gantry_y + 12.0, z_arm_mount)
    return Compound(label="AI_Workbench_P3C_V4_Final", children=parts), arm_mount_pos


# =============================================================================
# 4. BOM Writer
# =============================================================================

def write_bom_markdown(path: str):
    totals = defaultdict(float)
    lines = [
        "# AI 协作工作台 V4（最终精修版）— 40 系欧标铝型材下料清单 (BOM)",
        "",
        "桌面：`2000 × 1000 × 750 mm`（四边全 4080）｜ 立柱直通到顶 `2030 mm` ｜ 顶部相机横梁齐平",
        "龙门：2m X 轴横梁**正压架在**左右 1m Y 轴导轨上方 ｜ 后置单台 P3C 侧挂悬挑 + 45° 斜撑",
        "",
        "## 一、 铝型材切料明细",
        "",
        "| 所属模块 | 规格 | 单根长度 (mm) | 数量 (根) | 小计长度 (m) | 用途说明 |",
        "| :--- | :--- | :---: | :---: | :---: | :--- |",
    ]
    for section, profile, length_mm, qty, note in BOM_ITEMS:
        sub_m = (length_mm * qty) / 1000.0
        totals[profile] += sub_m
        lines.append(f"| {section} | {profile} | `{length_mm:.0f}` | {qty} | {sub_m:.2f} | {note} |")

    lines.extend([
        "",
        "## 二、 型材总用量汇总（采购建议含 8% 切割损耗）",
        "",
        "| 型材规格 | 净总长度 (m) | 建议采购 (m) |",
        "| :--- | :---: | :---: |",
    ])
    for prof, total_m in sorted(totals.items()):
        lines.append(f"| **{prof}** | `{total_m:.2f} m` | `{math.ceil(total_m * 1.08)} m` |")

    lines.extend([
        "",
        "## 三、 核心运动与传动件清单",
        "",
        "| 轴向 | 传动方案 | 规格与数量 |",
        "| :--- | :--- | :--- |",
        "| **Z 轴（四角整体升降）** | 4 根梯形丝杆 + 4 根直线导轨 | `Tr16×4` L=1150mm × 4 + POM 防背隙螺母 × 4 + `HGR15` L=1150mm × 4 + 57 闭环步进 × 4 |",
        "| **Y 轴（前后，左右两侧 1m）** | 双边滚珠丝杆 + 顶面直线导轨 | `SFU1610` L=900mm × 2 + `HGR15` L=920mm × 2（正压上置）+ 57 闭环步进 × 2 |",
        "| **X 轴（左右，单根 2m 4080 立放）** | 单边斜齿齿轮齿条 + 侧面双导轨 | `1.5M` 斜齿齿条 L=1740mm × 1 + `HGR15` L=1740mm × 2 + 57 闭环步进+5:1减速机 × 1 |",
        "| **机械臂** | 倒置完整版 V8.8 1.02m 超薄 QDD 臂 | 直接使用 `qdd-arm-cad/assembly_step/QDD_Arm_V88_Final_Deployed.step`（Ø118 法兰直锁 L 型板） |",
        "| **顶部视觉** | 顶部双无畸变俯视相机（齐平顶框） | 顶部 2 台低畸变定焦工业相机（各覆盖 1m×1m）+ 机械臂末端 D405 手眼相机 |",
    ])

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


# =============================================================================
# 5. VTK Offscreen Renderer (Workbench B-Rep + FULL-DETAIL V8.8 Arm Mesh!)
# =============================================================================

def hex_to_rgb(hex_str: str):
    h = hex_str.lstrip("#")
    return tuple(int(h[i:i+2], 16) / 255.0 for i in (0, 2, 4))


def render_v4_with_full_arm(compound: Compound, arm_mount_pos: tuple, out_dirs: list):
    import vtk

    def collect_leaves(obj, parent_loc=Location()):
        if isinstance(obj, Compound) and obj.children:
            acc = parent_loc * obj.location
            res = []
            for c in obj.children:
                res.extend(collect_leaves(c, acc))
            return res
        return [(obj, parent_loc)]

    leaves = collect_leaves(compound)
    print(f"Tessellating {len(leaves)} workbench solids + loading full-detail 21-part V8.8 QDD arm...")

    renderer = vtk.vtkRenderer()
    renderer.SetBackground(0.95, 0.96, 0.98)

    for pos, intensity in [((2900, -2900, 3800), 0.88), ((-2800, 2200, 2800), 0.45)]:
        light = vtk.vtkLight()
        light.SetPosition(*pos)
        light.SetFocalPoint(0, 750, 1000)
        light.SetIntensity(intensity)
        renderer.AddLight(light)

    def add_mesh_actor(verts_arr, tris_arr, rgb, opacity=1.0):
        pts = vtk.vtkPoints()
        for v in verts_arr:
            pts.InsertNextPoint(float(v[0]), float(v[1]), float(v[2]))
        cells = vtk.vtkCellArray()
        for t in tris_arr:
            cells.InsertNextCell(3)
            cells.InsertCellPoint(int(t[0]))
            cells.InsertCellPoint(int(t[1]))
            cells.InsertCellPoint(int(t[2]))
        poly = vtk.vtkPolyData(); poly.SetPoints(pts); poly.SetPolys(cells)
        norms = vtk.vtkPolyDataNormals(); norms.SetInputData(poly); norms.ComputePointNormalsOn(); norms.SetFeatureAngle(45.0); norms.Update()
        mapper = vtk.vtkPolyDataMapper(); mapper.SetInputConnection(norms.GetOutputPort())
        actor = vtk.vtkActor(); actor.SetMapper(mapper)
        actor.GetProperty().SetColor(*rgb)
        actor.GetProperty().SetOpacity(opacity)
        actor.GetProperty().SetSpecular(0.28); actor.GetProperty().SetSpecularPower(22)
        renderer.AddActor(actor)

    # 1) Add all workbench + P3C B-Rep solids
    for leaf, parent_loc in leaves:
        verts, tris = leaf.moved(parent_loc).tessellate(tolerance=1.8)
        if not verts or not tris:
            continue
        v_np = np.array([[v.X, v.Y, v.Z] for v in verts])
        rgba = tuple(leaf.color if leaf.color is not None else Color(0.7, 0.7, 0.7, 1.0))
        add_mesh_actor(v_np, tris, rgba[:3], rgba[3])

    # 2) Add FULL-DETAIL 21-part V8.8 QDD Arm from mesh_deployed.json (inverted under L-plate!)
    with open(ARM_MESH_JSON, "r", encoding="utf-8") as f:
        arm_parts = json.load(f)

    ax, ay, az = arm_mount_pos
    for part in arm_parts:
        v_raw = np.array(part["v"], dtype=np.float64).reshape(-1, 3)
        t_raw = np.array(part["t"], dtype=np.int32).reshape(-1, 3)
        # Invert arm: rotate 180 deg around X -> (x, -y, -z), then translate to arm_mount_pos!
        v_inv = np.empty_like(v_raw)
        v_inv[:, 0] = v_raw[:, 0] + ax
        v_inv[:, 1] = -v_raw[:, 1] + ay
        v_inv[:, 2] = -v_raw[:, 2] + az
        rgb = hex_to_rgb(part.get("color", "#64748b"))
        add_mesh_actor(v_inv, t_raw, rgb, 1.0)

    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(renderer); win.SetSize(1400, 1000)
    views = {
        "v4_iso_front_right.png": ((3200, -2500, 2350), (0, 720, 1000), (0, 0, 1)),
        "v4_iso_rear_right.png":  ((3000, 3200, 2100),  (0, 780, 950),  (0, 0, 1)),
        "v4_front_view.png":      ((0, -4000, 1060),    (0, 720, 1000), (0, 0, 1)),
        "v4_side_view.png":       ((4400, 780, 1060),   (0, 780, 1000), (0, 0, 1)),
    }
    for fname, (pos, focal, up) in views.items():
        cam = renderer.GetActiveCamera()
        cam.SetPosition(*pos); cam.SetFocalPoint(*focal); cam.SetViewUp(*up); cam.SetViewAngle(35)
        renderer.ResetCameraClippingRange(); win.Render()
        w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(win); w2i.Update()
        for d in out_dirs:
            w = vtk.vtkPNGWriter(); w.SetFileName(os.path.join(d, fname)); w.SetInputConnection(w2i.GetOutputPort()); w.Write()
        print(f"  Rendered {fname}")


def main():
    print("1/3 Building V4 workbench + cantilevered single P3C...")
    wb, arm_mount_pos = build_workbench_v4()

    step_path = os.path.join(ASM_DIR, "AI_Workbench_P3C_V4_FrameAndP3C.step")
    print(f"2/3 Exporting {step_path} ...")
    export_step(wb, step_path)

    bom_path = os.path.join(OUT_DIR, "BOM_Extrusions_V4.md")
    write_bom_markdown(bom_path)
    print(f"    Wrote {bom_path}")

    print("3/3 Rendering V4 previews with FULL-DETAIL V8.8 QDD Arm...")
    render_v4_with_full_arm(wb, arm_mount_pos, [PREVIEW_DIR, ART_DIR])
    print("V4 ALL DONE!")


if __name__ == "__main__":
    main()
