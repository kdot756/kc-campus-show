"""Snow, receiver arcs, speed lines, and impact debris for the Snow Day."""

import math
import random

import bpy
from mathutils import Vector

from . import anim as A
from .props_ep09 import ribbon
from .rig import srgb
from .sets_ep12 import DOME, RADIUS
from .util import cyl, emit_mat, empty, mat, sphere


def show(root,*windows):
    if windows[0][0]>1:
        A.hide(root,1,True)
    for start,end in windows:
        A.hide(root,start,False)
        A.hide(root,end,True)


def glass_skin():
    material=mat("SnowGlobeDome · pale blue glass",srgb("62C9FF"),rough=.145)
    material.surface_render_method="BLENDED"
    material.use_transparency_overlap=False
    tree=material.node_tree
    nodes=tree.nodes
    opaque=nodes["Principled BSDF"]
    opaque.inputs["IOR"].default_value=1.10
    opaque.inputs["Transmission Weight"].default_value=.85
    opaque.inputs["Emission Color"].default_value=(*srgb("72CEFF"),1)
    opaque.inputs["Emission Strength"].default_value=.36
    clear=nodes.new("ShaderNodeBsdfTransparent")
    facing=nodes.new("ShaderNodeLayerWeight")
    facing.inputs["Blend"].default_value=.45
    rim=nodes.new("ShaderNodeValToRGB")
    rim.color_ramp.elements[0].position=.02
    rim.color_ramp.elements[0].color=(.05,.05,.05,1)
    rim.color_ramp.elements[1].position=.80
    rim.color_ramp.elements[1].color=(.74,.74,.74,1)
    mixer=nodes.new("ShaderNodeMixShader")
    tree.links.new(facing.outputs["Facing"],rim.inputs[0])
    tree.links.new(rim.outputs[0],mixer.inputs[0])
    tree.links.new(clear.outputs[0],mixer.inputs[1])
    tree.links.new(opaque.outputs[0],mixer.inputs[2])
    tree.links.new(mixer.outputs[0],nodes["Material Output"].inputs[0])
    return material


def dome(col,beats,end):
    root=empty("SnowGlobeDome",col,DOME)
    blu=emit_mat("Dome glowing ice blue rim",srgb("60CEFF"),2.7)
    white=emit_mat("Dome thin polarized highlights",srgb("ACEBFF"),1.5)
    nx,ny,nz=RADIUS
    vs=[]; fs=[]
    steps, rows = 112, 28
    for row in range(rows+1):
        altitude=(row/rows)*(math.pi/2-.002)
        for i in range(steps):
            a=i*math.tau/steps
            vs.append((nx*math.cos(a)*math.cos(altitude),ny*math.sin(a)*math.cos(altitude),nz*math.sin(altitude)))
    for row in range(rows):
        for i in range(steps):
            k=(i+1)%steps
            fs.append((row*steps+i,row*steps+k,(row+1)*steps+k,(row+1)*steps+i))
    fs.append(tuple(rows*steps+i for i in range(steps)))
    mesh=bpy.data.meshes.new("Single hemisphere glass")
    mesh.from_pydata(vs,[],fs)
    mesh.materials.append(glass_skin())
    for poly in mesh.polygons:
        poly.use_smooth=True
    ob=bpy.data.objects.new("Translucent hemisphere · 0.85 transmission",mesh)
    ob.parent=root
    col.objects.link(ob)
    ribbon(col,"Impact ring on dome base",root,
           [(nx*math.cos(i*math.tau/120),ny*math.sin(i*math.tau/120),.019) for i in range(121)],.034,blu)
    for azimuth in (-1.16,.22):
        profile=[]
        for j in range(61):
            a=azimuth+math.pi*j/60
            profile.append((nx*math.cos(a)*.998,ny*math.cos(a)*.998*(-.54 if azimuth<0 else .61),
                            nz*math.sin(a)*.998))
        # Short specular glints follow the edge without crossing the building's silhouette.
        ribbon(col,"Curved dome highlight",root,[p for j,p in enumerate(profile) if 23<=j<45 and p[2]>5],
               .018,white)
    show(root,(1,beats["rewind"]),(beats["dome_descent"],beats["dome_clear"]))
    A.key(root,"location",1,DOME,"CONSTANT")
    A.key(root,"location",beats["dome_descent"],(DOME[0],DOME[1],DOME[2]+5.1),"BEZIER")
    A.key(root,"location",beats["dome_slam"],DOME,"CONSTANT")
    root["scene_end"]=end
    return root,blu,white


