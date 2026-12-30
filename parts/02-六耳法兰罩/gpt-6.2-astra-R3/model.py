"""Parametric six-hole flanged housing. The flange diameter is the nominal scale."""

from dataclasses import dataclass
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path

import cadquery as cq
from OCP.BRepAdaptor import BRepAdaptor_Surface


@dataclass(frozen=True)
class Dimensions:
    flange_diameter: float = 100.0
    flange_thickness: float = 4.4
    barrel_radius: float = 38.45
    barrel_tangent_height: float = 15.0
    shoulder_station: float = 0.525
    station_inset: float = 0.190
    station_slope: float = -0.230
    upper_slope: float = -0.680
    shoulder_radius: float = 27.9
    shoulder_height: float = 55.0
    neck_radius: float = 20.15
    bore_radius: float = 14.75
    overall_height: float = 66.75
    pitch_radius: float = 43.3
    pad_radius: float = 8.48
    pad_outer_extension: float = 0.28
    pad_corner_radius: float = 3.55
    pad_height_from_base: float = 15.5
    hole_radius: float = 3.0
    relief_radius: float = 8.55
    relief_blend: float = 3.0
    radial_wall: float = 4.9
    roof_thickness: float = 3.1
    holes: int = 6


def shoulder_curves(d):
    """Two cubic meridian spans, sharing a point and a tangent."""
    height = d.shoulder_height - d.barrel_tangent_height
    inset = d.barrel_radius - d.shoulder_radius
    station_z = d.barrel_tangent_height + height * d.shoulder_station
    station_r = d.barrel_radius - inset * d.station_inset
    stations = (
        (d.barrel_radius, d.barrel_tangent_height, 0.0),
        (station_r, station_z, d.station_slope),
        (d.shoulder_radius, d.shoulder_height, d.upper_slope),
    )
    curves = []
    for (r0, z0, slope0), (r1, z1, slope1) in zip(stations, stations[1:]):
        step = (z1 - z0) / 3
        curves.append(((r0, z0), (r0 + slope0 * step, z0 + step),
                       (r1 - slope1 * step, z1 - step), (r1, z1)))
    return curves


def turned_housing(d):
    inner_barrel = d.barrel_radius - d.radial_wall
    curves = shoulder_curves(d)
    section = (
        cq.Workplane('XZ')
        .moveTo(inner_barrel, 0.0)
        .lineTo(d.flange_diameter / 2.0, 0.0)
        .lineTo(d.flange_diameter / 2.0, d.flange_thickness)
        .lineTo(d.barrel_radius, d.flange_thickness)
        .lineTo(d.barrel_radius, d.barrel_tangent_height)
    )
    for span in curves:
        section = section.bezier(list(span[1:]), includeCurrent=True)
    section = (
        section.lineTo(d.neck_radius, d.shoulder_height)
        .lineTo(d.neck_radius, d.overall_height)
        .lineTo(d.bore_radius, d.overall_height)
        .lineTo(d.bore_radius, d.shoulder_height - d.roof_thickness)
        .lineTo(d.shoulder_radius - d.radial_wall, d.shoulder_height - d.roof_thickness)
    )
    for span in reversed(curves):
        points = [(r - d.radial_wall, z - d.roof_thickness) for r, z in reversed(span[:-1])]
        section = section.bezier(points, includeCurrent=True)
    return section.close().revolve(360, (0, 0), (0, 1)).val()


def cylinder(radius, low, high, x=0.0, y=0.0):
    return cq.Solid.makeCylinder(radius, high - low, cq.Vector(x, y, low))


def pad_wire(d, limit, height):
    """Planar footprint from the flange arc, the pad arc and their tangent corner arcs."""
    blend, radius, pitch = d.pad_corner_radius, d.pad_radius, d.pitch_radius
    inner_limit, inner_pad = limit - blend, radius - blend
    x = (inner_limit ** 2 - inner_pad ** 2 + pitch ** 2) / (2 * pitch)
    y = sqrt(inner_limit ** 2 - x ** 2)
    ux, uy = x / inner_limit, y / inner_limit
    vx, vy = (x - pitch) / inner_pad, y / inner_pad
    norm = hypot(ux + vx, uy + vy)
    cap = (x + blend * ux, y + blend * uy)
    side = (x + blend * vx, y + blend * vy)
    mid = (x + blend * (ux + vx) / norm, y + blend * (uy + vy) / norm)
    return (
        cq.Workplane('XY').workplane(offset=height).moveTo(cap[0], -cap[1])
        .threePointArc((limit, 0), cap)
        .threePointArc(mid, side)
        .threePointArc((pitch - radius, 0), (side[0], -side[1]))
        .threePointArc((mid[0], -mid[1]), (cap[0], -cap[1]))
        .close().val()
    )


def pad_blank(d):
    rim = d.flange_diameter / 2
    foot = pad_wire(d, rim, d.flange_thickness)
    crown = pad_wire(d, rim + d.pad_outer_extension, d.pad_height_from_base)
    return cq.Solid.makeLoft([foot, crown], ruled=True)


def rounded_reliefs(shell, cutters, d):
    housing = shell.cut(*cutters).clean().Solids()[0]
    blend_edges = []
    for surface in housing.Faces():
        if surface.geomType() != 'CYLINDER':
            continue
        cylinder_radius = BRepAdaptor_Surface(surface.wrapped).Cylinder().Radius()
        if abs(cylinder_radius - d.relief_radius) > 1e-5:
            continue
        for edge in surface.Edges():
            adjacent = edge.ancestors(housing, 'Face').Faces()
            if any(face.geomType() == 'REVOLUTION' for face in adjacent):
                blend_edges.append(edge)
    return housing.fillet(d.relief_blend, blend_edges) if d.relief_blend > 0 else housing


def build(d=Dimensions()):
    shell = turned_housing(d)
    blank = pad_blank(d)
    pads, clearances, holes = [], [], []
    for index in range(d.holes):
        angle = 2.0 * pi * index / d.holes
        x, y = d.pitch_radius * cos(angle), d.pitch_radius * sin(angle)
        pads.append(blank.rotate((0, 0, 0), (0, 0, 1), 360 * index / d.holes))
        clearances.append(cylinder(d.relief_radius, d.pad_height_from_base, d.overall_height + 1, x, y))
        holes.append(cylinder(d.hole_radius, -1, d.pad_height_from_base + 1, x, y))
    outer = rounded_reliefs(shell, clearances, d)
    solid = outer.fuse(*pads).cut(*holes).clean()
    return solid.Solids()[0] if len(solid.Solids()) == 1 else solid


def export(folder, d=Dimensions()):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    shape = build(d)
    if len(shape.Solids()) != 1 or not shape.isValid():
        raise ValueError('The parameter combination did not form a valid single solid.')
    cq.exporters.export(shape, str(folder / 'model.step'))
    cq.exporters.export(shape, str(folder / 'model.stl'), tolerance=0.025, angularTolerance=0.065)
    return shape


if __name__ == '__main__':
    export(Path(__file__).resolve().parent)

