"""Three-eye lever. Run with Python 3 and CadQuery 2.6.
All lengths are nominal. X joins end bores, +Z goes to the crown, bores run along Y.
"""
from dataclasses import dataclass
from pathlib import Path
from math import hypot, sqrt
import re
import cadquery as cq

@dataclass(frozen=True)
class Dimensions:
    pitch: float = 100.0
    pivot_x: float = 34.20     # from the short-arm bore
    rise: float = 26.0
    end_radius: float = 10.15
    pivot_radius: float = 20.12
    end_bore: float = 7.25     # radii
    pivot_bore: float = 14.20
    thickness: float = 12.0
    eye_width: float = 20.0
    pivot_width: float = 20.0
    upper_short: float = 83.0
    upper_long: float = 81.0
    underside: float = 79.0
    rim: float = 2.67
    eye_land: float = 0.0
    pivot_land: float = 0.0
    corner: float = 1.75
    recess: float = 6.40
    eye_blend: float = 2.15
    pivot_blend: float = 1.70

# Construction circles in the XZ sketch.
@dataclass(frozen=True)
class Circle:
    x: float
    z: float
    r: float
    def offset(self, dr):
        return Circle(self.x, self.z, self.r + dr)
    def toward(self, other):
        dx, dz = other.x - self.x, other.z - self.z
        f = self.r / hypot(dx, dz)
        return (self.x + dx*f, self.z + dz*f)

def tangent(a, b, radius, sign):
    """Arc externally tangent to both circles, on a chosen side of their chord."""
    dx, dz = b.x-a.x, b.z-a.z
    chord = hypot(dx, dz)
    u = ((a.r+radius)**2 - (b.r+radius)**2 + chord**2) / (2*chord)
    v = sign * sqrt((a.r+radius)**2 - u*u)
    return Circle(a.x + (dx*u-dz*v)/chord, a.z + (dz*u+dx*v)/chord, radius)

def loop(circles, y):
    """Join consecutive tangencies, taking the exposed side of each end eye."""
    pts = [c.toward(circles[i-1]) for i,c in enumerate(circles)]
    def at(p):
        return cq.Vector(p[0], y, p[1])
    edges = []
    for i, c in enumerate(circles):
        a, b = pts[i], pts[(i+1) % len(pts)]
        m = c.toward(Circle((a[0]+b[0])/2, (a[1]+b[1])/2, 0.0))
        if len(circles) == 6 and i in (0, 4):
            m = (c.x + (-c.r if i == 0 else c.r), c.z)
        edges.append(cq.Edge.makeThreePointArc(at(a), at(m), at(b)))
    return cq.Wire.assembleEdges(edges)

def extrude(circles, y, dy):
    return cq.Solid.extrudeLinear(loop(circles, y), [], (0, dy, 0))

def tube_blank(c, y, dy):
    return cq.Solid.makeCylinder(c.r, abs(dy), (c.x, y, c.z),
                                 (0, 1 if dy > 0 else -1, 0))

def shoulder(c, y0, dy, radius):
    """Revolve the full boss cross-section, with a quarter-circle at the root."""
    side = 1 if dy > 0 else -1
    def xyz(r, h):
        return cq.Vector(c.x+r, y0 + side*h, c.z)
    corner = radius * (1 - 1/sqrt(2))
    p, q, m, t, u, v = (xyz(0,0), xyz(c.r+radius,0), xyz(c.r+corner,corner),
                        xyz(c.r,radius), xyz(c.r,abs(dy)), xyz(0,abs(dy)))
    line = cq.Edge.makeLine
    wire = cq.Wire.assembleEdges([line(p,q), cq.Edge.makeThreePointArc(q,m,t),
                                  line(t,u), line(u,v), line(v,p)])
    return cq.Solid.revolve(wire, [], 360, p, v)

def recess_loop(end, pivot, top, under, d):
    # The relief is bounded by four offsets, joined with tangent corner arcs.
    cs = [end.offset(d.eye_land), top.offset(d.rim),
          pivot.offset(d.pivot_land), under.offset(d.rim)]
    side = -1 if end.x < pivot.x else 1
    ring = []
    for i, c in enumerate(cs):
        ring += [c, tangent(c, cs[(i+1) % len(cs)], d.corner, side)]
    return ring

def build(d=Dimensions()):
    half = d.thickness/2
    short = Circle(-d.pitch/2, 0, d.end_radius)
    long = Circle(d.pitch/2, 0, d.end_radius)
    pivot = Circle(short.x + d.pivot_x, d.rise, d.pivot_radius)
    left = tangent(short, pivot, d.upper_short, 1)
    right = tangent(pivot, long, d.upper_long, 1)
    under = tangent(short, long, d.underside, -1)
    if hypot(pivot.x-under.x, pivot.z-under.z) <= pivot.r+under.r:
        raise ValueError("Insufficient clearance below the pivot")
    if not 0 < d.recess < d.thickness < min(d.eye_width, d.pivot_width):
        raise ValueError("Check the axial dimensions")
    if not (0 < d.end_bore < d.end_radius and 0 < d.pivot_bore < d.pivot_radius):
        raise ValueError("A bore must stay inside its boss")
    if not (0 < d.eye_blend < d.eye_width-d.thickness and
            0 < d.pivot_blend < d.pivot_width/2-half):
        raise ValueError("Shoulder radius exceeds available projection")
    profile = [short, left, pivot, right, long, under]
    blank = extrude(profile, -half, d.thickness)
    reach = max(d.eye_width, d.pivot_width)
    # Bound the revolved roots by the three tangent arcs of the web.
    envelope = extrude(profile, -reach, 2*reach)
    for c, side, extra, radius in (
            (long, 1, d.eye_width-d.thickness, d.eye_blend),
            (short, -1, d.eye_width-d.thickness, d.eye_blend),
            (pivot, 1, d.pivot_width/2-half, d.pivot_blend),
            (pivot, -1, d.pivot_width/2-half, d.pivot_blend)):
        extra_body = shoulder(c, side*half, side*extra, radius)
        blank = blank.fuse(extra_body.intersect(envelope)).clean()
    # Continue the recess wall on the boss cylinder when land is zero.
    for s, end, upper in ((1, short, left), (-1, long, right)):
        profile = recess_loop(end, pivot, upper, under, d)
        cutter = extrude(profile, s*reach, -s*(reach-half+d.recess))
        blank = blank.cut(cutter).clean()
    for c, bore in [(short,d.end_bore), (pivot,d.pivot_bore), (long,d.end_bore)]:
        drill = Circle(c.x, c.z, bore)
        blank = blank.cut(tube_blank(drill, -reach, 2*reach))
    blank = blank.clean()
    if len(blank.Solids()) != 1 or not blank.isValid():
        raise RuntimeError("Recheck tangent constraints")
    return blank.Solids()[0]

def export(out, d=Dimensions()):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    solid = build(d)
    step = out / 'model.step'
    solid.exportStep(str(step))
    data = step.read_text(encoding='ascii')
    data = re.sub(r"FILE_NAME\('[^']*'", "FILE_NAME('model.step'", data, count=1)
    step.write_text(data, encoding='ascii')
    if not solid.exportStl(str(out/'model.stl'), tolerance=0.002,
                            angularTolerance=0.075, relative=False, parallel=False):
        raise RuntimeError("STL export failed")
    return solid

if __name__ == '__main__':
    body = export(Path(__file__).resolve().parent)
    print(f"Solid volume {body.Volume():.5f} nominal units cubed")
