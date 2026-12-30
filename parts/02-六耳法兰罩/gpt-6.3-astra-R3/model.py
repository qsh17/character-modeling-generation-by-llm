"""Six-seat flanged housing, built in CadQuery 2.6.

Run with Python in any directory. Exports are written beside this file.
The flange outside diameter is a nominal scale, not a physical measurement.
All other dimensions are in units of 1/100 of that diameter.
Z=0 is the underside. The first bolt is on +X.
"""
from dataclasses import dataclass
from math import atan2, cos, hypot, sin, sqrt
from pathlib import Path

import cadquery as cq


@dataclass(frozen=True)
class Housing:
    diameter: float = 100.0
    flange: float = 4.12
    height: float = 66.11
    neck_radius: float = 19.75
    port_radius: float = 14.49
    shoulder_z: float = 54.17
    shoulder_radius: float = 27.50
    skirt_radius: float = 38.50
    tangent_z: float = 26.95
    tangent_radius: float = 37.38
    bolt_circle: float = 86.16
    bolt_radius: float = 2.95
    seat_radius: float = 8.44
    seat_blend: float = 3.38
    relief_blend: float = 3.38
    seat_z: float = 14.88
    count: int = 6
    # The underside and sidewall are estimates. The lower lip constrains the roof.
    wall: float = 5.45
    roof: float = 3.80


def section(d):
    """Return one closed radial sketch. The shoulder is tangent to the skirt."""
    foot, z0 = d.skirt_radius, d.flange
    r1, z1 = d.tangent_radius, d.tangent_z
    r2, z2 = d.shoulder_radius, d.shoulder_z
    taper = (foot - r1) / (z1 - z0)
    dr, dz = r1 - r2, z2 - z1
    dx = (dr * dr + dz * dz) / (2 * (dr - taper * dz))
    cx, cz = r1 - dx, z1 - taper * dx
    R = hypot(dx, taper * dx)
    t1 = atan2(z1 - cz, r1 - cx)
    t2 = atan2(z2 - cz, r2 - cx)

    def arc(t, radius):
        return cx + radius * cos(t), cz + radius * sin(t)

    cavity = R - d.wall
    lid = z2 - d.roof
    end_r = sqrt(cavity * cavity - (lid - cz)**2)
    ti = atan2(lid - cz, end_r)
    ri, zi = arc(t1, cavity)
    mouth = ri + zi * taper
    assert 0 < d.port_radius < d.neck_radius < r2
    assert d.port_radius < cx + end_r and mouth < foot
    assert ri + taper * (zi - d.seat_z) < d.bolt_circle / 2 - d.seat_radius
    return (cq.Workplane("XZ")
            .moveTo(mouth, 0).lineTo(50, 0).lineTo(50, z0)
            .lineTo(foot, z0).lineTo(r1, z1)
            .threePointArc(arc((t1 + t2) / 2, R), (r2, z2))
            .lineTo(d.neck_radius, z2).lineTo(d.neck_radius, d.height)
            .lineTo(d.port_radius, d.height).lineTo(d.port_radius, lid)
            .lineTo(cx + end_r, lid)
            .threePointArc(arc((t1 + ti) / 2, cavity), (ri, zi))
            .close())


def seat_blank(d):
    """Tangent arcs join the bolt seat to the cylindrical flange envelope."""
    p, r, f = d.bolt_circle / 2, d.seat_radius, d.seat_blend
    assert 0 < f < r and p + r > 50
    x = ((50 - f)**2 - (r - f)**2 + p*p) / (2*p)
    y = sqrt((50 - f)**2 - x*x)
    a, b = atan2(y, x), atan2(y, x - p)
    A = (50*cos(a), 50*sin(a))
    B = (p + r*cos(b), r*sin(b))
    M = (x + f*cos((a + b)/2), y + f*sin((a + b)/2))
    return (cq.Workplane("XY", origin=(0, 0, d.flange))
            .moveTo(A[0], -A[1]).threePointArc((50, 0), A)
            .threePointArc(M, B)
            .threePointArc((p - r, 0), (B[0], -B[1]))
            .threePointArc((M[0], -M[1]), (A[0], -A[1])).close()
            .extrude(d.seat_z - d.flange).val())


def build(d=Housing()):
    assert d.diameter > 0 and d.flange < d.seat_z < d.tangent_z
    assert d.count >= 3 and 0 < d.bolt_radius < d.seat_radius
    pitch = d.bolt_circle / 2
    body = section(d).revolve(360, (0, 0), (0, 1))

    # Put the revolution seam between seats.
    body = body.rotate((0, 0, 0), (0, 0, 1), 180 / d.count)

    def repeated(seed):
        return cq.Workplane("XY").newObject([
            seed.rotate((0, 0, 0), (0, 0, 1), 360*j/d.count) for j in range(d.count)
        ])

    def pattern(radius, z, top):
        tool = cq.Workplane("XY", origin=(pitch, 0, z)).circle(radius).extrude(top - z)
        return repeated(tool.val())

    # Cut first, so each rolled edge stops at the seating plane.
    body = body.cut(pattern(d.seat_radius, d.seat_z, d.height + 1), clean=False)
    shell = body.solids().val()
    runs = [edge for edge in shell.Edges()
            if edge.geomType() == "BSPLINE"
            and edge.BoundingBox().zmin >= d.seat_z - 1e-4
            and edge.BoundingBox().zmax < d.shoulder_z]
    if len(runs) != 3 * d.count:
        raise ValueError("The relief must cross the skirt and the shoulder arc.")
    body = cq.Workplane("XY").newObject([shell.fillet(d.relief_blend, runs)])
    seats = repeated(seat_blank(d))
    # Keep co-cylindrical trim boundaries at the flange and pad tangencies.
    body = body.union(seats, clean=False)
    body = body.cut(pattern(d.bolt_radius, -1, d.seat_z + 1), clean=False)
    piece = body.solids().vals()
    if len(piece) != 1 or not piece[0].isValid():
        raise ValueError("Invalid housing. Check wall thickness and seat clearances.")
    return piece[0] if d.diameter == 100 else piece[0].scale(d.diameter / 100.0)


def export(part, folder):
    folder = Path(folder)
    cq.exporters.export(part, str(folder / "model.step"))
    part.exportStl(str(folder / "model.stl"), tolerance=0.008,
                   angularTolerance=0.06, relative=False, parallel=False)


if __name__ == "__main__":
    shape = build()
    print(f"Volume {shape.Volume():.6f}   Solids {len(shape.Solids())}")
    export(shape, Path(__file__).resolve().parent)

