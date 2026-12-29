"""Render two original transparent gift layers. Run from the repository root with
blender -b -t 4 -P tools/gift_art.py -- static
Pass an optional resolution and sample count after the output folder for drafts.
"""
import bpy
from math import sin, cos, pi
from mathutils import Vector
import random
import sys
from pathlib import Path

args = sys.argv[sys.argv.index('--')+1:]
dest = Path(args[0]).resolve()
size = int(args[1]) if len(args)>1 else 960
samples = int(args[2]) if len(args)>2 else 84
random.seed(81)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = samples
scene.cycles.use_denoising = False
scene.cycles.max_bounces = 5
scene.render.film_transparent = True
scene.render.resolution_x = scene.render.resolution_y = size
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='WEBP'
scene.render.image_settings.color_mode='RGBA'
scene.render.image_settings.quality=96
scene.view_settings.view_transform='AgX'
scene.view_settings.look='AgX - Medium High Contrast'
scene.world = bpy.data.worlds.new('Studio')
scene.world.color=(0.48,0.34,0.37)
V=Vector

def mat(name,rgb,metal=0,rough=.36,cloth=False):
    m=bpy.data.materials.new(name)
    m.use_nodes=True
    nodes=m.node_tree.nodes
    bs=nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*rgb,1)
    bs.inputs["Metallic"].default_value=metal
    bs.inputs["Roughness"].default_value=rough
    if cloth:
        bs.inputs['Sheen Weight'].default_value=.22
        bs.inputs['Sheen Tint'].default_value=(1,.08,.16,1)
        bs.inputs['Anisotropic'].default_value=.28
    noise=nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value=180
    bump=nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value=.13
    bump.inputs['Distance'].default_value=.009 if cloth else .02
    m.node_tree.links.new(noise.outputs['Fac'],bump.inputs['Height'])
    m.node_tree.links.new(bump.outputs[0],bs.inputs['Normal'])
    return m

paper=mat('Peony paper',(1.0,.58,.51),0,.49)
inside=mat('Golden lining',(1,.47,.14),.34)
lining=inside.node_tree.nodes.get('Principled BSDF')
lining.inputs['Emission Color'].default_value=(1,.53,.13,1)
lining.inputs['Emission Strength'].default_value=1.45
gold=mat('Hot foil',(1,.52,.088),.76,.24)
silk=mat('Raspberry satin',(.62,.007,.058),.51,.247,True)
selvedge=mat('Satin piping',(.92,.055,.15),.42,.22,True)

def finish(ob,material,bevel=0):
    ob.data.materials.append(material)
    if bevel:
        mod=ob.modifiers.new('Rolled edges','BEVEL')
        mod.width=bevel
        mod.segments=5
        mod.harden_normals=True
        ob.modifiers.new('Normals','WEIGHTED_NORMAL')
    return ob

def cube(p,dims,m,b=.03):
    bpy.ops.mesh.primitive_cube_add(size=1, location=p)
    ob=bpy.context.object
    ob.dimensions=dims
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(ob,m,b)

def mesh(pts,faces,m):
    me=bpy.data.meshes.new(m.name)
    me.from_pydata(pts,[],faces)
    me.update()
    ob=bpy.data.objects.new(m.name,me)
    scene.collection.objects.link(ob)
    return finish(ob,m)

def cord(points,r,m,cyclic=False):
    cr=bpy.data.curves.new('Thread','CURVE')
    cr.dimensions='3D'
    cr.bevel_depth=r
    cr.bevel_resolution=3
    spl=cr.splines.new('POLY')
    spl.points.add(len(points)-1)
    for p,v in zip(spl.points,points):
        p.co=(*v,1)
    spl.use_cyclic_u=cyclic
    ob=bpy.data.objects.new('Thread',cr)
    scene.collection.objects.link(ob)
    return finish(ob,m)

def spline(seq,t):
    t=max(0,min(.999999,t))*(len(seq)-1)
    i=int(t)
    u=t-i
    a,b,c,d=[V(seq[max(0,min(len(seq)-1,j))]) for j in (i-1,i,i+1,i+2)]
    return b+.5*u*(c-a+u*(2*a-5*b+4*c-d+u*(3*b-a-3*c+d)))

