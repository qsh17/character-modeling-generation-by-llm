"""Parametric photo reconstruction. Dimensions are nominal, not measured millimetres.

Frame: X across the housing, Y toward the rounded end, Z upward.
Run with Python and CadQuery installed; exports are written beside this file.
"""
from pathlib import Path
import math
import cadquery as cq

PARAMS = {
    'width': 100.0, 'rear_width': 86.0, 'rear_length': 85.0, 'body_height': 40.0,
    'bore_radius': 22.45, 'island_radius': 29.3, 'groove_radius': 36.0,
    'groove_depth': 3.0, 'island_raise': 3.6,
    'rear_boss_radius': 25.5, 'rear_axis_height': 21.5,
    'rear_boss_length': 33.0, 'rear_projection': 3.7,
    'rear_bore_radius': 17.45, 'rear_bore_depth': 48.0,
    'head_x': 31.9, 'head_y': -70.6, 'head_radius': 10.0,
    'head_height': 8.7, 'socket_flats': 10.5, 'socket_depth': 4.0,
    'head_edge_radius': 0.6, 'ring_edge_break': 0.25, 'rear_mouth_break': 0.5, 'nipple_y': -17.5, 'nipple_z': 21.3,
    'nipple_hex_flats': 7.0, 'nipple_hex_length': 3.0,
    'nipple_neck_radius': 2.7, 'nipple_neck_length': 4.5,
    'nipple_tip_radius': 3.3, 'nipple_tip_length': 4.5,
}

def build(p=None):
    p = dict(PARAMS if p is None else p)
    r, rear, h = p['width']/2, p['rear_length'], p['body_height']
    rw = p['rear_width']/2
    part = (cq.Workplane('XY').moveTo(-rw,-rear).lineTo(rw,-rear)
            .lineTo(r,0).threePointArc((0,r),(-r,0)).close().extrude(h))
    boss_plane = cq.Plane(origin=(0,-rear-p['rear_projection'],p['rear_axis_height']),
                          xDir=(1,0,0), normal=(0,1,0))
    boss = cq.Workplane(boss_plane).circle(p['rear_boss_radius']).extrude(
        p['rear_boss_length']+p['rear_projection'])
    part = part.union(boss)
    groove = (cq.Workplane('XY').workplane(offset=h-p['groove_depth'])
              .circle(p['groove_radius']).circle(p['island_radius']).extrude(p['groove_depth']+1))
    part = part.cut(groove)
    if p['island_raise']:
        island = (cq.Workplane('XY').workplane(offset=h).circle(p['island_radius'])
                  .circle(p['bore_radius']).extrude(p['island_raise']))
        island = island.edges('>Z').chamfer(p['ring_edge_break'])
        part = part.union(island)
    part = part.cut(cq.Workplane('XY').workplane(offset=-40).circle(p['bore_radius']).extrude(h+90))
    rear_cut = cq.Workplane(boss_plane).circle(p['rear_bore_radius']).extrude(p['rear_bore_depth'])
    part = part.cut(rear_cut)
    mouth = cq.Solid.makeCone(p['rear_bore_radius']+p['rear_mouth_break'],
                              p['rear_bore_radius'],p['rear_mouth_break'],
                              cq.Vector(0,-rear-p['rear_projection'],p['rear_axis_height']),
                              cq.Vector(0,1,0))
    part = part.cut(mouth)
    for x in (-p['head_x'],p['head_x']):
        head = (cq.Workplane('XY').workplane(offset=h).center(x,p['head_y'])
                .circle(p['head_radius']).extrude(p['head_height']))
        head = head.edges('>Z').fillet(p['head_edge_radius'])
        socket = (cq.Workplane('XY').workplane(offset=h+p['head_height']-p['socket_depth'])
                  .center(x,p['head_y']).polygon(6,2*p['socket_flats']/math.sqrt(3))
                  .extrude(p['socket_depth']+1))
        part = part.union(head.cut(socket))
    side_x = r+(r-rw)*p['nipple_y']/rear
    side = cq.Plane(origin=(side_x-0.4,p['nipple_y'],p['nipple_z']), xDir=(0,1,0), normal=(1,0,0))
    base = cq.Workplane(side).polygon(6,2*p['nipple_hex_flats']/math.sqrt(3)).extrude(p['nipple_hex_length']+0.4)
    neck = (cq.Workplane(side).workplane(offset=p['nipple_hex_length'])
            .circle(p['nipple_neck_radius']).extrude(p['nipple_neck_length']))
    tip = (cq.Workplane(side).workplane(offset=p['nipple_hex_length']+p['nipple_neck_length'])
           .circle(p['nipple_tip_radius']).extrude(p['nipple_tip_length']))
    tip = tip.edges('>X').fillet(0.65)
    return part.union(base).union(neck).union(tip).clean()

def export(part, folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(part, str(folder/'model.step'))
    cq.exporters.export(part, str(folder/'model.stl'), tolerance=0.055, angularTolerance=0.08)

if __name__ == '__main__':
    shape = build()
    assert shape.val().isValid() and len(shape.solids().vals()) == 1
    export(shape, Path(__file__).resolve().parent)
    print('Valid solid; volume = %.5f nominal units^3' % shape.val().Volume())
