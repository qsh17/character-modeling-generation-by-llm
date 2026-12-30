"""Slotted bracket with a two-sided journal. Dimensions use a nominal base span of 100.
Run with Python and CadQuery 2.6 to rebuild the STEP and STL beside this file.
X spans the foot, Y points away from the rib, Z rises from the underside.
"""
from dataclasses import dataclass
from math import cos, sin, radians, sqrt, atan2
from pathlib import Path
import cadquery as cq


@dataclass(frozen=True)
class Dimensions:
    width: float = 100.0
    depth: float = 49.9
    foot: float = 20.6
    plate: float = 13.3
    axis: float = 85.9
    boss_radius: float = 22.1
    bore_radius: float = 7.1
    projection: float = 12.45   # Forward of plate
    rear_boss: float = 6.2
    rib_width: float = 11.1
    mounting_pitch: float = 64.8
    mounting_setback: float = 17.6   # From front edge of foot
    mounting_radius: float = 7.1
    track_radius: float = 101.95
    half_angle: float = 37.0  # Degrees measured from positive Z
    band_radius: float = 20.55
    opening_radius: float = 10.6
    rear_band: float = 18.45
    shoulder_radius: float = 104.0
    root_radius: float = 6.35
    rear_blend: float = 6.0


def build(d=Dimensions()):
    h, a, r, b = d.axis, radians(d.half_angle), d.track_radius, d.band_radius
    w, t, v = d.width / 2, d.plate, d.plate + d.projection
    x, z = r * sin(a), h + r * cos(a)
    assert 0 < d.opening_radius < b < r
    assert d.bore_radius < d.boss_radius and t < v < d.depth
    assert d.mounting_pitch / 2 + d.mounting_radius < w
    assert 0 <= d.rear_blend < d.rear_boss
    assert 0 <= d.root_radius < d.projection
    assert d.mounting_radius < d.mounting_setback
    assert d.mounting_setback + d.mounting_radius < d.depth - t - d.root_radius

    def plane(y):
        return cq.Workplane("XZ", origin=(0, y, 0))

    def radial(q, sign=1):
        return sign * q * sin(a), h + q * cos(a)

    def ring_segment(radius, y, length):
        inner, outer = r - radius, r + radius
        return (plane(y).moveTo(*radial(outer, -1))
                .threePointArc((0, h + outer), radial(outer))
                .threePointArc((x + radius, z), radial(inner))
                .threePointArc((0, h + inner), radial(inner, -1))
                .threePointArc((-x - radius, z), radial(outer, -1))
                .close().extrude(length))

    # The shoulder circle is externally tangent to the rounded end of the band.
    s = d.shoulder_radius
    theta = atan2(sqrt((s+b)**2 - (w+s-x)**2), w+s-x)
    join_z = z - (s+b)*sin(theta)
    assert d.foot < join_z

    def shoulder(phi, sign=1):
        return sign * (w + s * (1 - cos(phi))), join_z + s*sin(phi)

    web = (plane(0).moveTo(-w, d.foot).lineTo(w, d.foot).lineTo(w, join_z)
           .threePointArc(shoulder(theta/2), shoulder(theta))
           .threePointArc((x + b, z), radial(r+b))
           .threePointArc((0, h + r + b), radial(r+b, -1))
           .threePointArc((-x - b, z), shoulder(theta, -1))
           .threePointArc(shoulder(theta/2, -1), (-w, join_z))
           .close().extrude(t))
    base = cq.Workplane("XY").center(0, -d.depth/2).rect(d.width, d.depth).extrude(d.foot)
    arch = ring_segment(b, d.rear_band, d.rear_band)
    boss = plane(d.rear_boss).center(0, h).circle(d.boss_radius).extrude(v + d.rear_boss)
    rib = (cq.Workplane("XY").center(0, -(v+t)/2).rect(d.rib_width, v-t)
           .extrude(h-d.foot).translate((0, 0, d.foot)))
    part = base.union(web).union(arch).union(boss).union(rib)

    # Blend the foot, rib and two boss roots while keeping the exposed faces planar.
    def root(e):
        bb = e.BoundingBox()
        def at(lo, hi, p):
            return max(abs(lo - p), abs(hi - p)) < 1e-5
        on_plate = at(bb.ymin, bb.ymax, -t)
        on_base = at(bb.zmin, bb.zmax, d.foot)
        if e.geomType() == "CIRCLE":
            return (on_plate and
                    abs(e.radius() - d.boss_radius) < 1e-5 and
                    abs(e.arcCenter().z - h) < 1e-5)
        return ((on_base and (on_plate or (bb.xmin > -w+1 and bb.xmax < w-1))) or
                (on_plate and abs(abs(e.Center().x)-d.rib_width/2) < 1e-5
                 and bb.zmax < h and bb.zlen > 0.01))

    if d.root_radius > 0:
        part = part.edges().filter(root).fillet(d.root_radius)

    # The back projection is shorter, so its blend is sized independently.
    def journal_back(e):
        return (e.geomType() == "CIRCLE" and abs(e.radius() - d.boss_radius) < 1e-5
                and abs(e.arcCenter().z - h) < 1e-5 and abs(e.arcCenter().y) < 1e-5)
    if d.rear_blend > 0:
        part = part.edges().filter(journal_back).fillet(d.rear_blend)

    opening = ring_segment(d.opening_radius, d.rear_band+1, d.rear_band+t+2)
    bore = plane(d.rear_boss+1).center(0, h).circle(d.bore_radius).extrude(v+d.rear_boss+2)
    mounting = (cq.Workplane("XY", origin=(0, 0, -1))
                .pushPoints([(i*d.mounting_pitch/2, -d.depth + d.mounting_setback)
                             for i in (-1, 1)]).circle(d.mounting_radius).extrude(d.foot+2))
    body = part.cut(opening).cut(bore).cut(mounting).clean().val()
    assert body.isValid() and len(body.Solids()) == 1
    return body.Solids()[0]


def export(body, folder):
    step, stl = folder / "model.step", folder / "model.stl"
    body.exportStep(str(step), write_pcurves=True)
    body.exportStl(str(stl), tolerance=0.01, angularTolerance=0.055, relative=False)
    # OCC can emit coincident vertices at a fillet pole. Keep only triangles of positive area.
    import struct
    buf = stl.read_bytes()
    count, = struct.unpack_from("<I", buf, 80)
    assert len(buf) == 84 + 50 * count
    records = bytearray()
    for offset in range(84, len(buf), 50):
        xyz = struct.unpack_from("<9f", buf, offset + 12)
        ax, ay, az = (xyz[i+3] - xyz[i] for i in range(3))
        bx, by, bz = (xyz[i+6] - xyz[i] for i in range(3))
        if (ay*bz-az*by, az*bx-ax*bz, ax*by-ay*bx) != (0., 0., 0.):
            records.extend(buf[offset:offset + 50])
    with stl.open("wb") as mesh:
        mesh.write(b"Slotted bracket".ljust(80, b" "))
        mesh.write(struct.pack("<I", len(records)//50))
        mesh.write(records)
    print("Solid volume", body.Volume(), "Triangle count", len(records)//50)


if __name__ == "__main__":
    export(build(), Path(__file__).resolve().parent)
