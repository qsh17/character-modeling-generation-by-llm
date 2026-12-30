"""Parametric upright handle bracket, reconstructed from five photographs.

Dimensions are nominal: overall height is 100 units, with no measured scale.
Run with Python and CadQuery 2.6+ in an empty output directory.
"""
from pathlib import Path
import json
import cadquery as cq

PARAMETERS = {
    "height": 100.0,
    "base_width": 47.0,
    "base_depth": 24.0,
    "base_height": 9.0,
    "web_thickness": 7.0,
    "straight_height": 40.0,
    "handle_rear_depth": 9.0,
    "boss_z": 41.0,
    "boss_radius": 10.2,
    "bore_radius": 3.65,
    "front_boss_depth": 6.0,
    "rear_boss_depth": 1.7,
    "rib_width": 6.4,
    "mount_spacing": 31.0,
    "mount_y": 16.0,
    "mount_radius": 3.0,
    "root_radius": 2.0,
    "boss_root_radius": 1.1,
    "rib_foot_radius": 2.0,
    "slot_corner_radius": 1.4,
}


def xz_plane(y=0.0):
    return cq.Workplane("XZ", origin=(0.0, y, 0.0))


def ring_outline(y, p):
    return (xz_plane(y).moveTo(-36.0, 89.0)
            .threePointArc((0.0, 100.0), (36.0, 89.0))
            .threePointArc((40.0, 80.5), (33.0, 71.0))
            .threePointArc((0.0, 79.0), (-33.0, 71.0))
            .threePointArc((-40.0, 80.5), (-36.0, 89.0)).close())


def opening_outline(y, p):
    return (xz_plane(y).moveTo(-32.5, 84.8)
            .threePointArc((0.0, 95.0), (32.5, 84.8))
            .threePointArc((34.2, 79.6), (29.5, 74.5))
            .threePointArc((0.0, 84.2), (-29.5, 74.5))
            .threePointArc((-34.2, 79.6), (-32.5, 84.8)).close())


def build(parameters=None):
    p = dict(PARAMETERS)
    if parameters:
        p.update(parameters)
    w = p["base_width"] / 2
    t = p["web_thickness"]
    z0 = p["straight_height"]
    plate = (xz_plane(t).moveTo(-w, 0).lineTo(w, 0).lineTo(w, z0)
             .threePointArc((w + 2.5, 57.0), (33.0, 71.0))
             .threePointArc((40.0, 80.5), (36.0, 89.0))
             .threePointArc((0.0, 100.0), (-36.0, 89.0))
             .threePointArc((-40.0, 80.5), (-33.0, 71.0))
             .threePointArc((-w - 2.5, 57.0), (-w, z0)).close().extrude(t))
    ring = ring_outline(t, p).extrude(t + p["handle_rear_depth"])
    base = (cq.Workplane("XY").box(p["base_width"], p["base_depth"],
                                   p["base_height"], centered=(True, False, False)))
    part = plate.union(ring).union(base)
    root_edges = [e for e in part.val().Edges()
                  if abs(e.Center().y - t) < 1e-5
                  and abs(e.Center().z - p["base_height"]) < 1e-5
                  and e.Length() > 0.8 * p["base_width"]]
    if root_edges and p["root_radius"] > 0:
        part = part.newObject(root_edges).fillet(p["root_radius"])
    boss_front = (xz_plane(t + p["front_boss_depth"]).center(0, p["boss_z"])
                  .circle(p["boss_radius"]).extrude(p["front_boss_depth"] + t))
    boss_rear = (xz_plane(0).center(0, p["boss_z"])
                 .circle(p["boss_radius"]).extrude(p["rear_boss_depth"]))
    rib = (xz_plane(t + p["front_boss_depth"])
           .moveTo(-p["rib_width"] / 2, p["base_height"])
           .lineTo(p["rib_width"] / 2, p["base_height"])
           .lineTo(p["rib_width"] / 2, p["boss_z"])
           .lineTo(-p["rib_width"] / 2, p["boss_z"]).close()
           .extrude(p["front_boss_depth"] + 0.1))
    part = part.union(boss_front).union(boss_rear).union(rib)
    root_edges = [e for e in part.val().Edges()
                  if abs(e.Center().y-t) < 1e-5
                  and abs(e.Center().x) < p["boss_radius"] + 0.5
                  and p["base_height"] + 2 < e.Center().z < p["boss_z"] + p["boss_radius"] + 0.5]
    part = part.newObject(root_edges).fillet(p["boss_root_radius"])
    rear_edges = [e for e in part.val().Edges()
                  if e.geomType() == "CIRCLE" and abs(e.Center().y) < 1e-5
                  and abs(e.Center().z-p["boss_z"]) < 0.1]
    part = part.newObject(rear_edges).fillet(p["boss_root_radius"])
    foot_edges = [e for e in part.val().Edges()
                  if abs(e.Center().y-t-p["front_boss_depth"]) < 1e-5
                  and abs(e.Center().z-p["base_height"]) < 1e-5
                  and abs(e.Center().x) < 0.1]
    part = part.newObject(foot_edges).fillet(p["rib_foot_radius"])
    slot_wire = opening_outline(t + p["front_boss_depth"] + 1, p).val()
    slot_wire = slot_wire.fillet2D(p["slot_corner_radius"], slot_wire.Vertices())
    slot = cq.Solid.extrudeLinear(slot_wire, [], (0, -(
        t + p["front_boss_depth"] + p["handle_rear_depth"] + 2), 0))
    bore = (xz_plane(t + p["front_boss_depth"] + 1).center(0, p["boss_z"])
            .circle(p["bore_radius"])
            .extrude(t + p["front_boss_depth"] + p["rear_boss_depth"] + 2))
    mounts = (cq.Workplane("XY", origin=(0, 0, -1))
              .pushPoints([(-p["mount_spacing"] / 2, p["mount_y"]),
                           (p["mount_spacing"] / 2, p["mount_y"])])
              .circle(p["mount_radius"]).extrude(p["base_height"] + 2))
    part = part.cut(slot).cut(bore).cut(mounts).clean()
    solid = part.val()
    if p["height"] != 100:
        solid = solid.scale(p["height"] / 100.0)
    if not solid.isValid() or len(solid.Solids()) != 1:
        raise ValueError("Construction must be one valid solid")
    return solid


def export(output_dir=".", parameters=None):
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    solid = build(parameters)
    cq.exporters.export(solid, str(directory / "model.step"))
    solid.exportStl(str(directory / "model.stl"), tolerance=0.025,
                    angularTolerance=0.08, relative=False)
    return solid


if __name__ == "__main__":
    model = export()
    print(json.dumps({"valid": model.isValid(), "solids": len(model.Solids()),
                      "volume": model.Volume(), "height": model.BoundingBox().zlen}))


