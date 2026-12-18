"""
CODESK V5 — External Z-Lift / Y-Rails + Fail-Safe Passive Arm Parking Cradle
==============================================================================
Key Mechanical & Safety Upgrades over V4:
  1. EXTERNAL Z-LIFT & Y-RAILS (ZERO tabletop footprint intrusion!):
     - 4x Z-axis HGR15 linear rails + Tr16x4 self-locking leadscrews + 57 motors
       moved to the OUTER (-X / +X) faces of the 4x 4080 corner columns!
     - Left & Right 1m elevating Y-axis 4080 side beams moved completely OUTSIDE
       the 2000 x 1000 mm tabletop envelope (X = +/-1056 mm, inner edge +/-1036 mm).
     - Dual SFU1610 Y-axis ballscrews mounted on the OUTER faces of the Y-beams
       (X = +/-1090 mm), completely away from hands and tabletop objects.
     - Single 2160 mm 4080 X-bridge spans across ON TOP of the external Y-carriages.
     - Mechanical lower Z hard-stops keep X-bridge safely above tabletop perimeter.
  2. PASSIVE FAIL-SAFE ARM PARKING CRADLE (Safe when powered off!):
     - Rigid dual-saddle U-cradle suspended from the rear-top 4040 frame
       (Y = 780..980 mm, Z = 1480..2010 mm), completely out of user sightline.
     - Two flared V-funnel TPU-lined saddles support the folded V8.8 QDD arm's
       upper arm/elbow and forearm/wrist from underneath with a 20 mm front lip.
     - Integrated docking limit switch confirms seated arm before power-off.
     - Combined with self-locking Tr16x4 Z-leadscrews, cutting power at Park pose
       causes ZERO drop — the entire arm rests dead-weight inside the cradle.
"""

import math
import os
from collections import defaultdict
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
    extrude,
    fillet,
)

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
CAD_DIR = os.path.dirname(SCRIPT_DIR)
REPO_DIR = os.path.dirname(CAD_DIR)
MEDIA_DIR = os.path.join(REPO_DIR, "media")
ART_DIR = r"C:\Users\nextb\.gemini\antigravity\brain\a24f0aca-411f-427d-adba-5ec079e2545d"

os.makedirs(MEDIA_DIR, exist_ok=True)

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
# 3. Passive Fail-Safe Arm Parking Cradle (Rear-Top Dual-Saddle U-Rest)
# =============================================================================