def strip(points,widths,axis,fold=.04,notch=False):
    # Sweep a slightly cupped, pleated strip along a Catmull-Rom centerline.
    pts=[]
    sides=[[],[]]
    faces=[]
    N,M=len(points)*10,30
    for i in range(N+1):
        t=i/N
        for j in range(M+1):
            u=j*2/M-1
            s=t-(.048*(1-abs(u))*t**8 if notch else 0)
            p=spline(points,s)
            tang=(spline(points,s+.0001)-spline(points,s-.0001)).normalized()
            across=spline(axis,s)
            normal=tang.cross(across).normalized()
            across=normal.cross(tang)
            w=spline([(x,0) for x in widths],s).x
            pleat=(abs(s-.5)*2)**3*cos(u*2*pi+1)*fold*.84
            v=p+across*u*w/2+normal*(fold*(1-u*u)+pleat)
            pts.append(v)
            if j in [1,M-1]: sides[j==1].append(v)
            if i and j:
                a=len(pts)-1
                faces.append((a-M-2,a-M-1,a,a-1))
    ob=mesh(pts,faces,silk)
    for f in ob.data.polygons:f.use_smooth=True
    mod=ob.modifiers.new('Satin','SOLIDIFY')
    mod.thickness=.012
    for side in sides:cord(side,.009,selvedge)

def stars(wall,zlo,zhi,dx,dy):
    for row in range(round((zhi-zlo)/.31)):
        for col in range(9):
            x=(col-4)*.346+(.072 if row%2 else -.072)+random.uniform(-.08,.08)
            z=zlo+.145+row*.31+random.uniform(-.059,.059)
            if abs(x)<.36 or abs(x)>(dx if wall==0 else dy)-.11: continue
            radius=random.uniform(.036,.08)
            star=random.random()<.56
            points=[]
            for i in range(16):
                a=i*pi/8
                r=radius*([1,.36,.25,.36][i%4] if star else .32)
                u=x+r*cos(a)
                h=z+r*sin(a)*(1.36 if star else 1)
                points.append((u,-dy-.003,h) if wall==0 else (dx+.003,u,h))
            mesh(points,[tuple(range(16))],gold)

# Hollow box with folded corners, gold lining and satin bands.
X,Y,H=1.54,1.34,2.04
cube((0,0,.10),(2*X-.05,2*Y-.05,.18),inside)
for sign in [-1,1]:
    cube((0,sign*(Y-.054),H/2),(X*2,.108,H),paper,.026)
    cube((sign*(X-.054),0,H/2),(.108,Y*2-.177,H),paper,.026)
    cube((0,sign*(Y-.110),H/2),(X*2-.18,.015,H-.03),inside,.006)
    cube((sign*(X-.110),0,H/2),(.015,Y*2-.18,H-.03),inside,.006)
    for height in [.115,1.995]:
        cube((0,sign*Y,height),(2*X-.028,.012,.018),gold,.004)
        cube((sign*X,0,height),(.012,2*Y-.025,.018),gold,.004)
    for axis in [0,1]:
        w,y=(X,Y) if axis==0 else (Y,X)
        start=(0,sign*(y+.019),-.003)
        end=(0,sign*(y+.019),H+.006)
        strip([v if not axis else (v[1],v[0],v[2]) for v in [start,end]],
              [.49,.49],[(1,0,0) if not axis else (0,1,0)]*2,.008)
for i in [0,1]:stars(i,.17,H,X,Y)
box=set(scene.objects)
# Lid, cross wrap, bow and ribbon tails.
X,Y=1.625,1.425
Z=2.386
cube((0,0,2.136),(X*2,Y*2,.50),paper,.053)
for sign in [-1,1]:
    for h in [1.967,2.302]:
        for side in (-1, 1):
            cube((side*(X+.176)/2,sign*Y,h),(X-.224,.012,.022),gold,.006)
            cube((sign*X,side*(Y+.176)/2,h),(.012,Y-.224,.022),gold,.006)
for axis in [0,1]:
    y=(X if axis else Y)+.025
    pts=[(0,-y,1.885),(0,-y,2.195),(0,-y,2.32),(0,-y+.054,Z+.019),(0,-y+.18,Z+.022),(0,-y+.5,Z+.038),(0,0,Z+.04),(0,y-.5,Z+.038),(0,y-.18,Z+.022),(0,y-.054,Z+.019),(0,y,2.32),(0,y,2.195),(0,y,1.885)]
    strip([v if not axis else (v[1],v[0],v[2]) for v in pts],
          [.50,.50],[(1,0,0) if not axis else (0,1,0)]*2,.012)
