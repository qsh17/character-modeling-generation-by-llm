"""Parametric eye housing. Dimensions are nominal; the round end spans 100 units.

The deck is at Z=0. The vertical eye is at the origin, the socket end is
toward negative Y and the small side fitting is on positive X.
Run this file with CadQuery 2.x to rebuild both adjacent exchange files.
"""
from dataclasses import dataclass, replace
from math import atan2, acos, cos, sin, pi
from pathlib import Path
import argparse

import cadquery as cq

V = cq.Vector


@dataclass(frozen=True)
class Dimensions:
    head_radius: float = 50.0
    rear_distance: float = 86.38
    rear_half_width: float = 42.53
    rear_slope: float = 0.0859
    deck_thickness: float = 37.82
    groove_radius: float = 36.02
    groove_depth: float = 3.50
    collar_radius: float = 29.40
    collar_rise: float = 3.32
    lower_collar_drop: float = 4.30
    bore_radius: float = 22.45
    socket_x: float = 32.05
    socket_y: float = -71.36
    socket_radius: float = 10.20
    socket_rise: float = 8.57
    socket_rim_round: float = 1.15
    hex_radius: float = 5.89
    hex_angle: float = 0.65
    hex_corner_round: float = 0.65
    hex_depth: float = 5.00
    barrel_radius: float = 25.39
    barrel_axis_z: float = -18.70
    barrel_overhang: float = 3.26
    barrel_inner_end: float = -52.60
    barrel_bore: float = 16.2
    barrel_depth: float = 35.0
    fitting_y: float = -17.81
    fitting_z: float = -18.87
    fitting_length: float = 12.46
    fitting_hex_radius: float = 5.49
    fitting_neck_radius: float = 3.50
    fitting_bulb_radius: float = 3.89
    fitting_end_radius: float = 2.86
    fitting_bulb_station: float = 0.766


def side_normal(d):
    a = atan2(-d.rear_distance, d.rear_half_width)
    b = acos(d.head_radius / (d.rear_half_width**2 + d.rear_distance**2)**0.5)
    return (cos(a + b), sin(a + b))


def housing_blank(d):
    nx, ny = side_normal(d)
    tx, ty = d.head_radius * nx, d.head_radius * ny
    # Two oblique rear faces terminate in the material of the barrel.
    land = 0.48*d.barrel_radius
    inner_tail = -d.rear_distance-(d.rear_half_width-land)*d.rear_slope
    deck = (cq.Workplane("XY", origin=(0, 0, -d.deck_thickness))
            .moveTo(-d.rear_half_width, -d.rear_distance)
            .lineTo(-land, inner_tail).lineTo(land, inner_tail)
            .lineTo(d.rear_half_width, -d.rear_distance)
            .lineTo(tx, ty)
            .threePointArc((0, d.head_radius), (-tx, ty))
            .close().extrude(d.deck_thickness).val())
    return deck


def vertical_cylinder(radius, low, high, x=0, y=0):
    return cq.Solid.makeCylinder(radius, high-low, V(x, y, low), V(0, 0, 1))


def axial_profile(stations):
    """Revolve a list of (radius, height) stations about the local Z axis."""
    return (cq.Workplane("XZ").polyline([(0, stations[0][1]), *stations,
                                         (0, stations[-1][1])])
            .close().revolve(360, (0, 0), (0, 1)).val())


def add_eye(part, d):
    pocket = vertical_cylinder(d.groove_radius, -d.groove_depth, 1)
    # The exit arc locates the underside of the sleeve; its outer diameter
    # is assumed to continue the visible top collar.
    underside = -d.deck_thickness-d.lower_collar_drop
    lip = axial_profile([(d.collar_radius-0.25, underside),
                         (d.collar_radius, underside+0.25),
                         (d.collar_radius, d.collar_rise-0.25),
                         (d.collar_radius-0.25, d.collar_rise)])
    bore = vertical_cylinder(d.bore_radius, underside-1, d.collar_rise+1)
    return part.cut(pocket).fuse(lip).cut(bore)


