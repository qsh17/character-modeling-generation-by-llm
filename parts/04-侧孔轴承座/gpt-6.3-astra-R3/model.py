"""Parametric eye housing. Dimensions are ratios in a nominal 100-unit frame.

+Z faces the sockets. The top face of the housing is at Z=0.
The eye axis is X=Y=0. The transverse port opens toward -Y.
Run with Python and CadQuery 2.6 to rebuild STEP and STL next to this file.
"""
from dataclasses import dataclass
from math import atan, degrees, sqrt
from pathlib import Path

import cadquery as cq


@dataclass(frozen=True)
class Dimensions:
    # Overall scale and plan form
    diameter: float = 100.0
    thickness: float = 37.45
    end_half_width: float = 42.50
    end_station: float = 86.00
    port_station: float = 89.60
    # Eye and annular relief
    eye_radius: float = 22.40
    lip_radius: float = 29.10
    groove_radius: float = 35.85
    lip_height: float = 3.28
    lower_lip_height: float = 4.14
    groove_depth: float = 3.29
    # Axial port. Depth and termination are inferred.
    barrel_radius: float = 25.35
    shoulder_station: float = 52.35
    runout: float = 3.90
    port_radius: float = 16.90
    mouth_radius: float = 18.45
    lead_depth: float = 0.88
    port_depth: float = 40.50
    # Matched socket heads
    head_half_pitch: float = 32.08
    head_station: float = 71.12
    head_radius: float = 10.15
    head_height: float = 8.60
    edge_radius: float = 0.90
    hex_flats: float = 10.00
    hex_depth: float = 4.30
    # Lubrication fitting on the +X flank
    fitting_station: float = 17.98
    fitting_length: float = 12.54
    fitting_flats: float = 8.94
    wrench_length: float = 3.48


def housing(d):
    w, e, p = d.end_half_width, d.end_station, d.port_station
    plate = (cq.Workplane("XY").moveTo(50, 0)
             .threePointArc((0, 50), (-50, 0))
             .lineTo(-w, -e).lineTo(0, -p).lineTo(w, -e)
             .close().extrude(-d.thickness).val())
    r = d.barrel_radius
    half = d.thickness / 2
    y = d.shoulder_station
    main = cq.Solid.makeCylinder(r, p-y, (0, -p, -half), (0, 1, 0))
    taper = cq.Solid.makeCone(r, half-1.0, d.runout*(r-half+1)/(r-half),
                              (0, -y, -half), (0, 1, 0))
    blind = cq.Solid.makeCylinder(d.port_radius, d.port_depth+1,
                                  (0, -p-1, -half), (0, 1, 0))
    # The two visible edges of the port come from a short conical lead-in.
    lead = cq.Solid.makeCone(d.mouth_radius, d.port_radius, d.lead_depth,
                             (0, -p, -half), (0, 1, 0))
    return plate.fuse(main).fuse(taper).cut(blind.fuse(lead))


def eye(part, d):
    # The two seats share radii and groove depth. The lower rim has its own height.
    t, g = d.thickness, d.groove_depth
    underside = -t - d.lower_lip_height
    length = d.lip_height - underside
    for z in (-g, -t-1):
        part = part.cut(cq.Solid.makeCylinder(d.groove_radius, g+1, (0, 0, z)))
    rim = cq.Solid.makeCylinder(d.lip_radius, length, (0, 0, underside))
    bore = cq.Solid.makeCylinder(d.eye_radius, length+2, (0, 0, underside-1))
    return part.fuse(rim).cut(bore)


def head(d):
    cap = (cq.Workplane("XY", origin=(0, 0, -0.5))
           .circle(d.head_radius).extrude(d.head_height+0.5)
           .edges(">Z").fillet(d.edge_radius))
    socket = (cq.Workplane("XY", origin=(0, 0, d.head_height-d.hex_depth))
              .polygon(6, 2*d.hex_flats/sqrt(3)).extrude(d.hex_depth+1))
    return cap.cut(socket).val()


def fitting(d):
    """Turn the neck and nose, then trim the root to six wrench flats."""
    slope = (50-d.end_half_width)/d.end_station
    center_x = 50 - slope*d.fitting_station
    L = d.fitting_length
    corner = d.fitting_flats/sqrt(3)
    stock = (cq.Workplane("YZ", origin=(-1, 0, 0))
             .polygon(6, 2*corner).extrude(L+2).val())
    # Arc stations are fractions of the nominal exposed length.
    s = L/12.54
    turned = (cq.Workplane("XY").moveTo(-0.8, 0)
              .lineTo(-0.8, corner+0.48)
              .lineTo(d.wrench_length-0.55*s, corner+0.48)
              .lineTo(4.55*s, 4.23)
              .threePointArc((6.68*s, 3.42), (7.45*s, 3.51))
              .lineTo(9.18*s, 3.93)
              .threePointArc((9.66*s, 3.99), (10.58*s, 3.77))
              .lineTo(L, 2.73).lineTo(L, 0).close()
              .revolve(360, (0, 0), (1, 0)).val())
    local = stock.intersect(turned)
    # Seat the hexagon normal to the sloping side of the plate.
    return (local.rotate((0, 0, 0), (0, 0, 1), -degrees(atan(slope)))
            .translate((center_x, -d.fitting_station, -d.thickness/2)))


def build(d=Dimensions()):
    if not (0 < d.eye_radius < d.lip_radius < d.groove_radius < 50
            and 0 < d.port_radius < d.mouth_radius < d.barrel_radius
            and 0 < d.lead_depth < d.port_depth
            and d.port_radius < d.thickness/2 < d.barrel_radius
            and 0 < d.groove_depth < d.thickness/2
            and min(d.lip_height, d.lower_lip_height) > 0
            and d.port_station-d.port_depth > d.groove_radius
            and 0 < d.hex_depth < d.head_height and d.diameter > 0):
        raise ValueError("Dimensions conflict with the two bores or seating faces")
    part = eye(housing(d), d)
    cap = head(d)
    for x in (-d.head_half_pitch, d.head_half_pitch):
        part = part.fuse(cap.translate((x, -d.head_station, 0)))
    part = part.fuse(fitting(d)).clean()
    if len(part.Solids()) != 1 or not part.isValid():
        raise ValueError("Housing must form one valid solid")
    solid = part.Solids()[0]
    return solid if d.diameter == 100 else solid.scale(d.diameter/100)


def export(d=Dimensions(), folder=None):
    directory = Path(folder) if folder is not None else Path(__file__).resolve().parent
    solid = build(d)
    solid.exportStep(str(directory / "model.step"))
    if not solid.exportStl(str(directory / "model.stl"), tolerance=0.003,
                           angularTolerance=0.045, relative=False, parallel=False):
        raise RuntimeError("STL export failed")
    return solid


if __name__ == "__main__":
    shape = export()
    print(f"One solid, nominal volume = {shape.Volume():.6f}")