for i in [0,1]:stars(i,2.005,2.3,X,Y)
# Tails curl down opposite edges of the lid.
strip([(-.05,-.2,2.61),(-.45,-.45,2.573),(-.76,-.86,2.496),(-.92,-1.245,2.487),(-.93,-1.50,2.377),(-.92,-1.595,2.10),(-1.03,-1.66,1.84),(-1.19,-1.78,1.73)],
      [.29,.53,.54,.56],[(1,-.55,.1),(1,-.18,.17),(1,.12,.03),(1,-.29,-.26)],.034,True)
strip([(.1,-.14,2.605),(.54,-.45,2.57),(1.12,-.60,2.52),(1.51,-.645,2.49),(1.69,-.62,2.365),(1.77,-.558,2.015),(1.95,-.47,1.80)],
      [.27,.54,.61],[(.43,1,.24),(.1,1,-.08),(-.31,1,.10)],.035,True)
for sign in [-1,1]:
    pts=[(.03,-.11,2.64),(.36,-.14,2.935),(.87,-.16,3.325),(1.266,-.06,3.395),(1.51,.08,3.082),(1.349,.075,2.758),(.958,.076,2.615),(.469,.031,2.59),(.04,0,2.69)]
    pts=[(sign*x, y+sign*x*.115, z + (-.088*x if sign==1 else 0)) for x,y,z in pts]
    strip(pts,[.29,.45,.58,.65,.69,.67,.596,.41,.26],
          [(0,1,.52),(0,1,.35),(sign*.14,1,.05),(0,1,-.32),(-sign*.17,1,-.27)],.065)
strip([(0,.15,2.485),(0,.305,2.65),(0,.189,2.868),(0,-.133,2.917),(0,-.352,2.815),(0,-.383,2.592),(0,-.245,2.489),(0,.15,2.485)],
      [.36,.43,.47,.39],[(1,.16,0),(1,-.04,.09),(1,.022,-.1)],.05)
# Gold heart on a fine doubled cord.
cordpts=[(.165,-.259,2.77),(.32,-.57,2.54),(.39,-.94,2.435),(.56,-1.306,2.433),(.602,-1.478,2.364),(.66,-1.50,2.11),(.708,-1.515,1.982)]
for off in [0,.025]:
    cord([spline(cordpts,i/90)+V((off,-off*.3,0)) for i in range(91)],.011,gold)
def heart(k,y):
    return [(.745+.0129*k*16*sin(a)**3,y,1.845+.0129*k*(13*cos(a)-5*cos(2*a)-2*cos(3*a)-cos(4*a))) for a in [i*pi/50 for i in range(100)]]
for k,y,material in [(1,-1.542,gold),(.87,-1.56,silk),(.49,-1.569,gold)]:
    ob=mesh(heart(k,y),[tuple(range(100))],material)
    mod=ob.modifiers.new('Stamp','SOLIDIFY')
    mod.thickness=.012
cord(heart(1,-1.561),.015,gold,True)
lid=set(scene.objects)-box
# Large softboxes, mostly indirect light, camera with a slight downward angle.
target=V((0,0,1.63))
def aim(ob):
    ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
def light(pos,power,width,tint):
    bpy.ops.object.light_add(type='AREA',location=pos)
    ob=bpy.context.object
    ob.data.energy=power
    ob.data.shape='DISK'
    ob.data.size=width
    ob.data.color=tint
    aim(ob)
light((-4,-4.5,7),720,4.75,(1,.92,.86))
light((4.3,-2,5.4),183,3.2,(1,.765,.75))
light((1.6,4,6.8),930,3.4,(1,.86,.72))
light((-.6,-6,2.5),74,2,(1,.97,.89))
bpy.ops.object.camera_add(location=(4,-11,5.36))
cam=bpy.context.object
aim(cam)
cam.data.type='ORTHO'
cam.data.ortho_scale=4.51
scene.camera=cam
for name,part in [('box',box),('lid',lid)]:
    for ob in box|lid:
        ob.visible_camera=ob in part
    scene.render.filepath=str(dest/f'gift-{name}.webp')
    bpy.ops.render.render(write_still=True)
