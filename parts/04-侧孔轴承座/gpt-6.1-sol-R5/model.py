"""Parametric photo reconstruction. Units use an assumed nominal body width of 80.

Requires cadquery and trimesh. Run anywhere; exports are placed beside this program.
Optional edits: python model.py --set body_height=29 --out output_directory
"""
from pathlib import Path
import argparse
import json
import math
import cadquery as cq
import trimesh

PARAMETERS = {
    "body_width": 80.0,
    "tail_length": 68.9361,
    "tail_width": 67.78533,
    "body_height": 30.42263,
    "bore_radius": 17.91686,
    "collar_radius": 23.27037,
    "groove_radius": 28.69488,
    "groove_depth": 2.57263,
    "collar_rise": 2.72003,
    "barrel_radius": 20.60091,
    "barrel_axis_z": 15.48033,
    "barrel_length": 27.0577,
    "cross_bore_radius": 13.55562,
    "boss_x": 25.44415,
    "boss_y": -56.78667,
    "boss_radius": 7.79978,
    "boss_height": 6.16611,
    "socket_radius": 4.45,
    "socket_depth": 3.1,
    "nipple_y": -14.77098,
    "nipple_z": 15.31738,
    "nipple_hex_radius": 3.7,
    "nipple_length": 9.66532,
    "barrel_extension": 2.51928,
    "barrel_end_round": 5.0,
    "cross_bore_depth": 31.6,
    "socket_inner_radius": 4.1,
    "socket_bevel": 0.35,
    "bottom_bore_radius": 17.19946
}


def cylinder(radius, length, base, direction):
    return cq.Solid.makeCylinder(radius, length, cq.Vector(*base), cq.Vector(*direction))


def build(p):
    r = p["body_width"] / 2
    t = p["tail_length"]
    tw = p["tail_width"] / 2
    h = p["body_height"]
    # A semicircular nose, tangent side walls, and a flat rear mating face.
    body = (cq.Workplane("XY").moveTo(-tw, -t).lineTo(tw, -t)
            .lineTo(r, 0).threePointArc((0, r), (-r, 0)).close().extrude(h).val())
    # The round transverse housing is part of the same connected material.
    rear_y = -t-p["barrel_extension"]
    front_y = -t+p["barrel_length"]
    body = body.fuse(cylinder(p["barrel_radius"], p["barrel_length"]+p["barrel_extension"],
                             (0, rear_y, p["barrel_axis_z"]), (0, 1, 0)))
    # A rounded leading cap reproduces the curved footprint in the overhead photo.
    cap_scale = cq.Matrix([[1,0,0,0],[0,p["barrel_end_round"]/p["barrel_radius"],0,0],
                           [0,0,1,0],[0,0,0,1]])
    rounded_end = (cq.Workplane("XY").sphere(p["barrel_radius"]).val()
                   .transformGeometry(cap_scale).translate((0,front_y,p["barrel_axis_z"])))
    body = body.fuse(rounded_end)
    # The photo-visible rear socket is blind; its hidden depth remains editable.
    body = body.cut(cylinder(p["cross_bore_radius"], p["cross_bore_depth"]+0.1,
                            (0, rear_y-0.1, p["barrel_axis_z"]), (0, 1, 0)))
    floor = h - p["groove_depth"]
    groove = cylinder(p["groove_radius"], p["groove_depth"] + 3,
                      (0, 0, floor), (0, 0, 1)).cut(
        cylinder(p["collar_radius"], p["groove_depth"] + 3,
                 (0, 0, floor), (0, 0, 1)))
    body = body.cut(groove)
    if p["collar_rise"] > 0:
        body = body.fuse(cylinder(p["collar_radius"], p["collar_rise"],
                                 (0, 0, h), (0, 0, 1)))
    # A small inferred bore taper fits the exposed lower aperture in several views.
    bore_height = h+p["collar_rise"]
    bore = cq.Solid.makeCone(p["bottom_bore_radius"],p["bore_radius"],bore_height,
                              cq.Vector(0,0,0),cq.Vector(0,0,1))
    bore = bore.fuse(cylinder(p["bottom_bore_radius"],10,(0,0,-10),(0,0,1)),
                     cylinder(p["bore_radius"],2,(0,0,bore_height),(0,0,1)))
    body = body.cut(bore)
    # Repeated integral circular heads with blind hexagonal sockets.
    for x in (-p["boss_x"], p["boss_x"]):
        head = cq.Workplane("XY").workplane(offset=h).center(x, p["boss_y"]).circle(
            p["boss_radius"]).extrude(p["boss_height"])
        head = head.edges(">Z").chamfer(0.45)
        depth = p["socket_depth"]
        points = [(x + p["socket_inner_radius"] * math.cos(i*math.pi/3),
                   p["boss_y"] + p["socket_inner_radius"] * math.sin(i*math.pi/3)) for i in range(6)]
        socket = (cq.Workplane("XY").workplane(offset=h+p["boss_height"]-depth)
                  .polyline(points).close().extrude(depth+1).val())
        mouth = [(x + p["socket_radius"] * math.cos(i*math.pi/3),
                  p["boss_y"] + p["socket_radius"] * math.sin(i*math.pi/3)) for i in range(6)]
        bevel = (cq.Workplane("XY").workplane(offset=h+p["boss_height"]-p["socket_bevel"])
                 .polyline(points).close().workplane(offset=p["socket_bevel"]+0.002)
                 .polyline(mouth).close().loft(combine=True).val())
        body = body.fuse(head.val().cut(socket.fuse(bevel)))
    # Small radial service fitting: hexagonal root, neck, and rounded end.
    ny, nz, nr = p["nipple_y"], p["nipple_z"], p["nipple_hex_radius"]
    side_x = r + (tw-r)*max(0.0, -ny/t)
    root = (cq.Workplane("YZ", origin=(side_x-0.5, ny, nz))
            .polygon(6, nr*2).extrude(3.0).val())
    length = p["nipple_length"]
    stem = cylinder(2.5, length-3.0, (side_x+2.5, ny, nz), (1, 0, 0))
    cap = (cq.Workplane("YZ", origin=(side_x+length-2.5, ny, nz))
           .circle(2.9).extrude(2.5).edges(">X").fillet(0.9).val())
    body = body.fuse(root, stem, cap)
    body = body.cut(cylinder(0.65, 0.6, (side_x+length+0.05, ny, nz), (-1, 0, 0)))
    return body.clean()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    p = PARAMETERS.copy()
    for edit in args.set:
        name, value = edit.split("=", 1)
        if name not in p:
            raise ValueError("Unknown parameter: " + name)
        p[name] = float(value)
    shape = build(p)
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise RuntimeError("Construction must be one valid connected solid")
    args.out.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(shape, str(args.out / "model.step"))
    cq.exporters.export(shape, str(args.out / "model.stl"), tolerance=0.06, angularTolerance=0.08)
    # Remove null-area facets at curved-surface parameterization poles.
    mesh = trimesh.load(args.out / "model.stl", force="mesh")
    mesh.update_faces(mesh.nondegenerate_faces(height=1e-9))
    mesh.remove_unreferenced_vertices()
    if not mesh.is_watertight or not mesh.is_winding_consistent or not mesh.is_volume:
        raise RuntimeError("Exported mesh must be closed and consistently oriented")
    mesh.export(args.out / "model.stl")
    print(json.dumps({"solid_count": len(shape.Solids()), "volume": shape.Volume(),
                      "bounds": [shape.BoundingBox().xlen, shape.BoundingBox().ylen,
                                 shape.BoundingBox().zlen]}, indent=2))


if __name__ == "__main__":
    main()
