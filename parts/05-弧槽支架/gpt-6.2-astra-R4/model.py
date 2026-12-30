"""Parametric arched-slot bracket. Dimensions use a nominal 50-unit foot width."""
from dataclasses import dataclass, replace
from math import cos, sin, radians, sqrt, hypot
from pathlib import Path
import argparse
import struct
from tempfile import TemporaryDirectory

import cadquery as cq
import numpy as np


@dataclass(frozen=True)
class Dimensions:
    foot_width: float = 50.0
    foot_height: float = 10.2
    toe: float = 18.2
    plate_depth: float = 6.6
    pivot_z: float = 43.05
    arc_radius: float = 50.6
    slot_radial_offset: float = 0.25
    arc_half_angle: float = 37.15
    arch_end_radius: float = 10.3
    slot_end_radius: float = 5.32
    rear_rim_overhang: float = 9.2
    flare_start_z: float = 42.5
    boss_radius: float = 10.85
    shaft_radius: float = 3.6
    boss_front: float = 6.1
    boss_rear: float = 3.2
    stem_width: float = 5.6
    foot_hole_spacing: float = 32.85
    foot_hole_setback: float = 9.5
    foot_hole_radius: float = 3.4
    front_root_radius: float = 3.3
    rear_root_radius: float = 2.8

    @property
    def arch_depth(self):
        return self.plate_depth + self.rear_rim_overhang


def xz(y=0):
    # X runs across the foot, Z is up, and a positive extrusion points forward.
    return cq.Workplane("XZ", origin=(0, y, 0))


def arc_points(d, end_r, path_radius):
    angle = radians(d.arc_half_angle)
    arc_r = path_radius
    s, c = sin(angle), cos(angle)
    cx, cz = arc_r*s, d.pivot_z + arc_r*c
    return ((cx+end_r*s, cz+end_r*c), (cx-end_r*s, cz-end_r*c),
            (cx+end_r*c, cz-end_r*s), (cx, cz))


def curved_capsule(d, radius, y, path_radius):
    # Constant-radius centreline and semicircular end caps, all exactly tangent.
    upper, lower, end, _ = arc_points(d, radius, path_radius)
    return (xz(y).moveTo(*upper)
            .threePointArc((0, d.pivot_z+path_radius+radius), (-upper[0], upper[1]))
            .threePointArc((-end[0], end[1]), (-lower[0], lower[1]))
            .threePointArc((0, d.pivot_z+path_radius-radius), lower)
            .threePointArc(end, upper).close())


def upright(d):
    # Each flare is tangent to the vertical shank and to its round arch end.
    half = d.foot_width/2
    upper, _, _, center = arc_points(d, d.arch_end_radius, d.arc_radius)
    cx, cz = center
    dx, dz = half-cx, d.flare_start_z-cz
    cap = d.arch_end_radius
    flare_r = (dx*dx+dz*dz-cap*cap)/(2*(cap-dx))
    fx, fz = half+flare_r, d.flare_start_z
    tx = fx + (cx-fx)*flare_r/(flare_r+cap)
    tz = fz + (cz-fz)*flare_r/(flare_r+cap)
    vx, vz = (tx-fx)/flare_r-1, (tz-fz)/flare_r
    length = hypot(vx, vz)
    mid = (fx+flare_r*vx/length, fz+flare_r*vz/length)
    rim = (cx+cap, cz)
    profile = (xz(d.plate_depth).moveTo(-half, 0).lineTo(half, 0)
               .lineTo(half, fz).threePointArc(mid, (tx,tz))
               .threePointArc(rim, upper)
               .threePointArc((0, d.pivot_z+d.arc_radius+cap), (-upper[0],upper[1]))
               .threePointArc((-rim[0],rim[1]), (-tx,tz))
               .threePointArc((-mid[0],mid[1]), (-half,fz)).close())
    return profile.extrude(d.plate_depth)


def front_lug(d):
    half = d.stem_width/2
    join_z = d.pivot_z - sqrt(d.boss_radius**2-half**2)
    profile = (xz().moveTo(-half, d.foot_height-1).lineTo(half,d.foot_height-1)
               .lineTo(half,join_z).threePointArc((0,d.pivot_z+d.boss_radius),(-half,join_z))
               .close())
    return profile.extrude(d.boss_front)


