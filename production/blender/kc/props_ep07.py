"""Blocky Ember Drake and the athletic duffel it vanishes into."""

import math

import bpy

from . import props
from .util import box, cyl, emit_mat, empty, sphere
from .sets_ep04 import color


def dragon(col):
    p = {}
    root = p["root"] = empty("Drake_Root",col)
    red=color("Drake Brick","bc312b",rough=.56)
    vermilion=color("Drake Flame","df4d25",rough=.57)
    yellow=color("Drake Gold Scales","ffac43",rough=.59)
    soot=color("Drake Umber","76312e",rough=.7)
    membrane=color("Drake Wing Russet","a73834",rough=.79)
    eye=emit_mat("Drake Ember Eyes",(1,.41,.025),1.3)
    black=color("Drake Ink","180f1b",rough=.38)
    white=color("Drake Fang","f4dfb2",rough=.48)

    def part(name, size, loc, material, parent=root, checked=True, **kwargs):
        ob=box(f"Drake {name}",col,size,loc,material,parent,**kwargs)
        ob["actor"]="Drake"
        ob["audit_body"]=checked
        return ob

    part("Torso",(.79,1.07,.71),(0,.15,.71),red,bevel=.066)
    part("Chest",(.63,.45,.70),(0,-.30,.77),vermilion,bevel=.046)
    for i,z in enumerate((.53,.68,.83,.98)):
        part(f"Belly Plate {i}",(.52-.047*i,.045,.105),(0,-.545,z),yellow,
             bevel=.013,checked=False)
    for sg,side in ((-1,"R"),(1,"L")):
        part(f"Haunch {side}",(.31,.43,.48),(sg*.322,.35,.35),vermilion,bevel=.042)
        part(f"Rear Foot {side}",(.29,.43,.17),(sg*.333,.274,.091),red,bevel=.030)
        foot=empty(f"Drake Foreleg {side}",col,(sg*.349,-.36,.53),root)
        p["foot"+side]=foot
        part(f"Foreleg {side}",(.21,.24,.42),(0,0,-.18),red,foot,bevel=.031)
        part(f"Front Paw {side}",(.28,.37,.15),(0,-.073,-.448),vermilion,foot,bevel=.025)
        for j,x in enumerate((-.086,0,.086)):
            part(f"Toe {side}.{j}",(.047,.083,.049),(x,-.256,-.466),white,foot,checked=False,bevel=.009)
        wing=empty(f"Drake Wing Pivot {side}",col,(sg*.351,.197,.98),root)
        p["wing"+side]=wing
        coords=[(0,0,.0),(sg*.34,.18,.36),(sg*.59,.35,.32),(sg*.51,.53,.034),
                (sg*.36,.355,.113),(sg*.24,.382,-.052),(sg*.12,.19,.038)]
        vertices=[(x,y+dy,z) for dy in (-.028,.028) for x,y,z in coords]
        count=len(coords)
        faces=[tuple(range(count-1,-1,-1)),tuple(range(count,count*2))]
        faces.extend((i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count))
        mesh=bpy.data.meshes.new(f"Drake Wing {side}")
        mesh.from_pydata(vertices,[],faces)
        ob=bpy.data.objects.new(mesh.name,mesh)
        col.objects.link(ob)
        ob.parent=wing
        ob["actor"]="Drake"
        ob["audit_body"]=True
        mesh.materials.append(membrane)
        part(f"Wing Ridge {side}",(.064,.28,.053),(sg*.284,.135,.280),yellow,wing,rot=(.43,sg*-.88,-sg*.73),
             checked=False,bevel=.010)
    head=p["head"]=empty("Drake_Head",col,(0,-.313,1.104),root)
    part("Head",(.733,.665,.606),(0,-.11,.331),red,head,bevel=.050)
    part("Snout",(.645,.441,.262),(0,-.464,.229),vermilion,head,bevel=.043)
    jaw=p["jaw"]=empty("Drake Jaw Pivot",col,(0,-.282,.119),head)
    part("Lower Jaw",(.584,.417,.115),(0,-.223,.019),red,jaw,bevel=.026)
    part("Mouth Interior",(.51,.193,.014),(0,-.298,.079),soot,jaw,checked=False,bevel=.010)
    for sg,side in ((-1,"R"),(1,"L")):
        part(f"Brow {side}",(.225,.066,.055),(sg*.221,-.449,.492),soot,head,
             checked=False,rot=(0,-sg*.11,0),bevel=.009)
        pivot=empty(f"Drake Eye Pivot {side}",col,(sg*.207,-.456,.401),head)
        p["eye"+side]=pivot
        part(f"Eye Light {side}",(.161,.021,.128),(0,0,0),eye,pivot,checked=False,bevel=.014)
        part(f"Pupil {side}",(.064,.011,.104),(sg*.009,-.015,.003),black,pivot,checked=False,bevel=.012)
        part(f"Eye Gleam {side}",(.020,.007,.025),(-.010,-.023,.025),white,pivot,checked=False,bevel=.002)
        part(f"Nostril {side}",(.061,.060,.024),(sg*.153,-.587,.368),soot,head,checked=False,bevel=.009)
        part(f"Fang {side}",(.072,.093,.109),(sg*.236,-.541,.124),white,head,checked=False,rot=(.22,0,0),bevel=.006)
        part(f"Horn {side}",(.120,.130,.443),(sg*.257,-.047,.787),yellow,head,rot=(.38,sg*-.21,0),bevel=.019)
        part(f"Ear {side}",(.175,.113,.194),(sg*.392,.017,.508),vermilion,head,rot=(.21,sg*.50,0),bevel=.023)
    tail=p["tail"]=empty("Drake Tail Pivot",col,(0,.568,.392),root)
    for k,(length,width,z) in enumerate(((.34,.255,.008),(.30,.21,.037),(.28,.142,.069))):
        part(f"Tail {k+1}",(width,length,width),(0,length/2-.014,z),red if k<2 else yellow,
             tail,bevel=.025)
        tail=empty(f"Drake Tail Link {k+1}",col,(0,length-.030,z-.030),tail)
    part("Back Scale 1",(.14,.19,.175),(0,.430,1.09),yellow,checked=False,rot=(.2,0,0),bevel=.020)
    part("Back Scale 2",(.134,.17,.16),(0,.634,.998),vermilion,checked=False,rot=(.3,0,0),bevel=.016)
    return p


