"""Blender entry point: build, preview and resume individual reference shots."""
import argparse
import bisect
import hashlib
import json
import math
import os
import subprocess
import sys
import time
import struct
import zlib
from pathlib import Path

import bpy
from mathutils import Vector

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(HERE))
from core import reset, setup_scene, empty, box, text, aim, key, linear_keys
from actors import Actor, ShadowActor, remote
from sets import build_set, chair


def lerp_map(t,anchors,reverse=False):
    a=[p[1 if reverse else 0] for p in anchors]
    b=[p[0 if reverse else 1] for p in anchors]
    index=min(len(a)-2,max(0,bisect.bisect_right(a,t)-1))
    ratio=(t-a[index])/max(1e-8,a[index+1]-a[index])
    return b[index]+ratio*(b[index+1]-b[index])


def lip_at(t,words):
    if not words:return max(0,math.sin(t*12))*.45
    index=bisect.bisect_right([w['start'] for w in words],t)-1
    if index<0:return 0
    w=words[index]
    if t>w['end']:return 0
    letters=[c for c in w['word'].lower() if c.isalpha()]
    if not letters:return 0
    phase=(t-w['start'])/max(.05,w['end']-w['start'])
    c=letters[min(len(letters)-1,int(phase*len(letters)))]
    if c in 'mbp':return .02
    if c in 'aeä':return .88
    if c in 'oöuü':return .64
    if c in 'iıe':return .45
    return .25


def valid_png(path,width,height):
    try:
        with path.open('rb') as f:
            if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
            while True:
                header=f.read(8)
                if len(header)!=8:return False
                length,kind=struct.unpack('>I4s',header)
                data=f.read(length);crc=f.read(4)
                if len(data)!=length or len(crc)!=4:return False
                if zlib.crc32(kind+data)&0xffffffff!=struct.unpack('>I',crc)[0]:return False
                if kind==b'IHDR' and struct.unpack('>II',data[:8])!=(width,height):return False
                if kind==b'IEND':return True
    except OSError:return False


