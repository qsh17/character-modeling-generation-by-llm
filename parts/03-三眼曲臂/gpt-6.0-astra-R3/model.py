"""Parametric three-eye connecting bracket. Dimensions are nominal, not measured mm.

Frame: X joins the small eyes, Z is height, Y is the common bore axis.
Run with Python and CadQuery to write STEP and STL beside this program.
"""
from pathlib import Path
from math import sqrt
import cadquery as cq

PARAMS = {
    "pitch": 100.0,
    "hub_x": 35.0,
    "hub_z": 27.0,
    "hub_radius": 21.0,
    "hub_bore": 14.5,
    "end_radius": 10.5,
    "end_bore": 7.0,
    "hub_depth": 22.0,
    "end_depth": 22.0,
    "web_depth": 12.0,
    "short_offset": 3.0,
    "long_offset": -3.0,
    "hub_outer_round": 1.6,
    "end_outer_round": 1.4,
    "bore_round": 0.8,
    "web_round": 1.35,
    "arch_rise": 5.8,
    "short_upper_control_1": (8.5, 16.8),
    "short_upper_control_2": (14.0, 30.5),
}


def build(overrides=None):
    p = dict(PARAMS)
    p.update(overrides or {})
    s = p["pitch"] / 100.0
    hx, hz = p["hub_x"] * s, p["hub_z"] * s

    def eye(x, z, radius, bore, depth):
        ring = (cq.Workplane("XY").center(x, z)
                .circle(radius*s).circle(bore*s)
                .extrude(depth*s/2, both=True))
        outer = [e for e in ring.val().Edges()
                 if e.geomType() == "CIRCLE" and abs(e.radius()-radius*s) < 1e-6]
        amount = p["hub_outer_round"] if radius == p["hub_radius"] else p["end_outer_round"]
        ring = ring.newObject(outer).fillet(amount*s)
        inner = [e for e in ring.val().Edges()
                 if e.geomType() == "CIRCLE" and abs(e.radius()-bore*s) < 1e-6]
        return ring.newObject(inner).fillet(p["bore_round"]*s)

    def pt(x, z):
        return (x*s, z*s)

    # One exact concave circle is tangent to both end eyes.
    a = p["arch_rise"] + p["end_radius"]
    arch_center_depth = (50.0**2-a*a)/(2*a)
    arch_radius = arch_center_depth+p["arch_rise"]
    tangent_x = p["end_radius"]*50/(arch_radius+p["end_radius"])
    tangent_z = -p["end_radius"]*arch_center_depth/(arch_radius+p["end_radius"])
    def lower(x):
        return -arch_center_depth+sqrt(arch_radius**2-(x-50.0)**2)

    short = (cq.Workplane("XY").moveTo(*pt(0, 0))
             .lineTo(*pt(-7, 7))
             .bezier([pt(*p["short_upper_control_1"]), pt(*p["short_upper_control_2"]), pt(18, 39)], includeCurrent=True)
             .lineTo(hx, hz).lineTo(*pt(42, lower(42)))
             .threePointArc(pt(25, lower(25)), pt(tangent_x, tangent_z))
             .close().extrude(p["web_depth"]*s/2, both=True)
             .translate((0, 0, -p["short_offset"]*s)))
    long = (cq.Workplane("XY").moveTo(hx, hz)
            .lineTo(*pt(52, 39))
            .bezier([pt(65, 23), pt(81, 14), pt(99, 10)], includeCurrent=True)
            .lineTo(*pt(100, 0)).lineTo(*pt(100-tangent_x, tangent_z))
            .threePointArc(pt(68, lower(68)), pt(42, lower(42)))
            .close().extrude(p["web_depth"]*s/2, both=True)
            .translate((0, 0, -p["long_offset"]*s)))
    # Round the observed upper and lower web boundaries; the buried closure
    # segments are consumed by the eye unions and require no edge treatment.
    def round_web(web):
        edges = [e for e in web.val().Edges()
                 if e.geomType() in ("BEZIER", "BSPLINE", "CIRCLE")
                 and e.BoundingBox().zlen < 1e-5]
        return web.newObject(edges).fillet(p["web_round"]*s)
    short = round_web(short)
    long = round_web(long)
    result = short.union(long)
    for x, z, radius, bore, depth in [
        (0, 0, p["end_radius"], p["end_bore"], p["end_depth"]),
        (hx, hz, p["hub_radius"], p["hub_bore"], p["hub_depth"]),
        (p["pitch"], 0, p["end_radius"], p["end_bore"], p["end_depth"]),
    ]:
        result = result.union(eye(x, z, radius, bore, depth))
    # Clear the bores after joining the webs to the rings.
    for x, z, r in [(0, 0, p["end_bore"]), (hx, hz, p["hub_bore"]),
                    (p["pitch"], 0, p["end_bore"])]:
        result = result.cut(cq.Workplane("XY").center(x, z).circle(r*s)
                            .extrude(2*max(p["end_depth"], p["hub_depth"])*s, both=True))
    return result.clean().rotate((0, 0, 0), (1, 0, 0), 90)


def export(folder=None, overrides=None):
    folder = Path(folder or Path(__file__).resolve().parent)
    folder.mkdir(parents=True, exist_ok=True)
    part = build(overrides)
    solid = part.val()
    if not solid.isValid() or len(part.solids().vals()) != 1:
        raise RuntimeError("Expected one valid connected solid")
    cq.exporters.export(part, str(folder / "model.step"))
    cq.exporters.export(part, str(folder / "model.stl"), tolerance=0.04, angularTolerance=0.08)
    box = solid.BoundingBox()
    print({"solid_count": len(part.solids().vals()), "valid": solid.isValid(),
           "bounds": [box.xlen, box.ylen, box.zlen], "volume": solid.Volume()})
    return part


if __name__ == "__main__":
    export()

