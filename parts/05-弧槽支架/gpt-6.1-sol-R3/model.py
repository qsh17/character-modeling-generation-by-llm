"""Parametric curved-slot mounting bracket. Dimensions are nominal units."""
from dataclasses import dataclass, asdict
from pathlib import Path
import argparse
import json
import math
import cadquery as cq


@dataclass
class Dimensions:
    base_width: float = 46.90121
    base_depth: float = 23.65708
    base_height: float = 10.4
    web_thickness: float = 5.50367
    straight_height: float = 41.16616
    arc_center_height: float = 41.77876
    arc_radius: float = 49.03115
    arc_half_angle: float = 38.05394
    handle_half_width: float = 9.19009
    slot_half_width: float = 6.33298
    handle_depth: float = 16.59450
    boss_height: float = 41.39678
    boss_radius: float = 10.12961
    front_boss_depth: float = 6.16020
    rear_boss_depth: float = 2.87842
    shaft_radius: float = 3.3
    rib_width: float = 5.2
    mounting_x: float = 15.35
    mounting_y: float = 15.6
    mounting_radius: float = 3.1
    foot_blend: float = 2.0
    front_root_blend: float = 1.2
    rear_root_blend: float = 0.75
    stem_transition: float = 1.4
    stem_foot_blend: float = 1.5


def plane(y):
    return cq.Plane(origin=(0,y,0), xDir=(1,0,0), normal=(0,-1,0))


def capsule(d, half_width, y):
    a = math.radians(d.arc_half_angle)
    r, c, w = d.arc_radius, d.arc_center_height, half_width
    s, co = math.sin(a), math.cos(a)
    cx, cz = r*s, c+r*co
    return (cq.Workplane(plane(y)).moveTo(-(r+w)*s,c+(r+w)*co)
            .threePointArc((0,c+r+w),((r+w)*s,c+(r+w)*co))
            .threePointArc((cx+w*co,cz-w*s),((r-w)*s,c+(r-w)*co))
            .threePointArc((0,c+r-w),(-(r-w)*s,c+(r-w)*co))
            .threePointArc((-cx-w*co,cz-w*s),(-(r+w)*s,c+(r+w)*co)).close())


def web_outline(d):
    a = math.radians(d.arc_half_angle)
    s, co = math.sin(a), math.cos(a)
    r, w, c, b, h = d.arc_radius,d.handle_half_width,d.arc_center_height,d.base_width/2,d.straight_height
    cx, cz = r*s, c+r*co
    # A concave circle is tangent to the straight side and the handle end cap.
    q = b-w
    sx = (cx*cx+(cz-h)**2-q*q)/(2*(cx-q))
    side_r = sx-b
    dist = side_r+w
    tx, tz = sx+(cx-sx)*side_r/dist, h+(cz-h)*side_r/dist
    angle = math.atan2(tz-h,tx-sx)
    mid_angle = (math.pi+angle)/2
    mx,mz = sx+side_r*math.cos(mid_angle),h+side_r*math.sin(mid_angle)
    return (cq.Workplane(plane(d.web_thickness)).moveTo(-b,0).lineTo(b,0).lineTo(b,h)
            .threePointArc((mx,mz),(tx,tz))
            .threePointArc((cx+w,cz),((r+w)*s,c+(r+w)*co))
            .threePointArc((0,c+r+w),(-(r+w)*s,c+(r+w)*co))
            .threePointArc((-cx-w,cz),(-tx,tz))
            .threePointArc((-mx,mz),(-b,h)).close())


