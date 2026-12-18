"""
CODESK V5 Builder — Generates BOTH Working Pose and Power-Off Safe Parked Pose!
Exports:
  - CODESK_V5_Full_Assembly.step (working pose with external Z/Y rails + passive parking cradle)
  - CODESK_V5_Parked_Assembly.step (arm folded horizontally & seated inside passive cradle!)
  - High-res VTK verification views for BOTH poses + close-up of external Z/Y rails & cradle!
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

sys.path.insert(0, r"C:\Users\nextb\.gemini\antigravity\scratch\qdd-arm-cad")
import build_arm_cad as arm_v88

from build_workbench_v5 import (
    build_workbench_v5,
    write_bom_v5,
    CAD_DIR,
    REPO_DIR,
    MEDIA_DIR,
    ART_DIR,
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


def render_views_vtk(compound: Compound, views: dict, out_dirs: list):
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
    renderer = vtk.vtkRenderer()
    renderer.SetBackground(0.96, 0.97, 0.98)

    for pos, intensity in [((3000, -3000, 3800), 0.90), ((-2800, 2400, 2800), 0.48)]:
        light = vtk.vtkLight()
        light.SetPosition(*pos)
        light.SetFocalPoint(0, 650, 1100)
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

    for fname, (pos, focal, up) in views.items():
        cam = renderer.GetActiveCamera()
        cam.SetPosition(*pos)
        cam.SetFocalPoint(*focal)
        cam.SetViewUp(*up)
        cam.SetViewAngle(34)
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
    print("1/4 Building V8.8 QDD Arm parts ...")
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

    # --- 1) WORKING POSE ---
    print("2/4 Building CODESK V5 (Working Pose) ...")
    arm_work_items = arm_v88.build_v87_assembly(motors, arm_parts, 180, 45, -35, 0, -10, 0)
    arm_work = colorize_v88_arm(arm_work_items, "QDD_Arm_V88_Working")
    wb_work, mount_work = build_workbench_v5(mode="working")
    asm_work = Compound(
        label="CODESK_V5_Working",
        children=[wb_work, arm_work.moved(Location(mount_work) * Rotation(180, 0, 0))],
    )

    step_work = os.path.join(CAD_DIR, "CODESK_V5_Full_Assembly.step")
    export_step(asm_work, step_work)
    write_bom_v5(os.path.join(REPO_DIR, "BOM.md"))
    print(f"  Exported {step_work} ({os.path.getsize(step_work)/1e6:.2f} MB)")

    render_views_vtk(
        asm_work,
        {
            "codesk_v5_working_iso.png":  ((3400, -2600, 2350), (0, 680, 1050), (0, 0, 1)),
            "codesk_v5_working_front.png": ((0, -4200, 1100),   (0, 680, 1050), (0, 0, 1)),
        },
        [MEDIA_DIR, ART_DIR],
    )

    # --- 2) PARKED & POWER-OFF SAFE POSE ---
    print("3/4 Building CODESK V5 (Power-Off Safe Parked Pose) ...")
    # J1=0 (aligned +X along cradle!), J2=90 (upper arm horizontal +X!), J3=0 (forearm straight +X into wrist saddle!)
    arm_park_items = arm_v88.build_v87_assembly(motors, arm_parts, 180, 0, 0, 0, 0, 0)
    arm_park = colorize_v88_arm(arm_park_items, "QDD_Arm_V88_SafeParked")
    wb_park, mount_park = build_workbench_v5(mode="parked")
    asm_park = Compound(
        label="CODESK_V5_PowerOff_SafeParked",
        children=[wb_park, arm_park.moved(Location(mount_park) * Rotation(180, 0, 0))],
    )

    step_park = os.path.join(CAD_DIR, "CODESK_V5_Parked_Assembly.step")
    export_step(asm_park, step_park)
    print(f"  Exported {step_park} ({os.path.getsize(step_park)/1e6:.2f} MB)")

    render_views_vtk(
        asm_park,
        {
            "codesk_v5_parked_iso.png":    ((3400, -2600, 2350), (0, 680, 1050), (0, 0, 1)),
            "codesk_v5_parked_closeup.png": ((1050, -550, 1760), (220, 820, 1560), (0, 0, 1)),
        },
        [MEDIA_DIR, ART_DIR],
    )
    print(f"4/4 Done in {time.time() - t0:.1f}s!")


if __name__ == "__main__":
    main()