def camera_for(shot,actors):
    c=shot['camera'];kind=shot['actors'][0]['kind'] if shot['actors'] else 'none'
    p=actors[0].p['scale'] if actors else 1
    x=actors[0].base.x if actors else 0
    y=actors[0].base.y if actors else 0
    height=(2.12 if actors and actors[0].seated else 2.55)*p
    lens=48;target=Vector((x,y,1.65*p));position=Vector((x,y-3.3,2.05*p))
    if c=='close':lens=58;target=Vector((x,y-.06,height-.02));position=Vector((x+.05,y-1.95,height+.06))
    elif c=='forehead':lens=66;target=Vector((x,y,height+.24));position=Vector((x,y-1.5,height+.28))
    elif c=='medium':lens=49;target=Vector((x,y,1.85*p));position=Vector((x+.12,y-3.15,2.17*p))
    elif c=='wide':lens=44;target=Vector((0,.15,1.45));position=Vector((.4,-4.2,2.5))
    elif c=='two':lens=53;target=Vector((0,.0,1.78));position=Vector((.15,-3.9,2.25))
    elif c=='group':lens=52;target=Vector((0,.05,1.85));position=Vector((.1,-4.3,2.4))
    elif c=='side':lens=48;target=Vector((0,0,1.6));position=Vector((2.8,-3.5,2.4))
    elif c=='food':lens=55;target=Vector((0,-.6,1.28));position=Vector((.4,-2.8,3.0))
    elif c=='mirror':lens=46;target=Vector((0,3.0,2.16));position=Vector((-.25,-.7,2.7))
    elif c=='mirror_detail':lens=42;target=Vector((0,2.55,1.9));position=Vector((-.5,-1.3,2.2))
    elif c=='crawl':lens=40;target=Vector((.1,-.1,.9));position=Vector((2.7,-3.0,1.1))
    elif c=='run':lens=40;target=Vector((.7,0,1.5));position=Vector((.7,-4.4,2.2))
    elif c=='house':lens=36;target=Vector((0,2.5,2.4));position=Vector((.5,-7.4,3.5))
    elif c=='aerial':lens=37;target=Vector((0,3,1.0));position=Vector((6,-9,12))
    elif c=='tv':lens=52;target=Vector((-2.6,2.1,1.7));position=Vector((-2.7,-.65,2.0))
    elif c=='note':lens=50;target=Vector((0,-.65,1.9));position=Vector((0,-2.65,2.0))
    elif c=='hands':lens=53;target=Vector((0,-.37,1.55));position=Vector((.45,-2.65,2.35))
    elif c in ['bed','bed_close']:
        lens=40 if c=='bed' else 55
        target=Vector((0,.3,1.02)) if c=='bed' else Vector((0,1.10,.9))
        position=Vector((2.2,-2.7,3.55)) if c=='bed' else Vector((.6,-.5,3.2))
    elif c=='window':lens=46;target=Vector((1.7,2.9,2.2));position=Vector((.7,-.2,2.3))
    elif c in ['door','door_close']:
        lens=46 if c=='door' else 55
        target=Vector((1.45,2.9,1.9));position=Vector((1.35,-1.7 if c=='door' else .2,2.12))
    elif c=='clock':
        xyz=(1.4,1.22,3.77) if shot['place']=='clocktown' else ((-2.6,2.94,2.83) if shot['place']=='bedroom' else (-.3,2.97,2.9))
        target=Vector(xyz);position=target+Vector((0,-1.7,.03));lens=55
    elif c=='stairs':lens=39;target=Vector((-.45,0,1.8));position=Vector((2,-4.8,2.7))
    elif c in ['monster','monster_close']:
        lens=45 if c=='monster' else 53
        target=Vector((0,0,2.0 if c=='monster' else 3.0))
        position=Vector((.4,-5.8 if c=='monster' else -3,1.5 if c=='monster' else 2))
    if shot['action']=='lock':
        lens=45;target=Vector((1.1,2.3,1.8));position=Vector((3.4,-1.0,2.4))
    data=bpy.data.cameras.new('Camera')
    data.lens=lens;data.sensor_width=36;data.sensor_fit='HORIZONTAL'
    data.clip_start=.05;data.clip_end=150
    cam=bpy.data.objects.new('Camera',data);bpy.context.collection.objects.link(cam)
    cam.location=position;aim(cam,target);bpy.context.scene.camera=cam
    return cam,position,target