def duffel(col, location):
    bag=empty("Terry Duffel",col,location)
    charcoal=color("Duffel Canvas","292936",rough=.86)
    rim=color("Duffel Piping","982f37",rough=.72)
    red=color("Duffel Crimson Panels","bc3c44",rough=.77)
    lining=color("Duffel Lining","161829",rough=.91)
    zipper=color("Duffel Zipper Teeth","a5a5a3",metal=.46,rough=.37)
    strap_mat=color("Duffel Pull Webbing","9b3e46",rough=.83)
    top=.54
    body=empty("Duffel Body",col,(0,0,0),bag)
    shell=[box("Duffel Bottom",col,(1.56,.795,.136),(0,0,.077),charcoal,body,bevel=.067)]
    for i,x in enumerate((-.733,.733)):
        shell.append(box(f"Duffel End {i}",col,(.156,.787,.47),(x,0,.291),red,body,bevel=.072))
        box(f"Duffel End Pocket {i}",col,(.028,.427,.266),(x+(-.080 if i==0 else .080),-.015,.230),
            charcoal,body,bevel=.023)
    for i,y in enumerate((-.355,.355)):
        shell.append(box(f"Duffel Long Side {i}",col,(1.455,.137,.443),(0,y,.296),charcoal,body,bevel=.061))
        shell.append(box(f"Duffel Trim {i}",col,(1.424,.129,.037),(0,y,.511),rim,body,bevel=.014))
        for j,x in enumerate((-.47,.47)):
            box(f"Duffel Webbing {i}.{j}",col,(.062,.034,.368),(x,y*1.192,.283),strap_mat,body,bevel=.008)
    shell.append(box("Duffel Inner Lining",col,(1.353,.555,.042),(0,0,.139),lining,body,bevel=.014))
    lid=empty("Duffel Lid Hinge",col,(0,-.365,top),bag)
    shell.append(box("Duffel Top Canvas",col,(1.565,.734,.172),(0,.365,.026),charcoal,lid,bevel=.077))
    box("Duffel Top Red Edge",col,(1.455,.071,.039),(0,.034,-.002),rim,lid,bevel=.010)
    for j in range(19):
        box(f"Duffel Zip Tooth {j}",col,(.031,.027,.018),(-.645+j*.071,-.395,top-.028),zipper,body,bevel=.002)
    pull=empty("Duffel Zipper Pull",col,(.66,-.421,top+.021),bag)
    box("Duffel Slider",col,(.070,.041,.030),(0,0,0),zipper,pull,bevel=.007)
    box("Duffel Pull Tab",col,(.038,.019,.082),(0,-.027,-.023),zipper,pull,bevel=.006,rot=(-.63,0,0))
    for obj in shell:
        obj["solid"]=True
    strap=bpy.data.curves.new("Duffel Pull Strap",type="CURVE")
    strap.dimensions="3D"
    strap.bevel_depth=.024
    strap.bevel_resolution=2
    points=strap.splines.new("POLY")
    points.points.add(4)
    for j,co in enumerate(((.54,-.441,.444),(.46,-.447,.34),(.38,-.455,.27),(.3,-.460,.223),(.22,-.466,.218))):
        points.points[j].co=(*co,1)
    strap.materials.append(strap_mat)
    ob=bpy.data.objects.new("Duffel Pull Strap",strap)
    col.objects.link(ob)
    ob.parent=bag
    return dict(root=bag,body=body,lid=lid,zipper=pull,strap=strap)


def screwdriver(col,parent):
    r=empty("Mir Screwdriver",col,(0,-.067,-.065),parent)
    blue=color("Screwdriver Handle","388ca1",rough=.56)
    chrome=color("Screwdriver Steel","b9c1c0",metal=.60,rough=.32)
    cyl("Screwdriver Handle",col,.028,.112,(0,0,.024),blue,r,verts=12,bevel=.009)
    cyl("Screwdriver Shaft",col,.009,.121,(0,0,.132),chrome,r,verts=10,bevel=.003)
    r.rotation_euler.x=math.pi*.39
    return r


def cloud(col,name,parent,loc):
    root=empty(name,col,loc,parent)
    fog=color("Drake Smoke","798585",rough=.91)
    reflected=color("Drake Smoke Light","a5a7a0",rough=.88)
    for i,(x,y,z,size) in enumerate(((.0,0,.0,.092),(.10,.04,.05,.073),(-.08,.017,.038,.067),
                                     (.051,.092,.110,.052),(-.046,.081,.146,.037))):
        cloudlet=sphere(f"{name} Puff {i}",col,size,(x,y,z),fog if i%2 else reflected,root,segs=12)
        cloudlet["noclip"]=True
    return root
