"""Minecraft Video Studio command-line entry point."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
from project_checks import load_project
from run_lock import project_lock


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command',choices=['doctor','validate','speech','audio','audio-export','preview','render','assemble','review','install'])
    p.add_argument('project',nargs='?',help='Episode slug or project.json; install accepts codex or claude')
    p.add_argument('--shots')
    p.add_argument('--scale',type=float,default=1)
    p.add_argument('--samples',type=int,default=96)
    p.add_argument('--force',action='store_true')
    args=p.parse_args()
    runtime_path=ROOT/'runtime.local.json'
    cfg=json.loads(runtime_path.read_text('utf-8-sig')) if runtime_path.exists() else {}
    if args.command=='doctor':
        checks={name:bool(shutil.which(name)) for name in ['ffmpeg','ffprobe']}
        for key in ['blender']:
            checks[key]=Path(cfg.get(key,'__missing__')).is_file()
        for key in ['tts','asr']:
            checks[key+'_models']=Path(cfg.get(key,{}).get('models','__missing__')).is_dir()
            checks[key+'_python']=Path(cfg.get(key,{}).get('python','__missing__')).is_file()
        print(json.dumps(checks,indent=2))
        raise SystemExit(0 if all(checks.values()) else 1)
    if args.command=='install':
        if args.project not in ['codex','claude']:p.error('install needs codex or claude')
        source=ROOT/args.project/'skills'/'minecraft-video-studio'
        dest=ROOT/('.agents' if args.project=='codex' else '.claude')/'skills'/'minecraft-video-studio'
        dest.mkdir(parents=True,exist_ok=True)
        for item in source.rglob('*'):
            if item.is_file() and '__pycache__' not in item.parts and item.suffix!='.pyc':
                target=dest/item.relative_to(source);target.parent.mkdir(parents=True,exist_ok=True)
                if target.exists() and target.read_bytes()!=item.read_bytes():p.error(f'Installed skill differs; compare before replacing: {target}')
                if not target.exists():shutil.copyfile(item,target)
        print(dest);return
    if not args.project:p.error('This command needs an episode slug or project.json')
    project=Path(args.project)
    if not project.is_file():project=ROOT/'episodes'/args.project/'project.json'
    if not project.is_file():p.error(f'Project not found: {project}')
    spec=load_project(project)
    if args.command=='validate':
        print(json.dumps(dict(id=spec['id'],shots=len(spec['shots']),language=spec['language'],status='valid'),indent=2));return
    if args.command in ['preview','render']:
        renderer=ROOT/('tools/story_renderer.py' if spec.get('renderer')=='bottle_story_v1' else 'engine/render.py')
        cmd=[cfg['blender'],'--background','--python',str(renderer),'--','--project',str(project),
             '--scale',str(args.scale),'--samples',str(args.samples)]
        if args.command=='preview':cmd+=['--preview']
        if args.shots:cmd+=['--shots',args.shots]
        if args.force:cmd+=['--force']
    else:
        tool={'speech':'synthesize.py','audio':'finalize_audio.py','audio-export':'export_audio.py','assemble':'assemble.py','review':'review.py'}[args.command]
        python=cfg['tts']['python'] if args.command=='speech' else cfg['asr']['python'] if args.command=='audio' else sys.executable
        cmd=[python,str(ROOT/'tools'/tool),str(project)]
        if args.command=='assemble':cmd+=['--samples',str(args.samples)]
    if args.command in ['render','preview','assemble','speech','audio','audio-export']:
        with project_lock(ROOT/'build'/spec['id']/'render.lock'):
            subprocess.run(cmd,cwd=ROOT,check=True)
            if args.command in ['render','preview'] and project.with_name('overrides.json').exists():
                extra=[cfg['blender'],'--background','--python',str(ROOT/'tools/render_overrides.py'),'--','--project',str(project),'--samples',str(args.samples),'--scale',str(args.scale)]
                if args.command=='preview':extra+=['--preview']
                if args.shots:extra+=['--shots',args.shots]
                subprocess.run(extra,cwd=ROOT,check=True)
    else:subprocess.run(cmd,cwd=ROOT,check=True)


if __name__=='__main__':main()
