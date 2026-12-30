"""Parametric fork-and-eye bracket reconstructed from five photographs.

Dimensions use a nominal 40-unit body diameter, not a measured physical scale.
Axes: X = transverse pin axes; +Y = low single eye; +Z = body axis.
Install cadquery, then run: python model.py
An example edit is: python model.py --set height=63 --out edited
"""
from pathlib import Path
import argparse
import json
import cadquery as cq

PARAMETERS = {
    "body_diameter": 40.0,
    "height": 65.35,
    "bore_diameter": 22.0,
    "bore_floor": 3.0,
    "fork_offset": 31.15,
    "fork_radius": 16.4,
    "fork_hole": 14.8,
    "fork_thickness": 8.1,
    "slot_width": 5.0,
    "slot_root": 12.0,
    "eye_offset": 45.2,
    "eye_radius": 16.55,
    "eye_hole": 18.8,
    "eye_width": 32.9,
    "neck_width": 15.0,
    "neck_height": 32.85,
    "rib_width": 7.6,
    "rib_end": 35.8,
    "edge_round": 1.1,
}


def x_cylinder(radius, x0, length, y, z):
    return cq.Workplane("YZ", origin=(x0, y, z)).circle(radius).extrude(length)


def block(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1-x0, y1-y0, z1-z0).translate(
        ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2))


def build(p):
    radius, height = p["body_diameter"]/2, p["height"]
    if not (0 < p["bore_diameter"] < p["body_diameter"] and
            0 <= p["bore_floor"] < height and
            p["slot_root"] > p["bore_diameter"]/2):
        raise ValueError("The bore, floor and slot must leave a continuous wall.")
    body = cq.Workplane("XY").circle(radius).extrude(height)
    fr, fy = p["fork_radius"], -p["fork_offset"]
    fz = height-fr
    half_gap = p["slot_width"]/2
    for x0 in (-half_gap-p["fork_thickness"], half_gap):
        x1 = x0+p["fork_thickness"]
        ear = x_cylinder(fr, x0, x1-x0, fy, fz).union(
            block(x0, x1, fy, 0, height-2*fr, height))
        body = body.union(ear)
    er, ey, ew = p["eye_radius"], p["eye_offset"], p["eye_width"]
    eye = x_cylinder(er, -ew/2, ew, ey, er)
    if p["edge_round"]:
        eye = eye.edges("%CIRCLE").fillet(p["edge_round"])
    body = body.union(eye).union(block(-p["neck_width"]/2, p["neck_width"]/2,
                                      0, ey, 0, p["neck_height"]))
    rib = (cq.Workplane("YZ", origin=(-p["rib_width"]/2, 0, 0))
           .polyline([(0, p["neck_height"]), (0, height), (radius, height),
                      (p["rib_end"], p["neck_height"])]).close().extrude(p["rib_width"]))
    body = body.union(rib)
    body = body.cut(cq.Workplane("XY", origin=(0, 0, p["bore_floor"]))
                    .circle(p["bore_diameter"]/2).extrude(height+1))
    body = body.cut(block(-half_gap, half_gap, fy-fr-2,
                           -p["slot_root"], -1, height+1))
    span = max(ew, 2*p["fork_thickness"]+p["slot_width"])+4
    body = body.cut(x_cylinder(p["fork_hole"]/2, -span/2, span, fy, fz))
    body = body.cut(x_cylinder(p["eye_hole"]/2, -span/2, span, ey, er))
    return body.clean()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    params = dict(PARAMETERS)
    for item in args.set:
        name, value = item.split("=", 1)
        if name not in params:
            parser.error("Unknown parameter: "+name)
        params[name] = float(value)
    result = build(params)
    shape = result.val()
    if not shape.isValid() or len(shape.Solids()) != 1:
        raise RuntimeError("Construction must form one valid connected solid.")
    args.out.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(result, str(args.out/"model.step"))
    cq.exporters.export(result, str(args.out/"model.stl"), tolerance=0.055,
                        angularTolerance=0.07)
    bb = shape.BoundingBox()
    print(json.dumps({"valid": shape.isValid(), "solids": len(shape.Solids()),
                      "volume": shape.Volume(), "bounds": [bb.xlen,bb.ylen,bb.zlen],
                      "parameters": params}, indent=2))


if __name__ == "__main__":
    main()
