"""Parametric fork, sleeve and transverse-eye bracket. Dimensions use a nominal scale."""
from argparse import ArgumentParser
from dataclasses import dataclass, replace
from pathlib import Path

import cadquery as cq


@dataclass(frozen=True)
class Dimensions:
    body_diameter: float = 40.0
    body_height: float = 64.0
    vertical_bore: float = 21.70
    fork_axis_reach: float = 29.82
    fork_radius: float = 16.10
    fork_bore: float = 14.35
    fork_span: float = 20.75
    fork_gap: float = 5.00
    slot_end_reach: float = 12.0
    barrel_axis_reach: float = 45.50
    barrel_radius: float = 16.0
    barrel_bore: float = 18.0
    barrel_span: float = 31.50
    link_width: float = 15.90
    rib_width: float = 7.60
    rib_crest_reach: float = 19.8
    rib_toe_reach: float = 36.00


def transverse_cylinder(x, z, radius, width):
    axis_start = cq.Vector(x, -width / 2, z)
    return cq.Solid.makeCylinder(radius, width, axis_start, cq.Vector(0, 1, 0))


def prism_xz(vertices, width):
    return cq.Workplane("XZ").polyline(vertices).close().extrude(width / 2, both=True).val()


def build(d=Dimensions()):
    if not (0 < d.fork_gap < d.fork_span < d.body_diameter):
        raise ValueError("Fork widths must increase from the slot to the sleeve.")
    if not (d.vertical_bore / 2 < d.slot_end_reach < d.body_diameter / 2):
        raise ValueError("The slot must leave a wall around the vertical bore.")
    if not (0 < d.fork_bore < 2 * d.fork_radius and 0 < d.barrel_bore < 2 * d.barrel_radius):
        raise ValueError("Each transverse bore must fit inside its eye.")
    if not (0 < d.rib_width < d.link_width < d.barrel_span):
        raise ValueError("Widths must increase from the rib to the transverse barrel.")

    height = d.body_height
    fork_x = -d.fork_axis_reach
    fork_z = height - d.fork_radius
    fork_bottom = fork_z - d.fork_radius
    barrel_x = d.barrel_axis_reach
    barrel_z = d.barrel_radius
    link_top = 2 * d.barrel_radius

    sleeve = cq.Solid.makeCylinder(d.body_diameter / 2, height)
    fork_blank = (cq.Workplane("XZ")
                  .moveTo(0, fork_bottom).lineTo(fork_x, fork_bottom)
                  .threePointArc((fork_x - d.fork_radius, fork_z), (fork_x, height))
                  .lineTo(0, height).close().extrude(d.fork_span / 2, both=True).val())
    link = prism_xz([(0, 0), (barrel_x, 0), (barrel_x, link_top), (0, link_top)], d.link_width)
    barrel = transverse_cylinder(barrel_x, barrel_z, d.barrel_radius, d.barrel_span)
    rib = prism_xz([(0, link_top), (d.rib_toe_reach, link_top),
                    (d.rib_crest_reach, height), (0, height)], d.rib_width)
    body = sleeve.fuse(fork_blank, link, barrel, rib).clean()

    slot_start = fork_x - d.fork_radius - 1
    slot_length = -d.slot_end_reach - slot_start
    slot = cq.Solid.makeBox(slot_length, d.fork_gap, height + 2,
                            cq.Vector(slot_start, -d.fork_gap / 2, -1))
    bore = cq.Solid.makeCylinder(d.vertical_bore / 2, height + 2, cq.Vector(0, 0, -1))
    ear_holes = transverse_cylinder(fork_x, fork_z, d.fork_bore / 2, d.fork_span + 2)
    barrel_hole = transverse_cylinder(barrel_x, barrel_z, d.barrel_bore / 2, d.barrel_span + 2)
    return body.cut(slot, bore, ear_holes, barrel_hole).clean().Solids()[0]


def export(d, folder):
    folder.mkdir(parents=True, exist_ok=True)
    solid = build(d)
    if not solid.isValid():
        raise ValueError("The bracket failed solid validation.")
    cq.exporters.export(solid, str(folder / "model.step"))
    cq.exporters.export(solid, str(folder / "model.stl"), tolerance=0.018, angularTolerance=0.035)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--fork-gap", type=float, default=Dimensions.fork_gap)
    parser.add_argument("--barrel-bore", type=float, default=Dimensions.barrel_bore)
    args = parser.parse_args()
    export(replace(Dimensions(), fork_gap=args.fork_gap, barrel_bore=args.barrel_bore), args.output)

