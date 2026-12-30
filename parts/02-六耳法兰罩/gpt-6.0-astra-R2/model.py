"""Parametric six-boss housing; dimensions use a nominal 100-unit flange.

Requires CadQuery 2.6. Run this file to rebuild model.step and model.stl
beside it. Underside cavity and wall thickness are editable assumptions.
"""
from pathlib import Path
import math
import cadquery as cq

PARAMS = {
    "flange_radius": 50.0,
    "flange_thickness": 3.5,
    "body_radius": 38.25,
    "shoulder_start": 5.0,
    "shoulder_top": 52.95,
    "shoulder_radius": 27.3,
    "shoulder_apex_radius": 25.0,
    "neck_radius": 19.35,
    "neck_height": 11.7,
    "bore_radius": 14.25,
    "wall": 4.0,
    "bolt_circle_radius": 42.65,
    "boss_radius": 9.0,
    "boss_radial_ratio": 0.88,
    "boss_height": 10.8,
    "boss_corner_radius": 3.8,
    "bolt_hole_radius": 2.85,
    "rib_height": 25.0,
    "rib_reach": 1.3,
    "rib_half_width": 6.0,
}


def build(parameters=None):
    p = dict(PARAMS)
    if parameters:
        p.update(parameters)
    rf, tf, rb = p['flange_radius'], p['flange_thickness'], p['body_radius']
    zs, zt, rt = p['shoulder_start'], p['shoulder_top'], p['shoulder_radius']
    rn, hn, ri, wall = p['neck_radius'], p['neck_height'], p['bore_radius'], p['wall']
    # The crown has a distinct rim; the shoulder is a truncated elliptical meridian.
    apex=p['shoulder_apex_radius']
    end_angle=math.acos((rt-apex)/(rb-apex))
    rise=(zt-zs)/math.sin(end_angle)
    arc=[(apex+(rb-apex)*math.cos(end_angle*i/24),zs+rise*math.sin(end_angle*i/24))
         for i in range(1,25)]
    outer = (cq.Workplane('XZ').moveTo(0,0).lineTo(rf,0).lineTo(rf,tf)
             .lineTo(rb,tf).lineTo(rb,zs).spline(arc,includeCurrent=True)
             .lineTo(rn,zt).lineTo(rn,zt+hn).lineTo(0,zt+hn).close()
             .revolve(360,(0,0),(0,1)))
    rbi, rti = rb-wall, rt-wall
    inner_arc=[(apex-wall+(rbi-(apex-wall))*math.cos(end_angle*i/24),
                zs+(zt-wall-zs)*math.sin(end_angle*i/24)/math.sin(end_angle))
               for i in range(1,25)]
    cavity = (cq.Workplane('XZ').moveTo(0,-1).lineTo(rbi,-1).lineTo(rbi,zs)
              .spline(inner_arc,includeCurrent=True).lineTo(ri,zt-wall)
              .lineTo(ri,zt+hn+1).lineTo(0,zt+hn+1).close()
              .revolve(360,(0,0),(0,1)))
    body = outer.cut(cavity)
    rc, br, bh = p['bolt_circle_radius'], p['boss_radius'], p['boss_height']
    vertices = [(rc+p['boss_radial_ratio']*br*math.cos(math.radians(a)),br*math.sin(math.radians(a)))
                for a in [30,90,150,210,270,330]]
    boss = cq.Workplane('XY').workplane(offset=tf).polyline(vertices).close().extrude(bh)
    boss = boss.edges('|Z').fillet(p['boss_corner_radius'])
    zb = tf+bh
    # Follow the shell meridian so that each buttress terminates on the wall.
    def wall_radius(z):
        t=max(0.0,min(0.999999,(z-zs)/rise))
        return apex+(rb-apex)*math.sqrt(1-t*t)
    stations=[]
    for t in [0.0,0.2,0.45,0.7,0.9,1.0]:
        z=zb-2+(p['rib_height']+2)*t
        center=wall_radius(z)-2.0
        reach=p['rib_reach']*(1-t)**1.3+0.015
        width=max(0.45,p['rib_half_width']*(1-t)**0.4)
        stations.append((z,center,2.0+reach,width))
    wires=[]
    for z,center,radial,tangential in stations:
        wires.append(cq.Workplane('XY').workplane(offset=z).center(center,0)
                     .ellipse(radial,tangential).val())
    rib=cq.Workplane('XY').newObject([cq.Solid.makeLoft(wires)])
    for i in range(6):
        angle=60*i
        body=body.union(boss.rotate((0,0,0),(0,0,1),angle))
        body=body.union(rib.rotate((0,0,0),(0,0,1),angle))
    holes=[(rc*math.cos(i*math.pi/3),rc*math.sin(i*math.pi/3)) for i in range(6)]
    cutters=(cq.Workplane('XY').workplane(offset=-1).pushPoints(holes)
             .circle(p['bolt_hole_radius']).extrude(zt+hn+2))
    return body.cut(cutters).clean()


def export(destination=None, parameters=None):
    destination=Path(destination) if destination else Path(__file__).resolve().parent
    destination.mkdir(parents=True,exist_ok=True)
    part=build(parameters)
    shape=part.val()
    assert shape.isValid() and len(part.solids().vals())==1
    cq.exporters.export(part,str(destination/'model.step'))
    cq.exporters.export(part,str(destination/'model.stl'),tolerance=0.035,angularTolerance=0.07)
    print({'valid':shape.isValid(),'solids':len(part.solids().vals()),'volume':shape.Volume()})
    return part


if __name__=='__main__':
    export()