def add_barrel(part, d):
    start = -d.rear_distance - d.barrel_overhang
    base = V(0, start, d.barrel_axis_z)
    axis = V(0, 1, 0)
    barrel = cq.Solid.makeCylinder(d.barrel_radius, d.barrel_inner_end-start, base, axis)
    hole = cq.Solid.makeCylinder(d.barrel_bore, d.barrel_depth+0.4,
                                 base-axis.multiply(0.4), axis)
    lead_in = cq.Solid.makeCone(d.barrel_bore+0.65, d.barrel_bore, 0.65, base, axis)
    return part.fuse(barrel).cut(hole.fuse(lead_in))


def hex_points(radius, angle=0.0):
    return [(radius*cos(k*pi/3+angle), radius*sin(k*pi/3+angle)) for k in range(6)]


def socket_head(d, x):
    head = (cq.Workplane("XY", origin=(0, 0, -0.3)).circle(d.socket_radius)
            .extrude(d.socket_rise+0.3).edges(">Z").fillet(d.socket_rim_round).val())
    recess = (cq.Workplane("XY", origin=(0, 0, d.socket_rise-d.hex_depth))
              .polyline(hex_points(d.hex_radius, d.hex_angle*pi/180)).close()
              .extrude(d.hex_depth+1).edges("|Z").fillet(d.hex_corner_round).val())
    return head.cut(recess).translate((x, d.socket_y, 0))


def add_fitting(part, d):
    nx, ny = side_normal(d)
    axis = V(nx, ny, 0)
    x = (d.head_radius - ny*d.fitting_y) / nx
    origin = V(x, d.fitting_y, d.fitting_z)
    tangent = V(-ny, nx, 0)
    base_plane = cq.Plane(origin=origin-axis.multiply(0.5), xDir=tangent, normal=axis)
    length = d.fitting_length
    base = (cq.Workplane(base_plane).polyline(hex_points(d.fitting_hex_radius))
            .close().extrude(0.5+0.25*length).val())

    # Local profile coordinates are radius and axial distance. Horizontal
    # derivatives of the radial profile vanish at its neck and widest station.
    section = cq.Plane(origin=origin, xDir=tangent, normal=V(0, 0, -1))
    root_r = 0.88*d.fitting_hex_radius
    neck_r, bulb_r, end_r = d.fitting_neck_radius, d.fitting_bulb_radius, d.fitting_end_radius
    start, neck, bulb = 0.20*length, 0.53*length, d.fitting_bulb_station*length
    line = cq.Workplane(section).moveTo(0, start).lineTo(root_r, start)
    for z0, z1, r0, r1 in [(start, neck, root_r, neck_r), (neck, bulb, neck_r, bulb_r)]:
        dz = (z1-z0)/3
        line = line.bezier([(r0, z0+dz), (r1, z1-dz), (r1, z1)], includeCurrent=True)
    dz = (length-bulb)/3
    line = line.bezier([(bulb_r, bulb+dz), (bulb_r+(end_r-bulb_r)/3, length-dz),
                        (end_r, length)], includeCurrent=True)
    nose = line.lineTo(0, length).close().revolve(360, (0, 0), (0, 1)).val()
    return part.fuse(base.fuse(nose))


def build(d=Dimensions()):
    part = add_eye(housing_blank(d), d)
    part = add_barrel(part, d)
    for x in (-d.socket_x, d.socket_x):
        part = part.fuse(socket_head(d, x))
    result = add_fitting(part, d).clean()
    solids = result.Solids()
    if len(solids) != 1 or not solids[0].isValid():
        raise ValueError("The feature dimensions must produce one valid solid.")
    return solids[0]


def export(folder, d):
    part = build(d)
    cq.exporters.export(part, str(folder/"model.step"))
    part.exportStl(str(folder/"model.stl"), tolerance=0.018, angularTolerance=0.058)
    return part


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bore-radius", type=float, default=Dimensions.bore_radius,
                        help="Nominal radius of the vertical through bore")
    args = parser.parse_args()
    export(Path(__file__).resolve().parent, replace(Dimensions(), bore_radius=args.bore_radius))

