"""Parametric three-bore link. Coordinates use a nominal end-to-end span of 100."""
from dataclasses import dataclass
from math import atan2, cos, hypot, pi, sin, sqrt
from pathlib import Path

import cadquery as cq


@dataclass(frozen=True)
class Dimensions:
    # X runs from the short arm to the long arm. Y is the bore axis, Z is up.
    span: float = 100.0
    short_center_distance: float = 28.35
    center_height: float = 29.98
    center_radius: float = 16.92
    end_radius: float = 8.50
    center_bore: float = 11.70
    end_bore: float = 5.99
    center_width: float = 16.74
    end_width: float = 16.71
    web_width: float = 9.88
    outer_round: float = 0.55
    bore_round: float = 0.45
    shoulder_round: float = 1.25
    rim_width: float = 1.25
    floor_inset: float = 2.75
    pocket_depth: float = 1.55
    lip_land: float = 0.20
    floor_land: float = 1.45
    floor_corner: float = 1.35
    # The outer beam is bounded by three arcs tangent to the bore bosses.
    short_blend_radius: float = 62.5
    long_blend_radius: float = 67.7
    underside_radius: float = 64.8



@dataclass(frozen=True)
class Boss:
    x: float
    z: float
    radius: float
    bore: float
    y0: float
    y1: float

def bosses(d):
    half = d.web_width / 2
    x_short = -d.short_center_distance
    x_long = x_short + d.span - 2 * d.end_radius
    return (Boss(x_short, d.end_radius, d.end_radius, d.end_bore, half-d.end_width, half),
            Boss(0, d.center_height, d.center_radius, d.center_bore, -d.center_width/2, d.center_width/2),
            Boss(x_long, d.end_radius, d.end_radius, d.end_bore, -half, d.end_width-half))


@dataclass(frozen=True)
class Arc:
    center: tuple
    radius: float
    start: float
    angle: float

    def point(self, t):
        a = self.start + self.angle*t
        return (self.center[0]+self.radius*cos(a), self.center[1]+self.radius*sin(a))

    def edge(self, y, a=0.0, b=1.0):
        return cq.Edge.makeThreePointArc(vector(self.point(a), y),
                                         vector(self.point((a+b)/2), y),
                                         vector(self.point(b), y))


def tangent_arc(left, right, radius, above, inset):
    dx, dz = right.x-left.x, right.z-left.z
    distance = hypot(dx, dz)
    r0, r1 = radius+left.radius, radius+right.radius
    u = (r0*r0-r1*r1+distance*distance)/(2*distance)
    v = sqrt(r0*r0-u*u)*(1 if above else -1)
    x = left.x+(u*dx-v*dz)/distance
    z = left.z+(u*dz+v*dx)/distance
    start = atan2(left.z-z, left.x-x)
    end = atan2(right.z-z, right.x-x)
    return Arc((x,z), radius+inset, start, (end-start+pi) % (2*pi)-pi)


def curves(d, inset=0.0):
    short, center, long = bosses(d)
    return (tangent_arc(short, center, d.short_blend_radius, True, inset),
            tangent_arc(center, long, d.long_blend_radius, True, inset),
            tangent_arc(short, long, d.underside_radius, False, inset))


def vector(p, y):
    return cq.Vector(p[0], y, p[1])


def line(a, b, y):
    return cq.Edge.makeLine(vector(a, y), vector(b, y))


def sweep(edges, width):
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(edges), [], cq.Vector(0, width, 0))


def web(d, width=None):
    a, b, lower = curves(d)
    width = d.web_width if width is None else width
    y = -width/2
    return sweep([a.edge(y), line(a.point(1), b.point(0), y), b.edge(y),
                  line(b.point(1), lower.point(1), y), lower.edge(y, 1, 0),
                  line(lower.point(0), a.point(0), y)], width)


def intersections(curve, b, extra):
    # Intersections between the offset beam profile and the protected boss.
    x, z = curve.center
    dx, dz = b.x-x, b.z-z
    h = hypot(dx,dz)
    radius = b.radius+extra
    u = (curve.radius**2-radius**2+h*h)/(2*h)
    v = sqrt(max(0,curve.radius**2-u*u))
    roots = []
    for sign in (-1,1):
        xx, zz = (u*dx-sign*v*dz)/h, (u*dz+sign*v*dx)/h
        theta = (atan2(zz,xx)-curve.start+pi) % (2*pi)-pi
        t = theta/curve.angle
        if 0 <= t <= 1:
            roots.append(t)
    if not roots:
        raise ValueError("The inset no longer meets the boss. Check the web and rim dimensions.")
    return sorted(roots)


