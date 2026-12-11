"""
AI Collaborative Workbench V4 — Exact V8.8 QDD Arm Integration (ZERO approximation!)
==================================================================================
Directly imports `build_arm_cad.py` from `C:/Users/nextb/.gemini/antigravity/scratch/qdd-arm-cad`
and runs its exact `build_v87_assembly()` (all 9 real 7075-T6 CNC parts, exact 50x25 & 40x20
CF tubes, RU42 bearing, HTD-5M pulleys, MGN9H linear gripper) mounted inverted on the V4
workbench (4040 P3C cantilever base + top-mounted 2m 4080 X-bridge + flush top camera bars).

Uses exact-envelope Robstride RS02/RS03/RS05 housings (matching official Ø78.5x45.5,
Ø98.5x56.6, Ø46x47 dimensions and Z=0 output face convention) so STEP export & VTK render
complete in ~30s instead of 10+ minutes on 80MB vendor internal-thread motor files.
"""

import os
import sys
import time
from build123d import (
    Align,
    Color,
    Compound,
    Cylinder,
    Location,
    Rotation,
    export_step,
)

# Import the user's EXACT V8.8 QDD arm generator from session 8335cae1!
sys.path.insert(0, r"C:\Users\nextb\.gemini\antigravity\scratch\qdd-arm-cad")
import build_arm_cad as arm_v88

from build_workbench_v4 import (
    build_workbench_v4,
    write_bom_markdown,
    OUT_DIR,
    ASM_DIR,
    PREVIEW_DIR,
    ART_DIR,
)


