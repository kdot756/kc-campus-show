"""Synthetic 12/13-frame arms-out fixture; does not open or save an episode."""
import json,math,sys
from pathlib import Path
import bpy
from mathutils import Vector
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import qa_v21 as q
for o in list(bpy.data.objects):bpy.data.objects.remove(o,do_unlink=True)
s=bpy.context.scene;s.frame_start=1;s.frame_end=13
s.render.resolution_x=1080;s.render.resolution_y=1920
def empty(name,parent=None,loc=(0,0,0)):
    o=bpy.data.objects.new(name,None);s.collection.objects.link(o);o.parent=parent;o.location=loc;return o
r=empty('Tester_Root');r['actor']='Tester';t=empty('Tester_Torso',r,(0,0,.6));h=empty('Tester_Head',t,(0,0,.7))
for side,x in [('R',-.5),('L',.5)]:
    arm=empty('Tester_Arm'+side,t,(x,0,.5));arm.rotation_euler.x=math.radians(-60)
bpy.ops.mesh.primitive_cube_add(size=.2);cube=bpy.context.object;cube.parent=r;cube['actor']='Tester'
data=bpy.data.cameras.new('Fixture');cam=bpy.data.objects.new('Fixture',data);s.collection.objects.link(cam);cam.location=(0,-5,.6)
cam.rotation_euler=(Vector((0,0,.6))-cam.location).to_track_quat('-Z','Y').to_euler();s.camera=cam
m=s.timeline_markers.new('fixture',frame=1);m.camera=cam
q.plan=lambda scene:dict(lines=[dict(id='L01',speaker='Tester',vo=False,f0=1,f1=14)])
rows,issues=q.idle(s)
assert any(x['kind']=='arms_out' and x['length']==13 for x in rows['runs']),rows
s.frame_end=12;assert not q.idle(s)[1]
s.frame_end=13;s.timeline_markers.new('ARMS_UP_CHEER',frame=1);s['qa_v21']=json.dumps(dict(exception_windows=[dict(name='ARMS_UP_CHEER',f0=1,f1=14)]));assert not q.idle(s)[1]
# Font projection catches a small label and accepts large cap geometry.
font=bpy.data.curves.new('Cap fixture','FONT');font.body='H';label=bpy.data.objects.new('Cap fixture',font);s.collection.objects.link(label)
label.location=(0,0,.6);label.rotation_euler.x=math.pi/2;font.size=.06;bpy.context.view_layer.update()
small=q.bounds_pixels(s,label,cam);font.size=.4;bpy.context.view_layer.update();large=q.bounds_pixels(s,label,cam)
assert small['y1']-small['y0']<86<large['y1']-large['y0'],(small,large)
# Dressing counts physical objects with distinct IDs, and fails missing extras.
s['shots']='[]';s['qa_v21']=json.dumps(dict(sets=[dict(id='room',kind='interior')]))
assert q.dressing(s)[1]
for i in range(10):
    o=cube.copy();o.data=cube.data.copy();s.collection.objects.link(o)
    o['qa_set']='room';o['qa_role']='dressing' if i<8 else 'wall_detail';o['qa_prop_id']=str(i)
wall=cube.copy();wall.data=cube.data.copy();s.collection.objects.link(wall);wall['qa_set']='room';wall['qa_role']='wall_surface'
mat=bpy.data.materials.new('Colored wall');mat.diffuse_color=(.05,.3,.7,1);mat.use_nodes=True
mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.05,.3,.7,1)
wall.data.materials.clear();wall.data.materials.append(mat)
assert not q.dressing(s)[1],q.dressing(s)
s['qa_v21']=json.dumps(dict(sets=[dict(id='room',kind='common_room')]))
s['shots']=json.dumps([dict(f0=1,f1=14,camera=cam.name,set_id='room',subject='Tester')])
assert any('extra outfits' in issue for issue in q.dressing(s)[1])
out=HERE/'renders/calibration/fixture-tests.txt';out.write_text('13-frame arms-out FAIL; 12-frame boundary PASS; explicit ARMS_UP window PASS\nSmall/large projected glyph threshold PASS\nMissing/complete interior dressing counts PASS\nMissing common-room extras FAIL as expected\nPASS\n')
print('PASS')
