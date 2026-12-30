"""Clevis bracket. Nominal units, with the upright sleeve at the origin.

X runs along the two pin axes. The fork faces -Y, the single eye +Y.
Run this file from any directory to write STEP and STL beside the script.
Requires CadQuery 2.6. Edit dimensions in a copy. To set the absolute scale
after measuring the real sleeve diameter, pass --outer-diameter to that copy.
"""
from dataclasses import dataclass
from pathlib import Path
import cadquery as cq


@dataclass(frozen=True)
class Dimensions:
    diameter: float = 100.0
    height: float = 161.2
    axial_bore: float = 54.0
    fork_offset: float = 75.1
    fork_width: float = 52.0
    fork_bore: float = 36.8
    slot_width: float = 12.0
    slot_start: float = 30.0  # Distance from the sleeve axis to the slot floor
    eye_offset: float = 115.2
    eye_length: float = 80.0
    eye_bore: float = 45.0
    bridge_width: float = 40.0
    rib_width: float = 20.0
    rib_run_per_rise: float = 0.5


def block(width, y0, y1, z0, z1):
    return cq.Solid.makeBox(width, y1 - y0, z1 - z0, (-width / 2, y0, z0))


def journal(length, y, z, radius):
    return cq.Solid.makeCylinder(radius, length, (-length / 2, y, z), (1, 0, 0))


def build(d=Dimensions()):
    r, h = d.diameter / 2, d.height
    mid = h / 2
    pin_r = h / 4  # Both outer arcs are tangent to the two half-height pads.
    a, b = -d.fork_offset, d.eye_offset
    inset = 0.68 * r
    assert 0 < d.axial_bore / 2 < d.slot_start < r
    assert -a - d.fork_bore / 2 > r and b - d.eye_bore / 2 > r
    assert 0 < d.slot_width < d.fork_width
    assert inset**2 + (max(d.fork_width, d.bridge_width) / 2)**2 < r**2
    assert 0 < d.rib_width < d.bridge_width < d.eye_length
    foot = r + (h - mid) * d.rib_run_per_rise
    assert r < foot < b
    assert 0 < d.fork_bore < 2 * pin_r and 0 < d.eye_bore < 2 * pin_r

    # Tangent cheeks on the same blank, subsequently split by the slot.
    sleeve = cq.Solid.makeCylinder(r, h)
    clevis = block(d.fork_width, a, -inset, mid, h)
    clevis = clevis.fuse(journal(d.fork_width, a, h - pin_r, pin_r)).clean()

    # The rear eye is wider than its supporting bridge.
    bridge = block(d.bridge_width, inset, b, 0, mid)
    eye = journal(d.eye_length, b, pin_r, pin_r)
    rib = (cq.Workplane("YZ", origin=(-d.rib_width / 2, 0, 0))
           .polyline([(inset, mid), (foot, mid), (r, h), (inset, h)])
           .close().extrude(d.rib_width).val())
    part = sleeve.fuse(clevis, bridge, eye, rib).clean()

    overrun = 0.1 * r
    slot = block(d.slot_width, a - pin_r - overrun, -d.slot_start, -overrun, h + overrun)
    axial = cq.Solid.makeCylinder(d.axial_bore / 2, h + 2 * overrun, (0, 0, -overrun))
    upper_pin = journal(d.fork_width + 2 * overrun, a, h - pin_r, d.fork_bore / 2)
    lower_pin = journal(d.eye_length + 2 * overrun, b, pin_r, d.eye_bore / 2)
    part = part.cut(axial, slot, upper_pin, lower_pin).clean()
    assert part.isValid() and len(part.Solids()) == 1
    return part.Solids()[0]


def export(folder, d=Dimensions(), outer_diameter=None):
    shape = build(d)
    if outer_diameter is not None:
        if not 0 < outer_diameter < float("inf"):
            raise ValueError("The measured diameter must be positive and finite.")
        shape = shape.scale(outer_diameter / d.diameter)
    folder = Path(folder)
    shape.exportStep(str(folder / "model.step"))
    ok = shape.exportStl(str(folder / "model.stl"), tolerance=0.004,
                         angularTolerance=0.035, relative=False, parallel=False)
    assert ok
    return shape


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outer-diameter", type=float,
                        help="Scale all features to a known sleeve diameter.")
    args = parser.parse_args()
    solid = export(Path(__file__).resolve().parent, outer_diameter=args.outer_diameter)
    print("Solid volume", round(solid.Volume(), 5))