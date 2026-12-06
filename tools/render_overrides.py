"""Blender entry point for isolated, recipe-based corrections to completed scenes."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'engine'));sys.path.insert(0,str(ROOT/'tools'))
from core import box,key,linear_keys,aim,empty
from render import build,evaluate,lerp_map,valid_png
from project_checks import load_project,render_signature
from scene_overrides import recipes,signature
from sets import chair

def scene_details(recipe):
    for item in recipe.get('boxes',[]):box(item['name'],item['position'],item['size'],item['color'],emission=item.get('emission',0))
    for name,position in recipe.get('move',{}).items():
        obj=bpy.data.objects.get(name)
        if obj is None:raise ValueError(f'Missing scene object: {name}')
        obj.location=position
    for name,body in recipe.get('texts',{}).items():
        obj=bpy.data.objects.get(name)
        if obj is None or obj.type!='FONT':raise ValueError(f'Missing scene text: {name}')
        obj.data.body=body

def no_setup():return None
def no_pose(state,prop,t,n=None,recipe=None):pass

def sit_up_pose(state,prop,t,n=None,recipe=None):
    actor=state['actors'][0]
    progress=min(1,max(0,t/1.3));progress=progress*progress*(3-2*progress)
    actor.root.rotation_euler=(-math.pi/2,0,0)
    actor.body.rotation_euler=(progress*1.05,0,0)
    bpy.context.view_layer.update()
    for i,side in enumerate([-1,1]):
        actor.reach(i,Vector((actor.base.x+side*.49,-.12,1.0)))
        actor.brows[i].rotation_euler[1]=side*.27
    if n:actor.bake(n)

def blocking_walk_pose(state,prop,t,n=None,recipe=None):
    actor=state['actors'][0]
    actor.base.x=-.3;actor.base.y=.90
    actor.pose(t,'walk',0,defaults=recipe or {})
    actor.head.rotation_euler[2]=-.2
    if n:actor.bake(n)

def writing_setup():
    for obj in bpy.data.objects:
        if obj.name.startswith(('Plate','Toast')):obj.hide_render=True
    box('Writing paper',(0,-.73,1.312),(1.05,.66,.015),'#fff3d7')
    for i in range(6):box('Written line',(-.05,-.94+i*.077,1.323),(.76-(i%3)*.1,.011,.004),'#435761')
    pen=box('Writing pencil',(-.15,-.63,1.54),(.038,.038,.49),'#e4aa24')
    pen.rotation_euler=(-.60,-.15,0)
    box('Pencil graphite',(0,0,-.257),(.028,.028,.027),'#30353c',pen)
    return pen

def writing_pose(state,pen,t,n=None,recipe=None):
    actor=state['actors'][0]
    target=Vector((-.15+.065*math.sin(t*5),-.64+.035*math.sin(t*3),1.48))
    actor.reach(0,target)
    actor.reach(1,Vector((.38,-.56,1.40)))
    pen.location=(target.x+.04,target.y-.10,1.54)
    actor.head.rotation_euler[0]=.20
    recipe=recipe or {}
    if 'camera_position' in recipe:
        state['camera'].location=recipe['camera_position']
        state['camera'].data.lens=recipe.get('camera_lens',45)
        aim(state['camera'],recipe['camera_target'])
        if n:key(state['camera'],n)
    if n:
        for obj in [*actor.arms,*actor.elbows,actor.head,pen]:key(obj,n)

def reading_setup():
    for obj in bpy.data.objects:
        if obj.name.startswith('Newspaper'):obj.hide_render=True
    paper=empty('Reading newspaper',(0,-.55,1.56))
    paper.rotation_euler[0]=-.25
    box('Held newspaper sheet',(0,0,0),(.83,.025,.58),'#f3eedc',paper)
    for i in range(7):box('Printed newspaper line',(0,-.018,-.22+i*.07),(.70-(i%3)*.04,.008,.012),'#87938c',paper)
    return paper

def reading_pose(state,paper,t,n=None,recipe=None):
    actor=state['actors'][0]
    for i,side in enumerate([-1,1]):actor.reach(i,Vector((side*.39,-.58,1.38)))
    actor.head.rotation_euler[0]=.15
    if n:
        for obj in [*actor.arms,*actor.elbows,actor.head]:key(obj,n)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--project',type=Path,required=True);p.add_argument('--shots');p.add_argument('--samples',type=int,default=96);p.add_argument('--scale',type=float,default=1);p.add_argument('--preview',action='store_true');args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    project=load_project(args.project);rules=recipes(args.project)
    width=round(project['width']*args.scale/2)*2;height=round(project['height']*args.scale/2)*2
    timeline=json.loads((ROOT/'build'/project['id']/'audio'/project['language']/'timeline.json').read_text('utf8'))
    wanted=set(int(x) for x in args.shots.split(',')) if args.shots else None
    for index,shot in enumerate(project['shots']):
        if shot['id'] not in rules or (wanted and index+1 not in wanted):continue
        recipe=rules[shot['id']]
        implementations={'writing_table':(writing_setup,writing_pose),'reading_table':(reading_setup,reading_pose),'scene_details':(no_setup,no_pose),
                         'sit_up':(no_setup,sit_up_pose),'blocking_walk':(no_setup,blocking_walk_pose)}
        if recipe['type'] not in implementations:raise ValueError('Unknown correction recipe')
        setup,pose=implementations[recipe['type']]
        base_sig,start,count=render_signature(shot,project,timeline,width,height,args.samples)
        sig=signature(base_sig,recipe);folder=ROOT/'build'/project['id']/'overrides'/shot['id'];folder.mkdir(parents=True,exist_ok=True)
        target=folder/'video.mp4';meta=folder/'render.json';old=json.loads(meta.read_text('utf8')) if meta.exists() else {}
        if not args.preview and old.get('complete') and old.get('signature')==sig and target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==old.get('video_sha256'):
            print('OVERRIDE CACHE',shot['id'],flush=True);continue
        state=build(shot,project,width,height,args.samples);prop=setup();scene=state['scene']
        scene_details(recipe)
        if recipe['type'] in ['reading_table','writing_table']:chair(0,.04)
        if args.preview:
            t=(shot['end']-shot['start'])/2
            evaluate(state,shot,t,lerp_map(shot['start']+t,timeline['anchors']),timeline['words'])
            pose(state,prop,t,recipe=recipe);scene.render.filepath=str(folder/'preview.png');bpy.ops.render.render(write_still=True);continue
        began=time.time()
        for n in range(1,count+1):
            global_t=(start+n-1)/project['fps'];t=lerp_map(global_t,timeline['anchors'],True)-shot['start']
            evaluate(state,shot,t,global_t,timeline['words'],n);pose(state,prop,t,n,recipe)
        linear_keys();scene.frame_start=1;scene.frame_end=count
        bpy.ops.wm.save_as_mainfile(filepath=str(folder/'scene.blend'))
        frames=folder/'frames';frames.mkdir(exist_ok=True)
        reusable=old.get('signature')==sig
        meta.write_text(json.dumps(dict(signature=sig,complete=False)),'utf8')
        for n in range(1,count+1):
            path=frames/f'frame-{n:04}.png'
            if reusable and valid_png(path,width,height):continue
            scene.frame_set(n);scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
        partial=folder/'video.partial.mp4'
        subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(project['fps']),'-i',str(frames/'frame-%04d.png'),'-frames:v',str(count),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(partial)],check=True)
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(partial),'-f','null','-'],check=True);os.replace(partial,target)
        meta.write_text(json.dumps(dict(signature=sig,base_signature=base_sig,complete=True,frames=count,width=width,height=height,start_frame=start,video_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),recipe=recipe,elapsed=time.time()-began),indent=2),'utf8')
        print('OVERRIDE DONE',shot['id'],flush=True)

if __name__=='__main__':main()