def build(d):
    web = web_outline(d).extrude(d.web_thickness)
    handle = capsule(d,d.handle_half_width,d.web_thickness).extrude(d.handle_depth)
    foot = cq.Workplane('XY').box(d.base_width,d.base_depth,d.base_height,centered=(True,False,False))
    part = web.union(handle).union(foot)
    front = cq.Workplane(plane(d.web_thickness+d.front_boss_depth)).center(0,d.boss_height).circle(d.boss_radius).extrude(d.front_boss_depth)
    rear = cq.Workplane(plane(0)).center(0,d.boss_height).circle(d.boss_radius).extrude(d.rear_boss_depth)
    stem = (cq.Workplane(plane(d.web_thickness+d.front_boss_depth))
            .moveTo(-d.rib_width/2,d.base_height).lineTo(d.rib_width/2,d.base_height)
            .lineTo(d.rib_width/2,d.boss_height).lineTo(-d.rib_width/2,d.boss_height).close().extrude(d.front_boss_depth))
    reinforcement = front.union(stem)
    junction_z=d.boss_height-math.sqrt(d.boss_radius**2-(d.rib_width/2)**2)
    junction=[]
    for e in reinforcement.val().Edges():
        p=e.Center()
        if abs(abs(p.x)-d.rib_width/2)<1e-4 and abs(p.z-junction_z)<1e-4:
            junction.append(e)
    reinforcement=reinforcement.newObject(junction).fillet(d.stem_transition)
    part = part.union(reinforcement).union(rear)
    # Blend the plate/foot corner across its two exposed spans.
    roots = []
    for e in part.val().Edges():
        p=e.Center()
        if abs(p.y-d.web_thickness)<1e-5 and abs(p.z-d.base_height)<1e-5 and e.Length()>d.base_width/4:
            roots.append(e)
    if roots:
        part = part.newObject(roots).fillet(d.foot_blend)
    front_roots=[]
    rear_roots=[]
    for e in part.val().Edges():
        bb=e.BoundingBox()
        in_boss=(bb.xmin>-d.boss_radius-.01 and bb.xmax<d.boss_radius+.01
                 and bb.zmax<d.boss_height+d.boss_radius+.01 and bb.zmax>d.base_height+2)
        if in_boss and abs(bb.ymin-d.web_thickness)<1e-5 and abs(bb.ymax-d.web_thickness)<1e-5:
            front_roots.append(e)
        if in_boss and abs(bb.ymin)<1e-5 and abs(bb.ymax)<1e-5 and e.geomType()=='CIRCLE':
            rear_roots.append(e)
    if front_roots:
        part=part.newObject(front_roots).fillet(d.front_root_blend)
    # Re-select after the preceding Boolean topology update.
    rear_roots=[e for e in part.val().Edges() if e.geomType()=='CIRCLE' and abs(e.Center().y)<1e-5
                and abs(e.Center().z-d.boss_height)<1e-5]
    if rear_roots:
        part=part.newObject(rear_roots).fillet(d.rear_root_blend)
    toe=[e for e in part.val().Edges() if abs(e.Center().y-d.web_thickness-d.front_boss_depth)<1e-5
         and abs(e.Center().z-d.base_height)<1e-5 and abs(e.Center().x)<1e-5]
    if toe:
        part=part.newObject(toe).fillet(d.stem_foot_blend)
    aperture = capsule(d,d.slot_half_width,d.web_thickness+1).extrude(d.handle_depth+2)
    shaft = cq.Workplane(plane(d.web_thickness+d.front_boss_depth+1)).center(0,d.boss_height).circle(d.shaft_radius).extrude(d.web_thickness+d.front_boss_depth+d.rear_boss_depth+2)
    holes = (cq.Workplane('XY',origin=(0,0,-1)).pushPoints([(-d.mounting_x,d.mounting_y),(d.mounting_x,d.mounting_y)])
             .circle(d.mounting_radius).extrude(d.base_height+2))
    return part.cut(aperture).cut(shaft).cut(holes).clean()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out-dir',type=Path,default=Path(__file__).resolve().parent)
    parser.add_argument('--scale',type=float,default=1.0)
    parser.add_argument('--web-thickness',type=float)
    args=parser.parse_args()
    d=Dimensions()
    if args.web_thickness is not None:
        d.web_thickness=args.web_thickness
    part=build(d)
    if args.scale!=1:
        part=part.newObject([part.val().scale(args.scale)])
    shape=part.val()
    if not shape.isValid() or len(shape.Solids())!=1:
        raise RuntimeError('The construction must be one valid connected solid.')
    args.out_dir.mkdir(parents=True,exist_ok=True)
    cq.exporters.export(part,str(args.out_dir/'model.step'))
    cq.exporters.export(part,str(args.out_dir/'model.stl'),tolerance=0.035,angularTolerance=0.08)
    bb=shape.BoundingBox()
    metadata={'dimensions':asdict(d),'scale':args.scale,'solid_count':len(shape.Solids()),'valid':shape.isValid(),
              'bounds':[bb.xmin,bb.ymin,bb.zmin,bb.xmax,bb.ymax,bb.zmax],'volume':shape.Volume()}
    (args.out_dir/'dimensions.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(metadata))


if __name__=='__main__':
    main()