def make_passive_parking_cradle(
    z_cradle_seat: float = 1525.0,
    y_cradle_center: float = 835.0,
    x_cradle_center: float = 280.0,
    cradle_len: float = 720.0,
) -> Compound:
    """
    Passive Fail-Safe Mechanical Parking Cradle bolted to the rear-top 4040 frame:
      - 2 vertical 4040 drop hangers from rear top beam (Y=980, Z=1990) down to Z = z_cradle_seat - 22
      - 2 forward cantilever 4040 arms reaching Y = y_cradle_center
      - 1 rigid 4040 horizontal cradle rail along X (length = cradle_len)
      - 2 flared V-funnel TPU-lined U-saddles (Orange/Charcoal high-visibility safety pads)
        with 22mm front anti-roll lip so the folded QDD arm rests 100% dead-weight when powered off!
      - 1 docking limit switch + green SAFE-PARKED indicator beacon.
    """
    c_alu = Color(0.76, 0.78, 0.80, 1.0)
    c_bracket = Color(0.22, 0.25, 0.30, 1.0)
    c_tpu_orange = Color(0.92, 0.38, 0.12, 1.0)  # High-vis safety orange TPU pads
    c_green = Color(0.16, 0.80, 0.42, 1.0)

    kids = []
    z_rail_center = z_cradle_seat - 36.0
    z_top_under = 1990.0
    drop_len = z_top_under - (z_rail_center - 20.0)
    x_hanger_l = x_cradle_center - 240.0
    x_hanger_r = x_cradle_center + 240.0

    # Two vertical 4040 drop posts bolted to rear top beam (Y=980)
    drop_post = make_beam("4040", drop_len, "Z")
    record_bom("机械臂断电安全停靠托架", "欧标 4040", drop_len, 2, "后顶部下垂吊臂（锁在后顶 4040 横梁下方，承托停靠托架）")
    kids.append(tag(drop_post, "ParkCradle_DropPost_L", c_alu, Location((x_hanger_l, 980.0, z_rail_center - 20.0))))
    kids.append(tag(drop_post, "ParkCradle_DropPost_R", c_alu, Location((x_hanger_r, 980.0, z_rail_center - 20.0))))

    # Two forward cantilever arms reaching from Y=960 forward to Y=y_cradle_center-20
    arm_len = 960.0 - (y_cradle_center - 20.0)
    fwd_arm = make_beam("4040", arm_len, "Y")
    record_bom("机械臂断电安全停靠托架", "欧标 4040", arm_len, 2, "托架前伸悬臂（将双鞍座定位在机械臂折叠正下方）")
    kids.append(tag(fwd_arm, "ParkCradle_FwdArm_L", c_alu, Location((x_hanger_l, y_cradle_center - 20.0, z_rail_center))))
    kids.append(tag(fwd_arm, "ParkCradle_FwdArm_R", c_alu, Location((x_hanger_r, y_cradle_center - 20.0, z_rail_center))))

    # Gusset brackets at L-joints for rock-solid zero-flex support
    gusset = Box(16.0, 70.0, 70.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    kids.append(tag(gusset, "ParkCradle_Gusset_L", c_bracket, Location((x_hanger_l, 935.0, z_rail_center + 45.0))))
    kids.append(tag(gusset, "ParkCradle_Gusset_R", c_bracket, Location((x_hanger_r, 935.0, z_rail_center + 45.0))))

    # Horizontal cradle spine beam along X
    spine = make_beam("4040", cradle_len, "X")
    record_bom("机械臂断电安全停靠托架", "欧标 4040", cradle_len, 1, "停靠托架主承托横杆（安装双 V 型缓冲鞍座）")
    kids.append(tag(spine, "ParkCradle_Spine_4040", c_alu, Location((x_cradle_center - cradle_len / 2.0, y_cradle_center, z_rail_center))))

    # Dual flared U-shaped TPU-lined saddles:
    #   Saddle 1 (Elbow / Upper-Arm support) & Saddle 2 (Forearm / Wrist support)
    def make_saddle(width_x: float, inner_w_y: float):
        # Aluminum U-base + orange TPU V-cradle liner with front & rear retaining lips
        base = Box(width_x, inner_w_y + 40.0, 16.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        lip_front = Location((0, -(inner_w_y / 2.0 + 11.0), 16.0)) * Box(width_x, 22.0, 42.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        lip_rear = Location((0, +(inner_w_y / 2.0 + 11.0), 16.0)) * Box(width_x, 22.0, 42.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        # Flared top guide chamfers (outer wideners)
        pad_floor = Location((0, 0, 16.0)) * Box(width_x - 8.0, inner_w_y, 6.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        return base + lip_front + lip_rear, pad_floor

    s1_body, s1_pad = make_saddle(120.0, 96.0)
    s2_body, s2_pad = make_saddle(120.0, 86.0)

    for s_name, sx, body, pad in [
        ("ElbowSaddle", x_cradle_center - 190.0, s1_body, s1_pad),
        ("WristSaddle", x_cradle_center + 210.0, s2_body, s2_pad),
    ]:
        z_base = z_rail_center + 20.0
        kids.append(tag(body, f"ParkCradle_{s_name}_Body", c_tpu_orange, Location((sx, y_cradle_center, z_base))))
        kids.append(tag(pad, f"ParkCradle_{s_name}_TPUPad", c_bracket, Location((sx, y_cradle_center, z_base))))

    # Docking confirmation micro-switch + green SAFE-PARKED status indicator on front of spine
    sw = Box(28.0, 22.0, 14.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    led = Box(60.0, 10.0, 18.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    kids.append(tag(sw, "ParkCradle_DockLimitSwitch", c_bracket, Location((x_cradle_center - 190.0, y_cradle_center, z_rail_center + 38.0))))
    kids.append(tag(led, "ParkCradle_SafeStatusLED", c_green, Location((x_cradle_center, y_cradle_center - 24.0, z_rail_center))))

    return Compound(label="Passive_FailSafe_Arm_Parking_Cradle", children=kids)


# =============================================================================
# 4. V5 Workbench Frame (External Z/Y Rails + Passive Arm Parking Cradle)
# =============================================================================

def build_workbench_v5(
    mode: str = "working",
):
    """
    mode = 'working': gantry in mid-desk working position (Y=540, X=-240, Z_y=1560)
    mode = 'parked' : gantry at rear-top SAFE PARK position (Y=820, X=0, Z_y=1560),
                      arm folded horizontally and seated dead-weight inside the passive cradle!
    """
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
    c_stop = Color(0.88, 0.26, 0.18, 1.0)

    parts = []

    # -------------------------------------------------------------------------
    # A. 4 Corner EU 4080 Columns STRAIGHT TO THE VERY TOP (Z = 40 .. 2030)
    # -------------------------------------------------------------------------
    foot_solid = Cylinder(24, 18, align=(Align.CENTER, Align.CENTER, Align.MIN)) + (
        Location((0, 0, 18)) * Cylinder(8, 22, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    for i, (fx, fy) in enumerate([
        (-980, 40), (980, 40), (-980, 960), (0, 980), (980, 960),
    ]):
        parts.append(tag(foot_solid, f"Desk_Foot_{i+1}", c_foot, Location((fx, fy, 0))))

    col_4080 = make_beam("4080", 1990.0, "Z", wide_axis="Y")
    record_bom("主工作台框架", "欧标 4080 (重型)", 1990.0, 4, "4 根主立柱直通到顶（外侧面装外置 Z 轴导轨 + Tr16 自锁丝杆，不侵占桌面）")
    for name, (cx, cy) in [
        ("Col_4080_FrontLeft", (-980, 40)),
        ("Col_4080_FrontRight", (980, 40)),
        ("Col_4080_RearLeft", (-980, 960)),
        ("Col_4080_RearRight", (980, 960)),
    ]:
        parts.append(tag(col_4080, name, c_alu, Location((cx, cy, 40))))

    col_rear_mid = make_beam("4040", 605.0, "Z")
    record_bom("主工作台框架", "欧标 4040", 605.0, 1, "后方居中辅助支撑短腿")
    parts.append(tag(col_rear_mid, "Col_RearCenter_Lower_4040", c_alu, Location((0, 980, 40))))

    # ALL 4 PERIMETER BEAMS SUPPORTING TABLETOP = EU 4080 VERTICAL (Z = 645..725)
    beam_desk_x = make_beam("4080", 1920.0, "X", wide_axis="Z")
    record_bom("桌面四边承重框", "欧标 4080 (重型)", 1920.0, 2, "桌面前后两条 2m 承重主梁（竖放 80mm 高）")
    parts.append(tag(beam_desk_x, "Desk_Perimeter_Front_4080", c_alu, Location((-960, 20, 685))))
    parts.append(tag(beam_desk_x, "Desk_Perimeter_Rear_4080", c_alu, Location((-960, 980, 685))))

    beam_desk_y_side = make_beam("4080", 840.0, "Y", wide_axis="Z")
    record_bom("桌面四边承重框", "欧标 4080 (重型)", 840.0, 2, "桌面左右两条 1m 承重侧梁")
    parts.append(tag(beam_desk_y_side, "Desk_Perimeter_Left_4080", c_alu, Location((-980, 80, 685))))
    parts.append(tag(beam_desk_y_side, "Desk_Perimeter_Right_4080", c_alu, Location((980, 80, 685))))

    beam_desk_rib = make_beam("4040", 920.0, "Y")
    record_bom("桌面四边承重框", "欧标 4040", 920.0, 3, "桌面内部横向加强筋")
    for name, rx in [("Desk_Rib_MidLeft", -480), ("Desk_Rib_Center", 0), ("Desk_Rib_MidRight", 480)]:
        parts.append(tag(beam_desk_rib, name, c_alu, Location((rx, 40, 705))))

    tie_y = make_beam("4040", 840.0, "Y")
    record_bom("主工作台框架", "欧标 4040", 840.0, 2, "左右下侧拉杆")
    parts.append(tag(tie_y, "Desk_LowerTie_Left", c_alu, Location((-980, 80, 200))))
    parts.append(tag(tie_y, "Desk_LowerTie_Right", c_alu, Location((980, 80, 200))))

    tie_rear_half = make_beam("4040", 940.0, "X")
    record_bom("主工作台框架", "欧标 4040", 940.0, 2, "后方下侧拉杆")
    parts.append(tag(tie_rear_half, "Desk_LowerTie_RearLeft", c_alu, Location((-960, 980, 200))))
    parts.append(tag(tie_rear_half, "Desk_LowerTie_RearRight", c_alu, Location((20, 980, 200))))

    # Tabletop 2000 x 1000 x 25 mm (Z = 725..750), 100% clear inside!
    tabletop = Location((0, 500.0, 725.0)) * Box(2000.0, 1000.0, 25.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for cx, cy in [(-980, 40), (980, 40), (-980, 960), (980, 960)]:
        tabletop = tabletop - (Location((cx, cy, 720.0)) * Box(42.0, 82.0, 35.0, align=(Align.CENTER, Align.CENTER, Align.MIN)))
    parts.append(tag(tabletop, "Workbench_Tabletop_2000x1000x25", c_desk))

    # -------------------------------------------------------------------------
    # B. Top Fixed Perimeter + 2 Camera Bars ALL FLUSH IN SAME PLANE (Z = 1990..2030)
    # -------------------------------------------------------------------------
    top_x = make_beam("4040", 1920.0, "X")
    record_bom("顶部齐平固定相机框", "欧标 4040", 1920.0, 2, "顶部前后固定横梁（与立柱顶面齐平 Z=2030）")
    parts.append(tag(top_x, "TopFlush_Beam_Front_4040", c_alu, Location((-960, 20, 2010))))
    parts.append(tag(top_x, "TopFlush_Beam_Rear_4040", c_alu, Location((-960, 980, 2010))))

    top_y = make_beam("4040", 840.0, "Y")
    record_bom("顶部齐平固定相机框", "欧标 4040", 840.0, 2, "顶部左右固定侧梁（与立柱顶面齐平）")
    parts.append(tag(top_y, "TopFlush_Beam_Left_4040", c_alu, Location((-980, 80, 2010))))
    parts.append(tag(top_y, "TopFlush_Beam_Right_4040", c_alu, Location((980, 80, 2010))))

    cam_bar = make_beam("4040", 920.0, "Y")
    record_bom("顶部齐平固定相机框", "欧标 4040", 920.0, 2, "顶部双无畸变相机安装横梁（与顶框齐平）")
    for label, cx in [("Left", -500.0), ("Right", 500.0)]:
        parts.append(tag(cam_bar, f"TopFlush_CameraBar_{label}_4040", c_alu, Location((cx, 40, 2010))))
        parts.append(make_overhead_camera(f"Overhead_DistortionFree_Camera_{label}").moved(Location((cx, 500.0, 1990))))

    t5_base = Box(1200.0, 22.0, 14.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    t5_diffuser = Box(1180.0, 18.0, 16.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for lbl, ty in [("Front", 20.0), ("Rear", 980.0)]:
        parts.append(tag(t5_base, f"Overhead_LED_T5_1200mm_{lbl}_Housing", c_alu, Location((0, ty, 1976))))
        parts.append(tag(t5_diffuser, f"Overhead_LED_T5_1200mm_{lbl}_Diffuser", c_led, Location((0, ty, 1960))))

    # -------------------------------------------------------------------------
    # C. [V5 UPGRADE] EXTERNAL 4-Corner Tr16x4 Leadscrew + HGR15 Z-Lift System
    #    Mounted on the OUTER ±X faces (X = -1000 outward / +1000 outward)!
    #    ZERO intrusion into the 2000 x 1000 mm tabletop working envelope!
    # -------------------------------------------------------------------------
    z_rail_solid = Box(15.0, 15.0, 1150.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_screw_solid = Cylinder(8.0, 1150.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_bearing = Box(36.0, 36.0, 22.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_motor = Box(57.0, 57.0, 76.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_hardstop = Box(32.0, 80.0, 24.0, align=(Align.CENTER, Align.CENTER, Align.MIN))

    z_y_beam = 1560.0 if mode == "working" else 1585.0
    z_carrier_plate = Box(16.0, 84.0, 96.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))

    for code, cx, cy, x_out_sign, y_rail, y_screw in [
        ("FL", -980,  40, -1,  20,  60),
        ("RL", -980, 960, -1, 980, 940),
        ("FR",  980,  40, +1,  20,  60),
        ("RR",  980, 960, +1, 980, 940),
    ]:
        x_face = cx + x_out_sign * 20.0          # -1000 or +1000 (outer face of 4080 column)
        x_rail = x_face + x_out_sign * 7.5       # -1007.5 or +1007.5
        x_screw = x_face + x_out_sign * 18.0     # -1018.0 or +1018.0
        x_plate = x_face + x_out_sign * 28.0     # -1028.0 or +1028.0

        parts.append(tag(z_rail_solid, f"Z_Ext_HGR15_Rail_{code}", c_rail, Location((x_rail, y_rail, 820))))
        parts.append(tag(z_screw_solid, f"Z_Ext_Tr16_Leadscrew_{code}", c_screw, Location((x_screw, y_screw, 820))))
        parts.append(tag(z_bearing, f"Z_Ext_Bearing_Bot_{code}", c_bracket, Location((x_screw, y_screw, 810))))
        parts.append(tag(z_bearing, f"Z_Ext_Bearing_Top_{code}", c_bracket, Location((x_screw, y_screw, 1968))))
        parts.append(tag(z_motor, f"Z_Ext_Stepper57_{code}", c_motor, Location((x_screw, y_screw, 1995))))
        parts.append(tag(z_carrier_plate, f"Z_Ext_LiftCarrier_{code}", c_bracket, Location((x_plate, cy, z_y_beam))))
        # Red mechanical lower hard-stop block above tabletop height (Z = 840)
        parts.append(tag(z_hardstop, f"Z_Ext_HardStop_{code}", c_stop, Location((x_face + x_out_sign * 16.0, cy, 835))))

    # -------------------------------------------------------------------------
    # D. [V5 UPGRADE] EXTERNAL Elevating Y-Axis Side Beams (X = +/-1056 mm)
    #    100% OUTSIDE the +/-1000 mm tabletop perimeter!
    # -------------------------------------------------------------------------
    x_yside = 1056.0  # Inner face at +/-1036 mm (36 mm clear OUTSIDE the tabletop edge!)
    y_side_beam = make_beam("4080", 1000.0, "Y", wide_axis="Z")
    record_bom("外置升降 Y 轴两侧导轨梁", "欧标 4080 (重型)", 1000.0, 2, "左右外置 1m 升降纵梁（完全在桌面外侧 X=±1056，零侵占桌面）")
    parts.append(tag(y_side_beam, "Gantry_Y_ExtSideBeam_Left_4080", c_alu_gantry, Location((-x_yside, 0, z_y_beam))))
    parts.append(tag(y_side_beam, "Gantry_Y_ExtSideBeam_Right_4080", c_alu_gantry, Location((x_yside, 0, z_y_beam))))

    # HGR15 rails mounted ON TOP of external Y-axis 4080 side beams
    y_rail = Box(15.0, 920.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts.append(tag(y_rail, "Gantry_Y_ExtHGR15_Top_Left", c_rail, Location((-x_yside, 500, z_y_beam + 40))))
    parts.append(tag(y_rail, "Gantry_Y_ExtHGR15_Top_Right", c_rail, Location((x_yside, 500, z_y_beam + 40))))

    # Dual SFU1610 ballscrews mounted on OUTER faces of external Y-beams (X = +/-1090 mm)
    y_screw = Rotation(-90, 0, 0) * Cylinder(8.0, 900.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    y_motor = Box(57.0, 76.0, 57.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(y_screw, "Gantry_Y_ExtSFU1610_Left", c_screw, Location((-x_yside - 34, 50, z_y_beam + 15))))
    parts.append(tag(y_screw, "Gantry_Y_ExtSFU1610_Right", c_screw, Location((x_yside + 34, 50, z_y_beam + 15))))
    parts.append(tag(y_motor, "Gantry_Y_ExtStepper57_Left", c_motor, Location((-x_yside - 34, 985, z_y_beam + 15))))
    parts.append(tag(y_motor, "Gantry_Y_ExtStepper57_Right", c_motor, Location((x_yside + 34, 985, z_y_beam + 15))))

    # -------------------------------------------------------------------------
    # E. SINGLE 2160mm Moving X-Bridge (4080 VERTICAL) Spanning Across External Y-Carriages
    # -------------------------------------------------------------------------
    if mode == "working":
        gantry_y = 540.0
        gantry_x = -240.0
    else:
        # Parked at rear-top right above the passive dual-saddle parking cradle!
        gantry_y = 823.0
        gantry_x = -120.0

    y_car = Box(56.0, 110.0, 24.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts.append(tag(y_car, "Gantry_Y_ExtCarriage_Left", c_bracket, Location((-x_yside, gantry_y, z_y_beam + 55))))
    parts.append(tag(y_car, "Gantry_Y_ExtCarriage_Right", c_bracket, Location((x_yside, gantry_y, z_y_beam + 55))))

    z_xbridge = z_y_beam + 119.0
    x_bridge_len = 2168.0  # Spans from -1084 to +1084 across both external Y-carriages!
    x_bridge = make_beam("4080", x_bridge_len, "X", wide_axis="Z")
    record_bom("移动 X 轴单根主横梁", "欧标 4080 (重型)", x_bridge_len, 1, "单根 2.17m X 轴移动横梁（跨骑在左右外置 Y 轴滑座正上方）")
    parts.append(tag(x_bridge, "Gantry_X_Bridge_2168mm_4080", c_alu_gantry, Location((-x_bridge_len / 2.0, gantry_y, z_xbridge))))

    x_rail = Box(1880.0, 15.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(x_rail, "Gantry_X_HGR15_Top", c_rail, Location((0, gantry_y - 27.5, z_xbridge + 20))))
    parts.append(tag(x_rail, "Gantry_X_HGR15_Bot", c_rail, Location((0, gantry_y - 27.5, z_xbridge - 20))))

    x_rack = Box(1880.0, 15.0, 15.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(x_rack, "Gantry_X_HelicalRack_1_5M", c_rack, Location((0, gantry_y - 27.5, z_xbridge))))

    l_vert = Box(140.0, 14.0, 94.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    l_horiz = Box(140.0, 130.0, 12.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    z_arm_mount = z_xbridge - 58.0
    parts.append(tag(l_vert, "Gantry_X_LPlate_Vert", c_bracket, Location((gantry_x, gantry_y - 46, z_xbridge - 6))))
    parts.append(tag(l_horiz, "Gantry_X_LPlate_Horiz", c_bracket, Location((gantry_x, gantry_y + 12, z_arm_mount))))

    x_motor = Box(57.0, 88.0, 57.0, align=(Align.CENTER, Align.CENTER, Align.CENTER))
    parts.append(tag(x_motor, "Gantry_X_Stepper57_Gearbox", c_motor, Location((gantry_x + 42, gantry_y - 95, z_xbridge))))

    # -------------------------------------------------------------------------
    # E2. [V5 UPGRADE] Passive Fail-Safe Mechanical Arm Parking Cradle
    #     Fixed to the rear-top frame (Y = 835, X = +280, Z_seat = 1525)
    # -------------------------------------------------------------------------
    parts.append(
        make_passive_parking_cradle(
            z_cradle_seat=1500.0,
            y_cradle_center=835.0,
            x_cradle_center=300.0,
            cradle_len=740.0,
        )
    )

    # -------------------------------------------------------------------------
    # F. Rear Utility Zone (behind Y = 1000, zero tabletop footprint lost!)
    # -------------------------------------------------------------------------
    px_p3c = -560.0
    sh_w, sh_d = 460.0, 560.0
    sh_y_start = 1000.0
    sh_y_center = sh_y_start + sh_d / 2.0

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
    record_bom("左后方 P3C 侧挂悬挑架", "欧标 4040", strut_len, 2, "45° 斜撑杆")
    parts.append(tag(strut_solid, "P3C_Diagonal_Strut_Left_4040", c_alu, Location((px_p3c - sh_w / 2 + 20, 1000, 210))))
    parts.append(tag(strut_solid, "P3C_Diagonal_Strut_Right_4040", c_alu, Location((px_p3c + sh_w / 2 - 20, 1000, 210))))

    cant_plate = Box(sh_w, sh_d, 25.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    parts.append(tag(cant_plate, "P3C_Cantilever_TopPlate", c_alu_gantry, Location((px_p3c, sh_y_center, 725))))
    parts.append(make_bambu_p3c("Bambu_P3C_LeftRear").moved(Location((px_p3c, sh_y_center, 750))))

    # Center Rear: 3-Tier Modular Screw & Parts Organizer Rack
    rk_w, rk_d, rk_h = 540.0, 240.0, 520.0
    rk_children = []
    rk_post = make_beam("4040", 600.0, "Z")
    record_bom("中后方螺丝/零件架", "欧标 4040", 600.0, 2, "螺丝架左右立柱")
    rk_children.append(tag(rk_post, "ScrewRack_Post_L", c_alu, Location((-rk_w / 2 + 20, 220, 665))))
    rk_children.append(tag(rk_post, "ScrewRack_Post_R", c_alu, Location((rk_w / 2 - 20, 220, 665))))

    rk_arm = make_beam("4040", rk_d, "Y")
    record_bom("中后方螺丝/零件架", "欧标 4040", rk_d, 2, "螺丝架底部短悬挑支撑")
    rk_children.append(tag(rk_arm, "ScrewRack_Arm_L", c_alu, Location((-rk_w / 2 + 20, 0, 705))))
    rk_children.append(tag(rk_arm, "ScrewRack_Arm_R", c_alu, Location((rk_w / 2 - 20, 0, 705))))

    back_panel = Box(rk_w - 20, 6.0, rk_h, align=(Align.CENTER, Align.CENTER, Align.MIN))
    rk_children.append(tag(back_panel, "ScrewRack_BackPanel", c_alu_gantry, Location((0, 238, 745))))

    bin_colors = [
        Color(0.20, 0.52, 0.82, 1.0),
        Color(0.88, 0.58, 0.16, 1.0),
        Color(0.22, 0.66, 0.48, 1.0),
    ]
    shelf_plate = Box(rk_w - 40, 200.0, 8.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bin_outer = Box(88.0, 175.0, 82.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bin_inner = Location((0, -10.0, 8.0)) * Box(78.0, 165.0, 82.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    bin_solid = bin_outer - bin_inner

    for tier_idx, z_shelf in enumerate([755.0, 915.0, 1075.0]):
        rk_children.append(tag(shelf_plate, f"ScrewRack_Shelf_{tier_idx+1}", c_alu_gantry, Location((0, 115, z_shelf))))
        for col_idx in range(5):
            bx = -196.0 + col_idx * 98.0
            rk_children.append(tag(bin_solid, f"ScrewBin_T{tier_idx+1}_C{col_idx+1}", bin_colors[tier_idx], Location((bx, 115, z_shelf + 8.0))))
    parts.append(Compound(label="CenterRear_ScrewOrganizerRack", children=rk_children).moved(Location((0, 1000.0, 0))))

    # Right Rear: Suspended Trash Bin
    px_bin = 580.0
    bin_w, bin_d, bin_h = 380.0, 340.0, 460.0
    bin_y_center = 1005.0 + bin_d / 2.0
    bin_z_top = 735.0
    bin_z_bot = bin_z_top - bin_h

    tb_arm = make_beam("4040", bin_d + 20.0, "Y")
    record_bom("右后方垃圾桶挂架", "欧标 4040", bin_d + 20.0, 2, "垃圾桶侧挂托架")
    parts.append(tag(tb_arm, "TrashBin_Bracket_L_4040", c_alu, Location((px_bin - bin_w / 2 - 20, 1000.0, 705))))
    parts.append(tag(tb_arm, "TrashBin_Bracket_R_4040", c_alu, Location((px_bin + bin_w / 2 + 20, 1000.0, 705))))

    tb_outer = fillet(Box(bin_w, bin_d, bin_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=12.0)
    tb_inner = Location((0, 0, 12.0)) * fillet(Box(bin_w - 16, bin_d - 16, bin_h, align=(Align.CENTER, Align.CENTER, Align.MIN)).edges().filter_by(Axis.Z), radius=8.0)
    tb_rim = Location((0, 0, bin_h - 14.0)) * Box(bin_w + 32, bin_d + 16, 14.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    tb_rim_cut = Location((0, 0, bin_h - 16.0)) * Box(bin_w - 16, bin_d - 16, 20.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    trash_bin = (tb_outer - tb_inner) + (tb_rim - tb_rim_cut)
    parts.append(tag(trash_bin, "RightRear_TrashBin", Color(0.28, 0.31, 0.35, 1.0), Location((px_bin, bin_y_center, bin_z_bot))))

    arm_mount_pos = (gantry_x, gantry_y + 12.0, z_arm_mount)
    return Compound(label=f"CODESK_V5_{mode}", children=parts), arm_mount_pos


def write_bom_v5(path: str):
    totals = defaultdict(float)
    lines = [
        "# CODESK V5（外置升降 + 断电安全停靠版）— 铝型材与安全结构 BOM",
        "",
        "核心升级：",
        "1. **Z 轴升降滑轨/丝杆与 Y 轴侧梁全部外置（`X = ±1056 mm`）**：零侵占 `2000 × 1000 mm` 桌面空间，最低行程不夹手、不撞桌面物品；带红色下限位硬挡块。",
        "2. **顶部后侧无源双鞍座机械臂停靠托架**：机械臂平折回位后坐实于双 TPU 缓冲 U 型鞍座（含 22 mm 前防滑挡唇 + 到位微动开关），配合四角自锁 Tr16 丝杆，**断电后整机零下坠、绝不砸桌**。",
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
        "## 二、 型材总用量汇总（含 8% 切割损耗建议）",
        "",
        "| 型材规格 | 净总长度 (m) | 建议采购 (m) |",
        "| :--- | :---: | :---: |",
    ])
    for prof, total_m in sorted(totals.items()):
        lines.append(f"| **{prof}** | `{total_m:.2f} m` | `{math.ceil(total_m * 1.08)} m` |")

    lines.extend([
        "",
        "## 三、 V5 新增安全与停靠件",
        "",
        "- **Z 轴外置机械下限位块 × 4**：锁死在 4080 立柱外侧 `Z = 835 mm`，物理杜绝误操作撞桌。",
        "- **机械臂停靠双 V 型缓冲鞍座 × 2**：PETG/铝合金骨架 + 95A TPU 软垫，前侧 22 mm 防滚挡唇，±10 mm 喇叭口自对中。",
        "- **停靠到位微动开关 + 绿色状态灯 × 1**：机械臂坐实后闭合信号，联动安全继电器/软关机确认断电安全。",
    ])
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
