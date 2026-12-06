"""Isolated Bottle Imp scene renderer: preserves the two reference films' engine caches."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import bpy

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'engine'))
sys.path.insert(0,str(ROOT/'tools'))
import render as base
from core import box,cylinder,empty,linear_keys
from project_checks import load_project,render_signature


def bottle(state,shot):
    owner=shot.get('bottle_owner')
    if not owner:return
    # A deliberately visible stylized prop, independent of a particular buyer.
    kind={'mert':'friend','duru':'teacher','satici':shot.get('seller_actor_kind','grandpa')}[owner]
    carrier=next((actor.root for actor in state['actors'] if actor.kind==kind),None)
    if carrier is None:return
    pos=(.75,-.45,1.18)
    root=empty('Wish bottle',pos,carrier)
    cylinder('Emerald glass body',(0,0,0),.145,.43,'#167b75',root,vertices=12,emission=.22)
    cylinder('Emerald inner light',(0,-.148,.02),.072,.28,'#7af3b1',root,vertices=10,emission=1.9)
    cylinder('Bottle shoulder',(0,0,.25),.095,.12,'#1e9c8a',root,vertices=12,emission=.3)
    cylinder('Bottle neck',(0,0,.37),.052,.18,'#178571',root,vertices=10,emission=.3)
    box('Cork',(0,0,.48),(.13,.13,.13),'#9f6b42',root,bevel=.012)
    box('Wish seal',(0,-.15,-.12),(.18,.015,.12),'#f4c95d',root,bevel=.01,emission=.5)


def story_set_details(shot):
    if shot.get('port_scene'):
        box('Port cargo crate',(-2.8,.8,.52),(1.0,.9,1.04),'#9c7048')
        box('Port crate strap',(-2.8,.32,.65),(1.05,.08,.15),'#5c4435')
        box('Port cargo crate',(2.6,1.5,.37),(1.15,1.05,.74),'#8b6846')
        box('Port crate strap',(2.6,.95,.44),(1.2,.08,.13),'#594335')
        box('Harbor mast',(3.6,2.6,3.0),(.12,.12,5.6),'#8b6d46')
        box('Harbor sail',(3.1,2.55,3.4),(.9,.06,1.8),'#e8e2c8')
    if shot.get('ruined_house'):
        for x in [-1.1,1.1]:
            for z in [1.45,3.42]:
                box('Boarded window',(x,1.42,z),(.94,.10,.20),'#624838')
                box('Boarded window',(x,1.40,z+.23),(.75,.10,.15),'#87613c')
        box('Blocked door',(0,1.40,1.1),(.98,.13,1.45),'#4f423d')
        for x,z in [(-.48,.6),(.38,1.45),(.2,2.1)]:
            box('Loose plank',(x,1.29,z),(.7,.12,.17),'#9d7350')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',required=True,type=Path)
    p.add_argument('--shots',help='Comma separated one-based shot numbers')
    p.add_argument('--samples',type=int,default=16)
    p.add_argument('--preview',action='store_true')
    p.add_argument('--scale',type=float,default=1)
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    project=load_project(args.project)
    if project.get('renderer')!='bottle_story_v1':raise ValueError('This renderer requires bottle_story_v1')
    timeline=json.loads((ROOT/'build'/project['id']/'audio'/project['language']/'timeline.json').read_text('utf8'))
    anchors=timeline['anchors'];words=timeline['words'];fps=project['fps']
    width=round(project['width']*args.scale/2)*2;height=round(project['height']*args.scale/2)*2
    wanted=set(int(x) for x in args.shots.split(',')) if args.shots else None
    for index,shot in enumerate(project['shots'],1):
        if wanted and index not in wanted:continue
        signature,start,count=render_signature(shot,project,timeline,width,height,args.samples)
        folder=ROOT/'build'/project['id']/('preview' if args.preview else 'shots')/shot['id']
        folder.mkdir(parents=True,exist_ok=True)
        metadata=folder/'render.json';target=folder/'video.mp4'
        old=json.loads(metadata.read_text('utf8')) if metadata.exists() else {}
        if not args.preview and old.get('signature')==signature and old.get('complete') and target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==old.get('video_sha256'):
            print('CACHE',shot['id'],flush=True);continue
        began=time.time()
        state=base.build(shot,project,width,height,args.samples)
        if width>height:
            state['camera'].data.lens*=.64 if shot['camera'] in ['close','forehead','medium'] else .62
        story_set_details(shot)
        bottle(state,shot)
        scene=state['scene'];scene.frame_start=1;scene.frame_end=count
        if args.preview:
            source_t=(shot['start']+shot['end'])/2
            actual_t=base.lerp_map(source_t,anchors)
            base.evaluate(state,shot,source_t-shot['start'],actual_t,words)
            scene.render.filepath=str(folder/'preview.png')
            bpy.ops.render.render(write_still=True)
            metadata.write_text(json.dumps(dict(shot=shot['id'],width=width,height=height,elapsed=time.time()-began)),'utf8')
            print('PREVIEW',shot['id'],round(time.time()-began,2),flush=True);continue
        for frame in range(1,count+1):
            actual_t=(start+frame-1)/fps
            source_t=base.lerp_map(actual_t,anchors,True)
            base.evaluate(state,shot,source_t-shot['start'],actual_t,words,frame)
        linear_keys()
        scene.render.filepath=str(folder/'frames'/'frame-')
        (folder/'frames').mkdir(exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(folder/'scene.blend'))
        reusable=old.get('signature')==signature
        metadata.write_text(json.dumps(dict(signature=signature,complete=False,frames=count,start_frame=start,width=width,height=height)),'utf8')
        for frame in range(1,count+1):
            path=folder/'frames'/f'frame-{frame:04}.png'
            if reusable and base.valid_png(path,width,height):continue
            scene.frame_set(frame);scene.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
        partial=folder/'video.partial.mp4'
        subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(fps),'-i',str(folder/'frames'/'frame-%04d.png'),'-frames:v',str(count),
                        '-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(partial)],check=True)
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(partial),'-f','null','-'],check=True)
        os.replace(partial,target)
        metadata.write_text(json.dumps(dict(signature=signature,complete=True,frames=count,start_frame=start,width=width,height=height,
                                           elapsed=time.time()-began,video_sha256=hashlib.sha256(target.read_bytes()).hexdigest())),'utf8')
        print('SHOT DONE',shot['id'],count,'frames',round(time.time()-began,2),'seconds',flush=True)


if __name__=='__main__':main()
