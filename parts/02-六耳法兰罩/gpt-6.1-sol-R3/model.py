"""Editable six-lug housing reconstructed from five photographs.
Dimensions use a nominal 100-unit flange diameter; absolute scale is unmeasured.
Run: python model.py [--set neck_height=16] [--output output_directory]
Requires cadquery. The underside cavity is an explicit construction assumption.
"""
from pathlib import Path
import argparse
import cadquery as cq

PARAMETERS = dict(
    flange_radius=50.0, flange_thickness=3.3,
    body_radius=38.11576, body_straight_top=8.92887, shoulder_top=53.22628, shoulder_radius=24.43020,
    neck_radius=19.38634, neck_height=11.88434, bore_radius=14.3,
    wall=5.0, bolt_pitch_radius=42.86987, pad_radius=8.1,
    pad_flat=6.7, pad_corner=0.65, pad_edge=0.20, mouth_chamfer=0.20, pad_height=11.60809, bolt_radius=2.8,
    relief_radius=8.5,
    pad_count=6,
)

def build(overrides=None):
    p = dict(PARAMETERS)
    if overrides:
        p.update(overrides)
    fr, ft, br = p['flange_radius'], p['flange_thickness'], p['body_radius']
    st, sh = p['body_straight_top'], p['shoulder_top']
    nr, nh, ir, wall = p['neck_radius'], p['neck_height'], p['bore_radius'], p['wall']
    total = sh + nh
    # A closed meridian creates the connected shell and the annular foot.
    import math
    sr=p['shoulder_radius']
    # A quarter ellipse describes the broad, continuously rounded bell wall.
    angles=[math.pi*i/48 for i in range(1,25)]
    outer=[(sr+(br-sr)*math.cos(t), st+(sh-st)*math.sin(t)) for t in angles]
    inner_top=math.asin((sh-wall-st)/(sh-st))
    inner=[(sr+(br-sr)*math.cos(inner_top*(1-i/24))-wall,
            st+(sh-st)*math.sin(inner_top*(1-i/24))) for i in range(1,25)]
    ir_at_top=sr+(br-sr)*math.cos(inner_top)-wall
    profile=(cq.Workplane('XZ').moveTo(fr,0).lineTo(fr,ft)
             .lineTo(br,ft).lineTo(br,st).spline(outer,includeCurrent=True,
                tangents=[(0,1),(-1,0)])
             .lineTo(nr,sh).lineTo(nr,total).lineTo(ir,total)
             .lineTo(ir,sh-wall).lineTo(ir_at_top,sh-wall)
             .spline(inner,includeCurrent=True).lineTo(br-wall,0).close())
    result = profile.revolve(360, (0,0), (0,1)).val()
    pitch, pr = p['bolt_pitch_radius'], p['pad_radius']
    pad = cq.Workplane('XY').workplane(offset=ft).center(pitch,0).circle(pr).extrude(p['pad_height']).val()
    outside = cq.Workplane('XY').box(30,40,40).translate((pitch+p['pad_flat']+15,0,15)).val()
    pad = pad.cut(outside)
    # Rounded D-shaped seats reproduce the clipped outside rim in the top view.
    pad = cq.Workplane(obj=pad).edges('|Z').fillet(p['pad_corner']).val()
    pad = cq.Workplane(obj=pad).edges('>Z').fillet(p['pad_edge']).val()
    for i in range(int(p['pad_count'])):
        a = 360*i/p['pad_count']
        result = result.fuse(pad.rotate((0,0,0),(0,0,1),a))
    for i in range(int(p['pad_count'])):
        import math
        a = math.radians(360*i/p['pad_count'])
        x,y = pitch*math.cos(a), pitch*math.sin(a)
        hole = cq.Solid.makeCylinder(p['bolt_radius'], ft+p['pad_height']+2,
                                     cq.Vector(x,y,-1), cq.Vector(0,0,1))
        result = result.cut(hole)
        mouth=cq.Solid.makeCone(p['bolt_radius'],p['bolt_radius']+p['mouth_chamfer'],
                               p['mouth_chamfer'],cq.Vector(x,y,ft+p['pad_height']-p['mouth_chamfer']),
                               cq.Vector(0,0,1))
        result=result.cut(mouth)
        # Cylindrical tool clearances expose each complete mounting-seat face.
        relief=cq.Solid.makeCylinder(p['relief_radius'],total+1,
                                    cq.Vector(x,y,ft+p['pad_height']),cq.Vector(0,0,1))
        result=result.cut(relief)

    return result.clean()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--set', action='append', default=[], metavar='NAME=VALUE')
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    overrides = {}
    for item in args.set:
        name,value = item.split('=',1)
        if name not in PARAMETERS:
            parser.error('Unknown parameter: '+name)
        overrides[name] = float(value)
    solid = build(overrides)
    if not solid.isValid() or len(solid.Solids()) != 1:
        raise RuntimeError('Expected one valid connected solid')
    args.output.mkdir(parents=True, exist_ok=True)
    cq.exporters.export(solid, str(args.output/'model.step'))
    cq.exporters.export(solid, str(args.output/'model.stl'), tolerance=0.045, angularTolerance=0.08)
    box = solid.BoundingBox()
    print(dict(valid=solid.isValid(), solids=len(solid.Solids()), volume=solid.Volume(),
               bounds=[box.xmin,box.ymin,box.zmin,box.xmax,box.ymax,box.zmax]))

if __name__ == '__main__':
    main()