def boss_arc(a, b, boss, y):
    start = atan2(a[1]-boss.z, a[0]-boss.x)
    end = atan2(b[1]-boss.z, b[0]-boss.x)
    mid = start + (end-start) % (2*pi)/2
    radius = hypot(a[0]-boss.x, a[1]-boss.z)
    c = boss.x+radius*cos(mid), boss.z+radius*sin(mid)
    return cq.Edge.makeThreePointArc(vector(a, y), vector(c, y), vector(b, y))


def pocket_section(d, long_arm, y, fraction):
    s, c, l = bosses(d)
    left, right = (c, l) if long_arm else (s, c)
    inset = d.rim_width+(d.floor_inset-d.rim_width)*fraction
    land = d.lip_land+(d.floor_land-d.lip_land)*fraction
    short_top, long_top, lower = curves(d, inset)
    upper = long_top if long_arm else short_top
    i, j = intersections(upper, left, land)[-1], intersections(upper, right, land)[0]
    k, m = intersections(lower, left, land)[-1], intersections(lower, right, land)[0]
    edges = [upper.edge(y, i, j), boss_arc(upper.point(j), lower.point(m), right, y),
             lower.edge(y, m, k), boss_arc(lower.point(k), upper.point(i), left, y)]
    wire = cq.Wire.assembleEdges(edges)
    corner = d.floor_corner+d.floor_inset-inset
    return wire.fillet2D(corner, wire.Vertices())


def pocket(d, long_arm):
    # Two counter-facing shallow recesses with drafted, softened walls.
    sign = -1 if long_arm else 1
    face = sign*d.web_width/2
    depth = d.pocket_depth
    # Closely spaced stations near the ends let each wall ease into its floor and rim.
    stations = [(0.0, -0.08), (0.08, 0.025*depth), (0.43, 0.40*depth),
                (0.78, 0.875*depth), (1.0, depth)]
    wires = [pocket_section(d, long_arm, face-sign*recess, fraction)
             for fraction, recess in stations]
    return cq.Solid.makeLoft(wires, ruled=False)


def shoulder(b, face, sign, radius, limit):
    # The turned quarter-round only occupies the footprint of the connecting web.
    r = b.radius
    k = radius/sqrt(2)
    section = (cq.Workplane("XY").moveTo(r-0.15, face-sign*0.10)
               .lineTo(r+radius, face-sign*0.10).lineTo(r+radius, face)
               .threePointArc((r+radius-k, face+sign*(radius-k)), (r, face+sign*radius))
               .lineTo(r-0.15, face+sign*radius).close())
    flare = section.revolve(360, (0,0), (0,1)).val().translate((b.x,0,b.z))
    return flare.intersect(limit)


def drum(b, edge_round):
    solid = cq.Solid.makeCylinder(b.radius, b.y1-b.y0,
                                  cq.Vector(b.x, b.y0, b.z), cq.Vector(0, 1, 0))
    return cq.Workplane(obj=solid).edges("%Circle").fillet(edge_round).val()


def bore_tool(b, f):
    r, a, z = b.bore, b.y0, b.y1
    k = f/sqrt(2)
    section = (cq.Workplane("XY").moveTo(0, a-1).lineTo(r+f, a-1).lineTo(r+f, a)
               .threePointArc((r+f-k, a+f-k), (r, a+f)).lineTo(r, z-f)
               .threePointArc((r+f-k, z-f+k), (r+f, z))
               .lineTo(r+f, z+1).lineTo(0, z+1).close())
    return section.revolve(360, (0, 0), (0, 1)).val().translate((b.x, 0, b.z))


def build(d=None):
    d = d or Dimensions()
    rings = bosses(d)
    limit = web(d, d.web_width+2*d.shoulder_round+0.4)
    half = d.web_width/2
    roots = [shoulder(b, sign*half, sign, d.shoulder_round, limit)
             for b, sign in [(rings[0], -1), (rings[1], -1), (rings[1], 1), (rings[2], 1)]]
    solid = web(d).fuse(*(drum(b, d.outer_round) for b in rings), *roots).clean()
    for long_arm in (False, True):
        solid = solid.cut(pocket(d, long_arm))
    for b in rings:
        solid = solid.cut(bore_tool(b, d.bore_round))
    result = solid.clean().Solids()
    if len(result) != 1 or not result[0].isValid():
        raise ValueError("The parameters do not produce one valid solid.")
    return result[0]


def export(folder):
    folder = Path(folder)
    result = build()
    cq.exporters.export(result, str(folder/"model.step"))
    result.exportStl(str(folder/"model.stl"), tolerance=0.022, angularTolerance=0.13,
                     relative=False, parallel=False)


if __name__ == "__main__":
    export(Path(__file__).resolve().parent)