def root_rounds(solid, d):
    # Round inside corners of both boss roots and the foot-to-upright junction.
    tol = 1e-5
    rear_edges = []
    for edge in solid.Edges():
        b = edge.BoundingBox()
        at_back = abs(b.ymin-d.plate_depth) < tol and abs(b.ymax-d.plate_depth) < tol
        if at_back and edge.geomType() == "CIRCLE" and abs(edge.radius()-d.boss_radius) < tol:
            rear_edges.append(edge)
    with_rear_round = solid.fillet(d.rear_root_radius, rear_edges).clean()
    front_edges = []
    for edge in with_rear_round.Edges():
        b = edge.BoundingBox()
        at_front = abs(b.ymin) < tol and abs(b.ymax) < tol
        at_floor = abs(b.zmin-d.foot_height) < tol and abs(b.zmax-d.foot_height) < tol
        in_lug = b.xmin > -d.boss_radius-0.01 and b.xmax < d.boss_radius+0.01
        if at_front and (at_floor or in_lug and b.zmax < d.pivot_z+d.boss_radius+0.01):
            front_edges.append(edge)
        elif at_floor and in_lug and b.ymin >= -d.boss_front-tol and b.ymax <= tol:
            front_edges.append(edge)
    return with_rear_round.fillet(d.front_root_radius, front_edges).clean()


def build(d=Dimensions()):
    if (not 0 < d.slot_end_radius < d.arch_end_radius < d.arc_radius
            or abs(d.slot_radial_offset)+d.slot_end_radius >= d.arch_end_radius):
        raise ValueError("The curved slot must fit inside the arch rim.")
    if not 2*d.foot_hole_radius < d.foot_hole_spacing < d.foot_width-2*d.foot_hole_radius:
        raise ValueError("The mounting holes must remain separate and inside the foot.")
    half = d.foot_width/2
    foot = (cq.Workplane("XY").moveTo(-half,-d.toe).lineTo(half,-d.toe)
            .lineTo(half,d.plate_depth).lineTo(-half,d.plate_depth).close()
            .extrude(d.foot_height))
    rim = curved_capsule(d,d.arch_end_radius,d.arch_depth,d.arc_radius).extrude(d.rear_rim_overhang)
    rear_lug = (xz(d.plate_depth+d.boss_rear).center(0,d.pivot_z)
                .circle(d.boss_radius).extrude(d.boss_rear))
    body = upright(d).union(foot).union(rim).union(front_lug(d)).union(rear_lug)
    body = cq.Workplane(obj=root_rounds(body.val(),d))
    slot_path = d.arc_radius + d.slot_radial_offset
    slot = curved_capsule(d,d.slot_end_radius,d.arch_depth+1,slot_path).extrude(d.arch_depth+2)
    axis_hole = (xz(d.plate_depth+d.boss_rear+1).center(0,d.pivot_z).circle(d.shaft_radius)
                 .extrude(d.plate_depth+d.boss_rear+d.boss_front+2))
    mounting = (cq.Workplane("XY",origin=(0,0,-1))
                .pushPoints([(x,-d.foot_hole_setback) for x in (-d.foot_hole_spacing/2,d.foot_hole_spacing/2)])
                .circle(d.foot_hole_radius).extrude(d.foot_height+2))
    solids = body.cut(slot).cut(axis_hole).cut(mounting).clean().solids().vals()
    if len(solids) != 1:
        raise ValueError("Expected one connected bracket.")
    return solids[0]


def write_solid_mesh(source, destination):
    # A triangulated blend pole can repeat a vertex after float32 conversion.
    # Keep every positive-area STL record exactly as supplied by the tessellator.
    dtype = np.dtype([("normal", "<f4", (3,)), ("vertices", "<f4", (3, 3)), ("attribute", "<u2")])
    data = source.read_bytes()
    count, = struct.unpack_from("<I", data, 80)
    if len(data) != 84 + count*dtype.itemsize:
        raise ValueError("Unexpected binary STL record length.")
    triangles = np.frombuffer(data, dtype=dtype, offset=84)
    vertices = triangles["vertices"].astype(np.float64)
    if not np.isfinite(vertices).all():
        raise ValueError("The triangulation contains a non-finite vertex.")
    twice_area = np.cross(vertices[:, 1]-vertices[:, 0], vertices[:, 2]-vertices[:, 0])
    usable = triangles[np.any(twice_area != 0.0, axis=1)]
    with destination.open("wb") as out:
        out.write(b"Arched bracket".ljust(80, b"\0"))
        out.write(struct.pack("<I", len(usable)))
        usable.tofile(out)


def export(d, folder):
    folder.mkdir(parents=True, exist_ok=True)
    part = build(d)
    if not part.isValid() or part.Volume() <= 0:
        raise ValueError("The resulting solid failed its geometry check.")
    with TemporaryDirectory(prefix="mesh-", dir=folder) as staging:
        stage = Path(staging)
        cq.exporters.export(part, str(stage/"model.step"))
        part.exportStl(str(stage/"triangles.stl"), tolerance=0.025, angularTolerance=0.065)
        write_solid_mesh(stage/"triangles.stl", stage/"model.stl")
        (stage/"model.step").replace(folder/"model.step")
        (stage/"model.stl").replace(folder/"model.stl")
    return part


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--hole-spacing", type=float, default=Dimensions.foot_hole_spacing)
    args = parser.parse_args()
    export(replace(Dimensions(),foot_hole_spacing=args.hole_spacing),args.output)
