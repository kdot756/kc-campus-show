"""Timed can launch, sparks and root-beer impacts for the Snack Golem."""
import math
import random

from mathutils import Vector

from .anim import hide, key, rad
from .props_ep05 import soda
from .sets_ep04 import color
from .util import box, emit_mat, empty, sphere


def projectile(scene, col, name, barrel, start, hit, target, *, load=None, bend=0.0, lift=0.65, scale=1.0):
    can = soda(col, name, (0,0,0), scale=scale)
    hide(can, 1, True)
    show = start if load is None else load
    hide(can, show, False)
    hide(can, hit, True)
    for frame in range(show, start):
        scene.frame_set(frame)
        mouth = barrel.matrix_world.translation
        depth = 0.145*(start-frame)/max(1,start-show)
        key(can,"location",frame,mouth+Vector((0,depth,0)), "LINEAR")
        key(can,"rotation_euler",frame,rad((92,-12,0)), "LINEAR")
    scene.frame_set(start)
    source = barrel.matrix_world.translation
    for frame in range(start,hit+1):
        u = (frame-start) / (hit-start)
        bump = math.sin(math.pi*u)
        location = source.lerp(Vector(target),u)+Vector((bend*bump,-0.55*bump,lift*bump))
        key(can, "location", frame, location, "LINEAR")
        key(can, "rotation_euler", frame, rad((92 + 390*u, 260*u, 145*u)), "LINEAR")
    return can


def foam(col, name, frame, location, *, reset=None, ceiling=False, side=1, seed=5):
    x,y,z = location
    rng = random.Random(seed)
    foam = color("RootBeerFoam", "f3e8cc", rough=0.42)
    soda = color("RootBeerSplash", "92543a", rough=0.57)
    droplets = empty(name, col)
    for i in range(23):
        r = rng.uniform(0.018,0.081)
        body = box(f"{name}Fizz{i}", col, (r,r,r), location, foam if i % 4 else soda, droplets, bevel=0.006)
        if ceiling:
            vx,vy,vz = rng.uniform(-1.6,1.6), rng.uniform(-1.5,1.5), rng.uniform(-2.1,-0.45)
        else:
            vx,vy,vz = side*rng.uniform(-3.5,-0.25),rng.uniform(-1.5,1.5),rng.uniform(-1.2,2.2)
        for f in range(frame,frame+25,3):
            t = (f-frame)/30
            key(body,"location",f,(x+vx*t,y+vy*t,max(0.02,z+vz*t-4.9*t*t)),"LINEAR")
            key(body,"rotation_euler",f,rad((200*t+i*21,320*t,i*14)),"LINEAR")
            size= max(0.09,1-t*((i % 5)+3)/4)
            key(body,"scale",f,(size,)*3,"LINEAR")
    hide(droplets, 1, True)
    hide(droplets, frame, False)
    hide(droplets, frame+24, True)
    if reset is not None:
        hide(droplets, reset, True)
    spill = empty(name+"StickyMark", col)
    if ceiling:
        for i in range(11):
            r = rng.uniform(0.063,0.18)
            sphere(f"{name}Stain{i}",col,1,(x+rng.uniform(-0.34,0.34),y+rng.uniform(-0.31,0.31),z-0.007-0.008*i),
                   soda,spill,scale=(r*1.41,r,0.009),segs=12)
    else:
        for i in range(9):
            r = rng.uniform(0.059,0.19)
            sphere(f"{name}Puddle{i}",col,1,(x-side*(0.15+rng.uniform(0,0.72)),y+rng.uniform(-0.37,0.37),0.025+0.007*i),
                   foam if i%3 else soda,spill,scale=(r*1.30,r,0.018),segs=10)
        for i in range(11):
            r=rng.uniform(0.021,0.084)
            attach = 0.11 if side > 0 else 0.022
            sphere(f"{name}LockerFoam{i}",col,1,(x+side*(attach-0.002*i),y+rng.uniform(-0.26,0.26),z+rng.uniform(-0.23,0.16)),
                   foam if i%3 else soda,spill,scale=(0.018,r*1.21,r*1.57),segs=10)
    hide(spill,1,True)
    hide(spill,frame+(2 if ceiling else 7),False)
    if reset is not None:
        hide(spill,reset,True)
    return spill


def sparks(col, name, frame, origin, duration=23):
    rng = random.Random(frame)
    root = empty(name, col, origin)
    bright = emit_mat("VendingSparkCore", (0.54,0.80,1.0), 3.3)
    blue = emit_mat("VendingSparkBlue", (0.11,0.34,1.0), 3.0)
    for i in range(21):
        vx,vy,vz=rng.uniform(-1.7,1.7),rng.uniform(-1.7,-0.39),rng.uniform(0.3,2.08)
        flake=box(f"{name}Arc{i}",col,(0.023,0.028,0.14 if i % 3 else 0.085),(0,0,0),
                  blue if i%3 else bright,root,bevel=0)
        for k in range(0,duration+1,3):
            t=k/30
            key(flake,"location",frame+k,(vx*t,vy*t,vz*t-3.3*t*t),"LINEAR")
            key(flake,"rotation_euler",frame+k,rad((i*12+k*5,i*23,k*7)),"LINEAR")
            q=max(0.08,1-k/duration)
            key(flake,"scale",frame+k,(q,q,0.27+0.73*q),"LINEAR")
    hide(root,1,True)
    hide(root,frame,False)
    hide(root,frame+duration,True)


def rain(col, start, finish, roof, coat):
    rng=random.Random(99)
    root=empty("RootBeerDripsAtDean",col)
    dark=color("CoatSoda", "603723", rough=0.44)
    for i in range(7):
        center=Vector(roof)+Vector((rng.uniform(-0.19,0.29),rng.uniform(-0.12,0.14),-0.025))
        landing=Vector(coat)+Vector((rng.uniform(-0.22,0.22),rng.uniform(-0.04,0.13),rng.uniform(-0.16,0.13)))
        bead=sphere(f"RootBeerDrop{i}",col,0.041,center,dark,root,scale=(0.82,0.79,1.24),segs=10)
        f0=start+i*7
        end=min(finish,f0+20)
        hide(bead,1,True)
        hide(bead,f0,False)
        hide(bead,end,True)
        for f in range(f0,end+1):
            weight=((f-f0)/max(1,end-f0))**1.7
            key(bead,"location",f,center.lerp(landing,weight),"LINEAR")