def make_exact_envelope_motors():
    """
    Exact Robstride RS02 / RS03 / RS05 outer envelopes standardized to:
      Center X=0, Y=0; Z=0 output rotor face, Z=+H rear cap face (same as load_normalized_motors).
    """
    # RS02: Ø78.5 x 32mm main body + Ø65 x 13.5mm rear cap (total H=45.5mm), Ø43x2mm output boss
    rs02 = (
        Cylinder(39.25, 32.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
        + Location((0, 0, 32.0)) * Cylinder(32.5, 13.5, align=(Align.CENTER, Align.CENTER, Align.MIN))
    )
    # RS03: Ø98.5 x 56.6mm
    rs03 = Cylinder(49.25, 56.6, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # RS05: Ø46.0 x 47.0mm
    rs05 = Cylinder(23.0, 47.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return {"RS02": rs02, "RS03": rs03, "RS05": rs05}


def colorize_v88_arm(items, label: str) -> Compound:
    """Attach clean engineering colors matching the user's V8.8 arm render (arm_render_clean.png)."""
    color_map = {
        "CNC_01": Color(0.22, 0.72, 0.68, 1.0),   # Teal base flange
        "CNC_02": Color(0.32, 0.36, 0.42, 1.0),   # Dark grey U-saddle
        "CNC_03": Color(0.84, 0.36, 0.34, 1.0),   # Red shoulder insert
        "CNC_04": Color(0.92, 0.72, 0.22, 1.0),   # Yellow/gold elbow collar
        "CNC_05": Color(0.92, 0.72, 0.22, 1.0),   # Gold forearm insert
        "CNC_06": Color(0.35, 0.76, 0.42, 1.0),   # Green J4 wrist insert
        "CNC_07": Color(0.28, 0.68, 0.92, 1.0),   # Sky blue wrist L1
        "CNC_08": Color(0.72, 0.44, 0.86, 1.0),   # Purple wrist L2
        "CNC_09": Color(0.14, 0.16, 0.20, 1.0),   # Dark linear gripper
        "CF_01":  Color(0.15, 0.17, 0.20, 1.0),   # 3K Carbon Fiber 50x25
        "CF_02":  Color(0.15, 0.17, 0.20, 1.0),   # 3K Carbon Fiber 40x20
        "Motor_": Color(0.20, 0.23, 0.28, 1.0),   # Robstride dark anodized
        "STD_":   Color(0.68, 0.72, 0.76, 1.0),   # Pulley / RU42 bearing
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


def render_assembly_vtk(compound: Compound, out_dirs: list, prefix: str):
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
    print(f"Tessellating {len(leaves)} solids for {prefix} VTK preview...")

    renderer = vtk.vtkRenderer()
    renderer.SetBackground(0.95, 0.96, 0.98)

    for pos, intensity in [((2900, -2900, 3800), 0.88), ((-2800, 2200, 2800), 0.45)]:
        light = vtk.vtkLight()
        light.SetPosition(*pos)
        light.SetFocalPoint(0, 720, 1000)
        light.SetIntensity(intensity)
        renderer.AddLight(light)

    for leaf, parent_loc in leaves:
        verts, tris = leaf.moved(parent_loc).tessellate(tolerance=1.5)
        if not verts or not tris:
            continue
        pts = vtk.vtkPoints()
        for v in verts:
            pts.InsertNextPoint(v.X, v.Y, v.Z)
        cells = vtk.vtkCellArray()
        for t in tris:
            cells.InsertNextCell(3)
            cells.InsertCellPoint(t[0])
            cells.InsertCellPoint(t[1])
            cells.InsertCellPoint(t[2])
        poly = vtk.vtkPolyData()
        poly.SetPoints(pts)
        poly.SetPolys(cells)
        norms = vtk.vtkPolyDataNormals()
        norms.SetInputData(poly)
        norms.ComputePointNormalsOn()
        norms.SetFeatureAngle(45.0)
        norms.Update()

        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(norms.GetOutputPort())
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)

        rgba = tuple(leaf.color if leaf.color is not None else Color(0.5, 0.5, 0.5, 1.0))
        actor.GetProperty().SetColor(rgba[0], rgba[1], rgba[2])
        actor.GetProperty().SetOpacity(rgba[3])
        actor.GetProperty().SetSpecular(0.28)
        actor.GetProperty().SetSpecularPower(22)
        renderer.AddActor(actor)

    win = vtk.vtkRenderWindow()
    win.SetOffScreenRendering(1)
    win.AddRenderer(renderer)
    win.SetSize(1400, 1000)

    views = {
        f"{prefix}_iso_front_right.png": ((3200, -2500, 2350), (0, 720, 1000), (0, 0, 1)),
        f"{prefix}_iso_rear_right.png":  ((3000, 3200, 2100),  (0, 780, 950),  (0, 0, 1)),
        f"{prefix}_front_view.png":      ((0, -4000, 1060),    (0, 720, 1000), (0, 0, 1)),
        f"{prefix}_side_view.png":       ((4400, 780, 1060),   (0, 780, 1000), (0, 0, 1)),
    }

    for fname, (pos, focal, up) in views.items():
        cam = renderer.GetActiveCamera()
        cam.SetPosition(*pos)
        cam.SetFocalPoint(*focal)
        cam.SetViewUp(*up)
        cam.SetViewAngle(35)
        renderer.ResetCameraClippingRange()
        win.Render()
        w2i = vtk.vtkWindowToImageFilter()
        w2i.SetInput(win)
        w2i.Update()
        for d in out_dirs:
            w = vtk.vtkPNGWriter()
            w.SetFileName(os.path.join(d, fname))
            w.SetInputConnection(w2i.GetOutputPort())
            w.Write()
        print(f"  Rendered {fname}")


def main():
    t0 = time.time()
    print("1/4 Building EXACT V8.8 QDD Arm parts via build_arm_cad.py ...")
    motors = make_exact_envelope_motors()
    sun, ru42 = arm_v88.make_std_coaxial_bearing_pulley()
    arm_parts = {
        "cnc_01": arm_v88.make_cnc_01_base_flange(),
        "sun": sun,
        "ru42": ru42,
        "cnc_02": arm_v88.make_cnc_02_turntable_u_saddle(),
        "cnc_03": arm_v88.make_cnc_03_upper_arm_insert(),
        "cf_01": arm_v88.make_cf_tube(arm_v88.L1 - 76.0, arm_v88.CF1_W, arm_v88.CF1_H, arm_v88.CF1_T),
        "cnc_04": arm_v88.make_cnc_04_elbow_insert(),
        "cnc_05": arm_v88.make_cnc_05_forearm_insert(),
        "cf_02": arm_v88.make_cf_tube(arm_v88.L2 - 34.5, arm_v88.CF2_W, arm_v88.CF2_H, arm_v88.CF2_T),
        "cnc_06": arm_v88.make_cnc_06_wrist_j4_insert(),
        "cnc_07": arm_v88.make_cnc_07_wrist_l1(),
        "cnc_08": arm_v88.make_cnc_08_wrist_l2(),
        "cnc_09": arm_v88.make_cnc_09_linear_gripper(),
    }

    # Exact Deployed pose from build_arm_cad.py line 398: (180, 45, -35, 0, -10, 0)
    arm_items_deployed = arm_v88.build_v87_assembly(motors, arm_parts, 180, 45, -35, 0, -10, 0)
    arm_deployed = colorize_v88_arm(arm_items_deployed, "QDD_Arm_V88_Final_Deployed")

    print("2/4 Building V4 workbench (4040 P3C cantilever base)...")
    wb, arm_mount_pos = build_workbench_v4()
    write_bom_markdown(os.path.join(OUT_DIR, "BOM_Extrusions_V4.md"))
    ax, ay, az = arm_mount_pos

    # Mount inverted (180 deg around X) directly to the underside of X-bridge L-plate!
    arm_mounted = arm_deployed.moved(Location((ax, ay, az)) * Rotation(180, 0, 0))
    full_asm = Compound(
        label="AI_Workbench_P3C_V4_ExactV88Arm",
        children=list(wb.children) + [arm_mounted],
    )

    out_step = os.path.join(ASM_DIR, "AI_Workbench_P3C_V4_ExactV88Arm.step")
    print(f"3/4 Exporting complete STEP: {out_step} ...")
    export_step(full_asm, out_step)

    print("4/4 Rendering crisp VTK previews...")
    render_assembly_vtk(full_asm, [PREVIEW_DIR, ART_DIR], "v4_v88")
    print(f"ALL DONE in {time.time()-t0:.1f}s!")


if __name__ == "__main__":
    main()
