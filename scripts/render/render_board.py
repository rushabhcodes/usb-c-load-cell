"""Render the genuine tsci-exported GLB with its supplier package models."""
import argparse
import math
import sys
from pathlib import Path
import bpy
from mathutils import Vector

args=argparse.ArgumentParser()
args.add_argument('--input',required=True)
args.add_argument('--output',required=True)
args.add_argument('--view',choices=['angle','sensor','top','bottom'],default='angle')
a=args.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(Path(a.input).resolve()))
scene=bpy.context.scene
objects=[o for o in scene.objects if o.type=='MESH']
points=[o.matrix_world@Vector(c) for o in objects for c in o.bound_box]
lo=Vector(tuple(min(p[i] for p in points) for i in range(3)))
hi=Vector(tuple(max(p[i] for p in points) for i in range(3)))
center=(lo+hi)/2
size=max(hi.x-lo.x,hi.y-lo.y)
scene.render.engine='CYCLES'
scene.cycles.device='CPU'
scene.cycles.samples=32
scene.cycles.use_denoising=False
scene.render.resolution_x=1500
scene.render.resolution_y=1500
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('Studio')
scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(0.8,0.85,0.9,1)
scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.5
# All geometry comes from tsci; only lighting/camera/background are added here.
def lamp(name,offset,power):
 data=bpy.data.lights.new(name,'AREA');data.energy=power;data.shape='DISK';data.size=size*1.8
 obj=bpy.data.objects.new(name,data);scene.collection.objects.link(obj);obj.location=center+Vector(offset)*size
 obj.rotation_euler=(center-obj.location).to_track_quat('-Z','Y').to_euler()
lamp('Key',(-.8,-.7,1.8),size*size*30)
lamp('Fill',(1,0,1.3),size*size*12)
lamp('Rim',(0,1.2,.8),size*size*9)
if a.view=='angle': direction=Vector((.85,1.25,1.35))
elif a.view=='sensor': direction=Vector((-.85,-1.25,1.35))
elif a.view=='top': direction=Vector((0,-.001,1))
else: direction=Vector((0,.001,-1))
camera_data=bpy.data.cameras.new('Camera');camera=bpy.data.objects.new('Camera',camera_data);scene.collection.objects.link(camera)
camera.location=center+direction.normalized()*size*3
camera.rotation_euler=(center-camera.location).to_track_quat('-Z','Y').to_euler()
camera_data.type='ORTHO';camera_data.ortho_scale=size*1.3
camera_data.clip_start=.001;camera_data.clip_end=size*20
scene.camera=camera
scene.view_settings.view_transform='AgX'
scene.render.filepath=str(Path(a.output).resolve())
bpy.ops.render.render(write_still=True)
print('ACTUAL_BOARD_RENDER',len(objects),'meshes; bounds',list(lo),list(hi))
