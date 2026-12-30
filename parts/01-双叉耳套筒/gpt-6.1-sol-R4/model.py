"""Parametric split sleeve with two mounting ears. Dimensions use nominal units."""
from pathlib import Path
import argparse
import re
import cadquery as cq

PARAMETERS = {
    "body_radius": 15.0,
    "body_height": 50.0,
    "bore_radius": 8.3,
    "bore_floor_thickness": 0.0,
    "slot_width": 3.4,
    "slot_root_x": 9.0,
    "slot_floor_thickness": 2.0,
    "fork_width": 16.0,
    "upper_center_x": 22.0,
    "upper_radius": 12.0,
    "upper_hole_radius": 4.8,
    "upper_mouth_round": 0.6,
    "lower_center_x": -32.0,
    "lower_radius": 12.0,
    "lower_width": 24.0,
    "lower_hole_radius": 6.75,
    "lower_edge_radius": 0.8,
    "web_width": 12.0,
    "rib_width": 5.4,
    "rib_foot_x": -27.0,
    "rib_top_x": -14.4,
}


def build(parameters=None):
    p = dict(PARAMETERS)
    if parameters:
        p.update(parameters)
    h, r = p["body_height"], p["body_radius"]
    ru, xu = p["upper_radius"], p["upper_center_x"]
    rl, xl = p["lower_radius"], p["lower_center_x"]
    zu = h - ru
    part = cq.Workplane("XY").circle(r).extrude(h)
    # Two separate plates share one planar D-shaped profile.
    plate_thickness = (p["fork_width"] - p["slot_width"]) / 2
    for y_max in (-p["slot_width"] / 2, p["fork_width"] / 2):
        plate = (cq.Workplane("XZ")
                 .moveTo(0, h).lineTo(xu, h)
                 .threePointArc((xu + ru, zu), (xu, h - 2 * ru))
                 .lineTo(0, h - 2 * ru).close().extrude(plate_thickness)
                 .translate((0, y_max, 0)))
        part = part.union(plate)
    boss = cq.Solid.makeCylinder(rl, p["lower_width"],
                                cq.Vector(xl, -p["lower_width"] / 2, rl),
                                cq.Vector(0, 1, 0))
    boss = cq.Workplane(obj=boss).edges("%Circle").fillet(p["lower_edge_radius"])
    web_length = -xl
    web = (cq.Workplane("XY").box(web_length, p["web_width"], 2 * rl)
           .translate((xl / 2, 0, rl)))
    rib = (cq.Workplane("XZ")
           .moveTo(p["rib_foot_x"], 2 * rl)
           .lineTo(p["rib_top_x"], h)
           .lineTo(p["rib_top_x"], 2 * rl).close()
           .extrude(p["rib_width"]).translate((0, p["rib_width"] / 2, 0)))
    part = part.union(boss).union(web).union(rib)
    for x, z, radius in ((xu, zu, p["upper_hole_radius"]),
                         (xl, rl, p["lower_hole_radius"])):
        drill = cq.Solid.makeCylinder(radius, 2 * p["lower_width"] + 10,
                                     cq.Vector(x, -p["lower_width"] - 5, z),
                                     cq.Vector(0, 1, 0))
        part = part.cut(drill)
    # The bright entrance lip is rounded; the load-bearing bore keeps its smaller diameter.
    mouth_edges = [edge for edge in part.edges("%Circle").vals()
                   if abs(edge.radius() - p["upper_hole_radius"]) < 1e-6]
    if len(mouth_edges) != 4:
        raise RuntimeError("Expected four upper bore entrances")
    part = part.newObject(mouth_edges).fillet(p["upper_mouth_round"])
    # The front groove stops outside the central bore, retaining the observed bridge.
    bore_start = p["bore_floor_thickness"] if p["bore_floor_thickness"] > 0 else -1
    bore = (cq.Workplane("XY").circle(p["bore_radius"])
            .extrude(h + 1 - bore_start).translate((0, 0, bore_start)))
    slit_length = xu + ru + 2 - p["slot_root_x"]
    slit_height = h + 1 - p["slot_floor_thickness"]
    slit = (cq.Workplane("XY").box(slit_length, p["slot_width"], slit_height)
            .translate((p["slot_root_x"] + slit_length / 2, 0,
                        p["slot_floor_thickness"] + slit_height / 2)))
    return part.cut(bore).cut(slit).clean()


def export_model(shape, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    step = folder / "model.step"
    cq.exporters.export(shape, str(step))
    text = step.read_text(encoding="utf-8")
    text = re.sub(r"FILE_NAME\(.*?\);", "FILE_NAME('model.step','',(''),(''),'Open CASCADE','CAD model','');", text, count=1, flags=re.S)
    step.write_text(text, encoding="utf-8")
    cq.exporters.export(shape, str(folder / "model.stl"), tolerance=0.035, angularTolerance=0.08)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    result = build()
    if not result.val().isValid() or len(result.solids().vals()) != 1:
        raise RuntimeError("The feature tree did not produce one valid solid")
    export_model(result, args.output)
    print("Exported one solid; volume = %.6f nominal units^3" % result.val().Volume())