def overlays(camera,shot):
    # Camera-parented 3D text keeps story-critical dialogue legible across formats.
    distance=.3;width=distance*36/camera.data.lens
    top=width*bpy.context.scene.render.resolution_y/bpy.context.scene.render.resolution_x*.40
    if shot.get('bubble'):
        body=shot['bubble']
        size=min(width*.057,width*.84/max(1,len(body))/.56)
        if len(body)>26:
            split=body.rfind(' ',0,len(body)//2+5)
            body=body[:split]+'\n'+body[split+1:];size=width*.051
        box('Speech card',(0,top,-distance-.001),(width*.91,size*(2.8 if '\n' in body else 1.9),.001),'#fff5dd',camera,bevel=.001,emission=.7)
        text('Spoken words',body,(0,top,-distance+.001),size,'#20272d',camera,rotation=(0,0,0))
    if shot.get('label'):
        y=top-(width*.28 if shot.get('bubble') else 0)
        body=shot['label'];size=min(width*.10,width*.80/max(1,len(body))/.55)
        text('Story label',body,(0,y,-distance+.002),size,'#e94437',camera,rotation=(0,0,0))


def build(shot,project,width,height,samples):
    reset();scene=setup_scene(width,height,project['fps'],shot.get('night',False),samples,shot['place'] not in ['town','clocktown','exterior','yard'])
    build_set(shot['place'],shot)
    specs=[dict(a) for a in shot['actors'] if a['kind']!='none']
    if shot['camera']=='mirror':
        first=specs[0]
        first.update(x=-.95,y=1.2,heading=math.pi)
        reflected=dict(first,x=.15,y=4.0,heading=0,lines=shot.get('reflection_lines',shot.get('lines',0)))
        specs.append(reflected)
        if shot.get('extra_boy'):specs.append(dict(kind='boy',x=.95,y=1.15,heading=math.pi))
    if shot['camera']=='stairs' and specs:specs[0]['x']=-1.45
    if shot['camera']=='crawl' and specs:specs[0]['x']=-.65
    if shot['action']=='lock' and specs:specs[0].update(x=1.0,y=1.85,heading=math.pi)
    if shot.get('crowd'):
        specs += [dict(kind='teacher',x=-1.7,y=1.4,mute=True),dict(kind='friend',x=1.7,y=1.4,mute=True)]
    if shot['place']=='bedroom' and shot['camera'] in ['bed','bed_close']:
        for spec in specs:
            if spec['kind']=='pajamas':spec['lying']=True
    actors=[]
    for i,spec in enumerate(specs):
        defaults=dict(shot)
        if i>0:defaults['action']='still'
        actors.append((ShadowActor if spec['kind']=='shadow' else Actor)(spec,defaults))
    camera,position,target=camera_for(shot,actors)
    overlays(camera,shot)
    particles=[]
    if shot.get('particles'):
        for i in range(18):
            x=(i*1.21)%4-2;y=.8+(i*.72)%2;z=.9+(i*.38)%2.8
            ob=box('Voice particle',(x,y,z),(.055,.055,.055),'#f4d185' if shot.get('night') else '#b5ebd0',emission=2.5)
            particles.append((ob,Vector(ob.location),i))
    effects=[]
    if shot.get('scan') and actors:
        ob=box('Barcode scan',(0,-.50,.43),(1.1,.012,.014),'#ff3434',actors[0].head,emission=3)
        effects.append(('scan',ob,0))
    if shot['action']=='rub' and actors:
        for i in range(12):
            x=(-1 if i%2 else 1)*(.37+.10*((i*3)%4))
            z=-.47+(i%6)*.17
            radius=.020+(i%3)*.008
            vertices=[];faces=[]
            for n in range(20):
                angle=n*math.tau/20
                for r in [radius,radius*.74]:vertices.append((r*math.cos(angle),0,r*math.sin(angle)))
            for n in range(20):faces.append((2*n,2*n+1,2*((n+1)%20)+1,2*((n+1)%20)))
            mesh=bpy.data.meshes.new('Soap ring');mesh.from_pydata(vertices,[],faces)
            from core import material
            mesh.materials.append(material('#fff6e8',.5))
            ob=bpy.data.objects.new('Soap bubble',mesh);bpy.context.collection.objects.link(ob)
            ob.parent=actors[0].head;ob.location=(x,-.55,z)
            effects.append(('bubble',ob,z))
    shared=None
    if shot['action'] in ['give_remote','press_remote','silence','hold_hand'] and len(actors)>1:
        for actor in actors:
            if actor.remote:
                for child in actor.remote.children_recursive:child.hide_render=True
        shared=remote(None,(0,-.37,1.62))
        shared.scale=(1.7,)*3
    if shot['action']=='give_note':
        shared=empty('Shared note',(0,-.35,1.42))
        box('Held paper',(0,0,0),(.55,.025,.38),'#fff2d7',shared)
        text('Note text','12 olmadan uyu',(0,-.02,0),.052,'#365878',shared)
    return dict(scene=scene,actors=actors,camera=camera,cam_position=position,cam_target=target,particles=particles,shared=shared,effects=effects)


def evaluate(state,shot,local_t,global_t,words,frame=None):
    actors=state['actors'];action=shot['action']
    talk=lip_at(global_t,words)
    for i,actor in enumerate(actors):
        current=action
        if i>0 and shot['camera']!='mirror' and action not in ['hug','give_remote','give_note','press_remote','hold_hand','silence','cheer']:
            current='still'
        amplitude=talk if i==0 or shot['camera']=='mirror' else talk*.15
        if current in ['still','walk','run','crawl','descend','read','write','inspect_remote']:amplitude=0
        actor.pose(local_t,current,amplitude,phase=i*.6,defaults=shot,partner=i>0)
    bpy.context.view_layer.update()
    if action=='crawl' and actors:
        main=actors[0]
        for i,side in enumerate([-1,1]):main.reach(i,Vector((main.root.location.x+.7,main.base.y+side*.30,.15)))
    if action=='lock' and actors:actors[0].reach(0,Vector((1.0,2.72,1.15)))
    if len(actors)>1 and action in ['give_remote','give_note','press_remote','hold_hand','silence']:
        # Shared world-space contact prevents hands and the important prop separating.
        target=Vector((0,-.37,1.46 if action!='hold_hand' else 1.2))
        progress=min(1,max(0,local_t/max(.2,(shot['end']-shot['start'])*.7)))
        progress=progress*progress*(3-2*progress)
        shift=.45*(1-progress) if action=='give_remote' else 0
        actors[0].reach(1,target+Vector((-.16,0,0)))
        actors[1].reach(0,target+Vector((.16+shift,0,.18 if action=='press_remote' else 0)))
        if state['shared']:
            state['shared'].location=target+Vector((shift,0,.16))
    if action=='hug' and len(actors)>1:
        for i in [0,1]:
            actors[0].reach(i,Vector(((-1 if i==0 else 1)*.42,-.28,1.35)))
    camera=state['camera'];p=state['cam_position'].copy();target=state['cam_target'].copy()
    fraction=min(1,local_t/max(.1,shot['end']-shot['start']))
    # Small deliberate push-in; track actual travel instead of substituting camera motion for gait.
    if action in ['walk','run','descend','crawl'] and actors:
        move=actors[0].root.location.x-actors[0].base.x
        p.x+=move*.6;target.x+=move*.8
    if shot['camera'] in ['close','medium','house','monster']:
        p+=(target-p)*(.035*fraction)
    camera.location=p;aim(camera,target)
    for ob,base,i in state['particles']:
        ob.location=base+Vector((.1*math.sin(local_t+i),0,(local_t*.35+i*.1)%1))
        if frame:key(ob,frame)
    for kind,ob,base in state['effects']:
        ob.location.z=.42+.09*math.sin(local_t*3) if kind=='scan' else base+.035*math.sin(local_t*2+base)
        if frame:key(ob,frame)
    if frame:
        for actor in actors:actor.bake(frame)
        key(camera,frame)
        if state['shared']:key(state['shared'],frame)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project',type=Path,required=True)
    p.add_argument('--preview',action='store_true')
    p.add_argument('--shots',help='Comma separated shot numbers, e.g. 1,4,12')
    p.add_argument('--scale',type=float,default=1.)
    p.add_argument('--samples',type=int,default=24)
    p.add_argument('--frames',type=int,help='Limited animation benchmark; kept separate from final shots')
    p.add_argument('--force',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    project=json.loads(args.project.read_text('utf8'))
    output=ROOT/'build'/project['id']
    audio=output/'audio'/project['language']/'timeline.json'
    timeline=json.loads(audio.read_text('utf8')) if audio.exists() else dict(duration=project['duration'],anchors=[[0,0],[project['duration'],project['duration']]],words=[])
    anchors=timeline['anchors'];words=timeline['words']
    wanted=set(int(x) for x in args.shots.split(',')) if args.shots else None
    width=round(project['width']*args.scale/2)*2;height=round(project['height']*args.scale/2)*2
    engine_hash=hashlib.sha256(b''.join(p.read_bytes() for p in sorted(HERE.glob('*.py')))).hexdigest()
    for index,shot in enumerate(project['shots']):
        if wanted and index+1 not in wanted:continue
        start=round(lerp_map(shot['start'],anchors)*project['fps'])
        end=round(lerp_map(shot['end'],anchors)*project['fps'])
        count=end-start
        relative_words=[dict(word=w['word'],start=round(w['start']-start/project['fps'],5),end=round(w['end']-start/project['fps'],5)) for w in words if w['end']>=start/project['fps'] and w['start']<=end/project['fps']]
        signature=hashlib.sha256(json.dumps(dict(shot=shot,frames=count,width=width,height=height,samples=args.samples,engine=engine_hash,voice=relative_words),sort_keys=True).encode()).hexdigest()
        folder=output/('preview' if args.preview else 'benchmark' if args.frames else 'shots')/shot['id']
        folder.mkdir(parents=True,exist_ok=True)
        metadata=folder/'render.json'
        old=json.loads(metadata.read_text('utf8')) if metadata.exists() else {}
        target=folder/'video.mp4'
        if not args.preview and not args.frames and not args.force and old.get('signature')==signature and old.get('complete') and target.exists() and hashlib.sha256(target.read_bytes()).hexdigest()==old.get('video_sha256'):
            old['start_frame']=start
            metadata.write_text(json.dumps(old,indent=2),'utf8')
            print('CACHE',shot['id'],flush=True);continue
        began=time.time()
        state=build(shot,project,width,height,args.samples)
        scene=state['scene'];scene.frame_start=1;scene.frame_end=count
        if args.preview:
            local_t=(shot['end']-shot['start'])*.5
            evaluate(state,shot,local_t,lerp_map(shot['start']+local_t,anchors),words)
            scene.render.filepath=str(folder/'preview.png')
            bpy.ops.render.render(write_still=True)
            metadata.write_text(json.dumps(dict(shot=shot['id'],source_time=shot['start']+local_t,elapsed=time.time()-began,width=width,height=height),indent=2),'utf8')
            print('PREVIEW',shot['id'],round(time.time()-began,2),flush=True)
            continue
        frames=count if not args.frames else min(count,args.frames)
        for n in range(1,frames+1):
            global_t=(start+n-1)/project['fps']
            local_t=lerp_map(global_t,anchors,True)-shot['start']
            evaluate(state,shot,local_t,global_t,words,n)
        linear_keys()
        scene.frame_start=1;scene.frame_end=frames
        scene.render.filepath=str(folder/'frames'/'frame-')
        (folder/'frames').mkdir(exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=str(folder/'scene.blend'))
        # Frame files are reused only if every render dependency matches.
        reusable=old.get('signature')==signature and not args.force
        metadata.write_text(json.dumps(dict(signature=signature,complete=False,frames=frames,start_frame=start,width=width,height=height),indent=2),'utf8')
        for n in range(1,frames+1):
            path=folder/'frames'/f'frame-{n:04}.png'
            if reusable and valid_png(path,width,height):continue
            scene.frame_set(n)
            scene.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
        partial=folder/'video.partial.mp4'
        subprocess.run(['ffmpeg','-y','-v','error','-framerate',str(project['fps']),'-i',str(folder/'frames'/'frame-%04d.png'),
                        '-frames:v',str(frames),'-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',str(partial)],check=True)
        subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(partial),'-f','null','-'],check=True)
        os.replace(partial,target)
        metadata.write_text(json.dumps(dict(signature=signature,complete=True,frames=frames,start_frame=start,width=width,height=height,
                                            elapsed=time.time()-began,video_sha256=hashlib.sha256(target.read_bytes()).hexdigest()),indent=2),'utf8')
        print('SHOT DONE',shot['id'],frames,'frames',round(time.time()-began,2),'seconds',flush=True)


if __name__=='__main__':main()
