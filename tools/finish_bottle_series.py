"""Resume nine measured chapters, render each, then make a full film and sequential vertical parts."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from project_checks import load_project,check_audio

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'episodes/satamadigim-sise'
TITLES=['Satıcının şartı','Dileğin bedeli','Şişeden kurtulmak','Geri dönüş','Son para','Başka bir pazar','Gizli alıcı','Birbirini kurtarmak','Son sahibin kararı']


def run(*args):
    print('RUN',*args,flush=True)
    subprocess.run([str(x) for x in args],cwd=ROOT,check=True)


def probe(path):
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))


def shorts(chapter,src):
    dest=ROOT/'outputs/satamadigim-sise/shorts'/f'part-{chapter:02}.mp4'
    dest.parent.mkdir(parents=True,exist_ok=True)
    source_sha256=hashlib.sha256(src.read_bytes()).hexdigest()
    report_path=dest.with_suffix('.qa.json')
    if dest.exists() and report_path.exists():
        old=json.loads(report_path.read_text('utf8'))
        if old.get('technical')=='passed' and old.get('full_decode') and old.get('source_sha256')==source_sha256 and old.get('sha256')==hashlib.sha256(dest.read_bytes()).hexdigest():
            print('SHORT CACHE',dest,flush=True)
            return dest,old
    partial=dest.with_suffix('.partial.mp4')
    # Preserve both actors in the middle square. Blurred scenery fills the vertical canvas.
    filtergraph=('[0:v]split=2[base][centre];'
                 '[base]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=24:1[bg];'
                 '[centre]crop=720:720:280:0,scale=1080:1080:flags=lanczos[fg];'
                 '[bg][fg]overlay=0:420:shortest=1,format=yuv420p[v]')
    run('ffmpeg','-y','-v','error','-i',src,'-filter_complex',filtergraph,'-map','[v]','-map','0:a:0',
        '-c:v','libx264','-preset','fast','-crf','18','-c:a','copy','-movflags','+faststart',partial)
    run('ffmpeg','-v','error','-xerror','-i',partial,'-f','null','-')
    partial.replace(dest)
    p=probe(dest);v=next(s for s in p['streams'] if s['codec_type']=='video');a=next(s for s in p['streams'] if s['codec_type']=='audio')
    duration=float(p['format']['duration'])
    if (v['width'],v['height'])!=(1080,1920) or duration>180 or duration<80 or not a:raise ValueError(f'Invalid Short {dest}: {duration}')
    report=dict(technical='passed',full_decode=True,file=dest.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),
                duration=duration,width=1080,height=1920,part=chapter,story_order=chapter,source=src.relative_to(ROOT).as_posix(),
                source_sha256=source_sha256,visual='pending',listening='not_performed',reframe='center square with blurred background; review faces and bottle')
    report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print('SHORT',dest,duration,flush=True)
    return dest,report


def main():
    chapters=[];state={'part':0,'owner':'seller','price':'64 gold'}
    for number,title in enumerate(TITLES,1):
        project=BASE/f'{number:02}'/'project.json'
        data=json.loads(project.read_text('utf8'))
        slug=data['id'];audio=ROOT/'build'/slug/'audio/tr'
        raw=audio/'raw'
        missing=[line['id'] for line in data['narration'] if not (raw/(line['id']+'.wav')).exists()]
        if missing:raise ValueError(f'Unfinished speech {slug}: {missing}')
        run(sys.executable,'studio.py','validate',project)
        measured=audio/'timeline.json'
        valid=False
        if measured.exists():
            try:
                check_audio(load_project(project),json.loads(measured.read_text('utf8')))
                valid=True
            except (ValueError,KeyError,FileNotFoundError):pass
        if not valid:run(sys.executable,'studio.py','audio',project)
        for retry,offset in enumerate([101,202,303],1):
            qa=json.loads((audio/'speech-qa.json').read_text('utf8'))
            failed=qa['requires_retry']
            if not failed:break
            print('RETRY',slug,retry,failed,flush=True)
            cfg=json.loads((ROOT/'runtime.local.json').read_text('utf8'))
            run(cfg['tts']['python'],'tools/synthesize.py',project,'--only',','.join(failed),'--seed-offset',str(offset))
            run(sys.executable,'studio.py','audio',project)
        qa=json.loads((audio/'speech-qa.json').read_text('utf8'))
        if qa['requires_retry']:raise ValueError(f'Speech still needs human repair: {slug} {qa["requires_retry"]}')
        duration=json.loads((audio/'timeline.json').read_text('utf8'))['duration']
        if duration>180:raise ValueError(f'Chapter too long for Short: {slug} {duration}')
        run(sys.executable,'studio.py','render',project,'--samples','16')
        run(sys.executable,'studio.py','assemble',project,'--samples','16')
        stem=f'{slug}-tr-1280x720';src=ROOT/'outputs'/(stem+'.mp4')
        filmqa=ROOT/'outputs'/(stem+'.qa.json')
        shorts(number,src)
        state_out={'part':number,'owner':['mert','mert','other','mert','mert','mert','duru','sailor','sailor'][number-1],
                   'price':['32 gold','32 gold','20 gold','1 copper','1 copper','1 copper','8 shells','7 shells','7 shells'][number-1]}
        chapters.append(dict(title=title,video=src.relative_to(ROOT).as_posix(),qa=filmqa.relative_to(ROOT).as_posix(),language='tr',
                             continuity_id='satamadigim-sise-v1',state_in=state,state_out=state_out))
        state=state_out
    manifest=dict(id='satamadigim-sise-tr',language='tr',continuity_id='satamadigim-sise-v1',
                  output='outputs/satamadigim-sise/satamadigim-sise-tr-1280x720.mp4',chapters=chapters)
    path=BASE/'manifest.json';path.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n','utf8')
    run(sys.executable,'tools/chapters.py',path)
    final=ROOT/manifest['output'];report=json.loads(final.with_suffix('.qa.json').read_text('utf8'))
    if not 900<=report['duration']<=1200:raise ValueError(f'Film duration outside 15-20 minutes: {report["duration"]}')
    print('COMPLETE',final,report['duration'],flush=True)


if __name__=='__main__':main()