OCT = ((0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5))


def flake_mesh(col,name,items,materials,parent=None):
    verts,faces=[],[]
    for pos,scale in items:
        x,y,z=pos
        dx,dy,dz=scale
        k=len(verts)
        verts += [(x+dx,y,z),(x-dx,y,z),(x,y+dy,z),(x,y-dy,z),(x,y,z+dz),(x,y,z-dz)]
        faces.extend(tuple(k+p for p in tri) for tri in OCT)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    for m in materials:
        mesh.materials.append(m)
    for i,p in enumerate(mesh.polygons):
        p.material_index=(i//len(OCT)) % len(materials)
    obj=bpy.data.objects.new(name,mesh)
    obj.parent=parent
    col.objects.link(obj)
    return obj


def storm(col,beats,lines):
    soft=emit_mat("Snow white and pale ice particles",srgb("DBEEFF"),1.10)
    blue=emit_mat("Snow sky-lit particles",srgb("B8DDF6"),1.26)
    rng=random.Random(12044)
    cold_end=beats["rewind"]
    for layer in range(3):
        root=empty("Exterior blizzard band",col,DOME)
        items=[]
        for i in range(160):
            a=rng.uniform(0,math.tau)
            radius=rng.uniform(.26,.91)
            z=rng.uniform(.15,6.7)*(1-.22*radius)
            r=min(radius,math.sqrt(max(0,1-(z/RADIUS[2])**2))*.91)
            x=r*math.cos(a)*RADIUS[0]
            y=r*math.sin(a)*RADIUS[1]
            s=rng.uniform(.007,.032)
            items.append(((x,y,z),(s*1.04,s*.85,s*1.4)))
        flake_mesh(col,"Cold rotating little faceted snow crystals",items,(soft,blue),root)
        show(root,(1,cold_end),(beats["dome_slam"],beats["dome_clear"]))
        for f,ang in ((1,.40),(cold_end,1.2),(beats["dome_slam"],.66),
                      (beats["dome_clear"],8.75+layer*.35)):
            A.key(root,"rotation_euler",f,(.012*layer,.014*layer,ang+layer*.38),"LINEAR")
    for layer in range(2):
        root=empty("Lobby snow drift",col,(0,8.1,0))
        items=[]
        for _ in range(80):
            x,y,z=rng.uniform(-4.1,4.1),rng.uniform(-2.05,2.43),rng.uniform(.69,3.34)
            s=rng.uniform(.008,.026)
            items.append(((x,y,z),(s*1.32,s*.68,s)))
        flake_mesh(col,"Lobby drifting snow granules",items,(soft,blue),root)
        show(root,(lines[6]["f0"],lines[15]["f1"]))
        for i,f in enumerate(range(lines[6]["f0"],lines[15]["f1"]+30,30)):
            A.key(root,"location",f,(math.sin(i*.6+layer)*.46,8.1+math.cos(i*.6+layer)*.31,
                                  math.sin(i*.48)*.092),"LINEAR")
    return soft,blue


def burst(col,name,frame,center,colors,seed,*,radius=1.,count=25,length=17,positions=None):
    rng=random.Random(seed)
    items=[]
    for i in range(count):
        pos=positions[i] if positions else (rng.uniform(-.13,.13),rng.uniform(-.12,.12),0.)
        s=rng.uniform(.035,.103)*min(radius,1.35)
        items.append((pos,(s*.72,s*.71,s*1.39)))
    obj=flake_mesh(col,name,items,colors)
    obj.location=center
    base=obj.shape_key_add(name="Contact")
    spread=obj.shape_key_add(name="Burst impulse")
    down=obj.shape_key_add(name="Falling")
    for i,(pos,_) in enumerate(items):
        a=rng.uniform(0,math.tau)
        travel=rng.uniform(.33,1)*radius
        v=Vector((math.cos(a)*travel,math.sin(a)*travel,rng.uniform(.24,.76)*radius))
        for j in range(6):
            n=i*6+j
            spread.data[n].co=base.data[n].co+v
            down.data[n].co=Vector(pos)+v*1.44-Vector((0,0,.29*radius))
    for key,track in ((spread,((frame,0),(frame+length//2,1),(frame+length,0))),
                      (down,((frame,0),(frame+length//2,0),(frame+length,1)))):
        for f,v in track:
            key.value=v
            key.keyframe_insert("value",frame=f)
            A.set_interp(obj.data.shape_keys,key.path_from_id("value"),f,"LINEAR")
    show(obj,(frame,frame+length))
    return obj


def arcs(col,parent,beats,first_end):
    blue=emit_mat("Electric blue arcing light",srgb("44C6FF"),3.9)
    white=emit_mat("Electric white lightning cores",srgb("E5FBFF"),3.7)
    root=empty("Receiver lightning arcs",col,parent=parent)
    rng=random.Random(128)
    for sign in (-1,1):
        for i in range(3):
            tip=.88+i*.17
            points=[(sign*.2,-.19,-.12)]
            for j in range(1,7):
                points.append((sign*(.2+tip*j/6),-.19+j*.084+rng.uniform(-.18,.09),
                               -.12+math.sin(j*.54+i)*.22+rng.uniform(-.13,.15)))
            ribbon(col,"High voltage thermal arc",root,points,.018,blue)
            ribbon(col,"Thin white core",root,points,.008,white)
    show(root,(1,first_end),(beats["launch"]+3,beats["launch"]+19),
         (beats["warning"],beats["dome_slam"]+10),(beats["receiver_hit"],beats["dome_clear"]))
    for i in range(13):
        f=beats["warning"]+i*4
        A.key(root,"rotation_euler",f,(.12*math.sin(i*1.15),0,.36*math.cos(i*.8)),"LINEAR")
    return blue,white


def streaks(col,name,subject,windows,direction,seed,*,length=.64,width=.30,count=7):
    white=emit_mat("Clean white speed-line core",srgb("F5FCFF"),1.85)
    root=empty(name,col,parent=subject)
    axis=Vector(direction).normalized()
    sideways=axis.cross(Vector((.36,.26,.89))).normalized()
    above=axis.cross(sideways).normalized()
    rng=random.Random(seed)
    for i in range(count):
        p=sideways*rng.uniform(-width,width)+above*rng.uniform(-width,width)+axis*rng.uniform(.20,.62)
        trail=rng.uniform(.5,1.1)*length
        ribbon(col,"White stylized motion trail",root,[p,p+axis*trail],rng.uniform(.005,.014),white)
    show(root,*windows)
    return root


def lobby_ice(col,beats,lines):
    first=lines[6]["f0"]
    ice=mat("Blocky lobby icicle",srgb("ADDCF0"),rough=.24,metal=.12)
    white=emit_mat("Soft icy facet glint",srgb("D9F4FA"),1.25)
    pos=(-1.14,9.77,3.33)
    icicle=empty("Ceiling trim icicle breaking",col,pos)
    cyl("Icicle long blue cut crystal",col,.011,.62,(0,0,0),ice,icicle,r2=.115,verts=5)
    cyl("Icicle highlight chip",col,.004,.43,(.042,-.062,-.028),white,icicle,r2=.027,verts=5)
    show(icicle,(first,beats["icicle_break"]+19))
    A.key(icicle,"location",first,pos,"CONSTANT")
    for i in range(19):
        f=beats["icicle_break"]+i
        t=i/30
        A.key(icicle,"location",f,(pos[0]+.16*t,pos[1]-.46*t,pos[2]-4.8*t*t),"LINEAR")
        A.key(icicle,"rotation_euler",f,(.33*t,.49*t,2.44*t),"LINEAR")
    return ice


def frost_doors(doors,beats,lines):
    mist=mat("Soft nonflickering fog on the entrance glass",srgb("CAEAFA"),rough=.73,alpha=.67)
    for hinge,_ in doors:
        pane=next(o for o in hinge.children if " glass" in o.name)
        skin=pane.copy()
        skin.data=pane.data.copy()
        skin.name="Lobby door frosting"
        skin.data.materials.clear()
        skin.data.materials.append(mist)
        skin.location.y+=.024
        hinge.users_collection[0].objects.link(skin)
        show(skin,(lines[6]["f0"],beats["dome_clear"]))
