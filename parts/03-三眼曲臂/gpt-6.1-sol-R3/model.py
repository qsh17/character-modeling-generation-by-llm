"""Three-eye arched bracket. Nominal units; no dimensional scale is present in the photos.

Run with Python and CadQuery installed. Exports are written beside this program.
The x direction follows the arms, y is the bore axis, z is vertical.
"""
from pathlib import Path
import argparse
import json
import cadquery as cq
import numpy as np
import trimesh

PARAMS = {
    "center_x": 0.0, "center_z": 26.1,
    "short_x": -34.0, "short_z": 0.0,
    "long_x": 63.0, "long_z": 0.0,
    "center_radius": 20.0, "center_bore": 13.5,
    "end_radius": 10.0, "end_bore": 6.8,
    "web_thickness": 11.5, "web_y": -1.7, "center_thickness": 21.2,
    "end_thickness": 18.5, "center_y": 0.0, "end_y": 0.0,
    "rim_round": 1.8,
    "arch_short_height": 13.5, "arch_long_height": 4.5,
    "long_web_thickness": 10.7, "long_web_y": -2.3,
    "short_control_height": 1.0, "short_join_height": 13.0,
    "long_control_height": 15.0, "long_join_height": 11.0,
}

def plate(work, thickness, y=0.0):
    return work.extrude(thickness).translate((0, y + thickness/2, 0))

def build(p=None):
    p = dict(PARAMS, **(p or {}))
    a, b = p['short_x'], p['long_x']
    h = p['center_z']
    # The smoothly curved web joins all three bearing seats.
    profile = (cq.Workplane('XZ').moveTo(a-5, 5)
        .bezier([(a+9, 18), (-24, h+p['short_control_height']), (-11, h+p['short_join_height'])], includeCurrent=True)
        .threePointArc((0, h+19), (11, h+16))
        .bezier([(25, 26), (41, p['long_control_height']), (b-1, p['long_join_height'])], includeCurrent=True)
        .threePointArc((b+8, 0), (b-4, -7))
        .bezier([(30, p['arch_long_height']), (-5, p['arch_short_height']), (a+4, -7)], includeCurrent=True)
        .threePointArc((a-8, -1), (a-5, 5)).close())
    body = plate(profile, p['web_thickness']+4.0, p['web_y'])
    # A gently tapering, slightly offset web follows the plan-view edge evidence.
    x0, x1 = 0.0, b-12.0
    top0 = p['web_y'] + p['web_thickness']/2
    bot0 = p['web_y'] - p['web_thickness']/2
    top1 = p['long_web_y'] + p['long_web_thickness']/2
    bot1 = p['long_web_y'] - p['long_web_thickness']/2
    envelope = (cq.Workplane('XY', origin=(0,0,-20))
        .moveTo(a-15,bot0).lineTo(x0,bot0)
        .bezier([(x0+(x1-x0)/3,bot0),(x0+2*(x1-x0)/3,bot1),(x1,bot1)],includeCurrent=True)
        .lineTo(b+15,bot1).lineTo(b+15,top1).lineTo(x1,top1)
        .bezier([(x0+2*(x1-x0)/3,top1),(x0+(x1-x0)/3,top0),(x0,top0)],includeCurrent=True)
        .lineTo(a-15,top0).close().extrude(90))
    body = body.intersect(envelope)
    for x,z,r,t,y in [
        (p['center_x'], h, p['center_radius'], p['center_thickness'], p['center_y']),
        (a, p['short_z'], p['end_radius'], p['end_thickness'], p['end_y']),
        (b, p['long_z'], p['end_radius'], p['end_thickness'], p['end_y']),
    ]:
        seat = plate(cq.Workplane('XZ').center(x,z).circle(r), t, y)
        seat = seat.edges('%Circle').fillet(p['rim_round'])
        body = body.union(seat)
    for x,z,r in [
        (p['center_x'], h, p['center_bore']),
        (a, p['short_z'], p['end_bore']),
        (b, p['long_z'], p['end_bore']),
    ]:
        cutter = plate(cq.Workplane('XZ').center(x,z).circle(r), 50)
        body = body.cut(cutter)
    return body.clean()

def export_model(p=None, output=None):
    p = dict(PARAMS, **(p or {}))
    out = Path(output) if output else Path(__file__).resolve().parent
    out.mkdir(parents=True, exist_ok=True)
    shape = build(p)
    if not shape.val().isValid() or len(shape.solids().vals()) != 1:
        raise ValueError('The bracket must be one valid solid')
    cq.exporters.export(shape, str(out/'model.step'))
    cq.exporters.export(shape, str(out/'model.stl'), tolerance=0.035, angularTolerance=0.08)
    reopened = cq.importers.importStep(str(out/'model.step'))
    mesh = trimesh.load_mesh(out/'model.stl')
    if not reopened.val().isValid() or len(reopened.solids().vals()) != 1:
        raise ValueError('STEP reopening failed')
    if not mesh.is_watertight or not mesh.is_winding_consistent or not np.isfinite(mesh.vertices).all():
        raise ValueError('The exported mesh failed the closed-surface check')
    if abs(mesh.volume-reopened.val().Volume())/reopened.val().Volume() > 0.002:
        raise ValueError('The mesh and STEP volumes disagree')
    print(json.dumps({'valid':shape.val().isValid(), 'solids':len(shape.solids().vals()),
                      'volume':shape.val().Volume(), 'parameters':p}))
    return shape

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--parameters', type=Path, help='Optional JSON parameter overrides')
    parser.add_argument('--output', type=Path, help='Optional export directory')
    args = parser.parse_args()
    overrides = json.loads(args.parameters.read_text()) if args.parameters else None
    export_model(overrides, args.output)
