"""Assemble completed independently cached scenes and verify the resulting full film."""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
from fractions import Fraction
from pathlib import Path
from project_checks import load_project,check_audio,render_signature
from scene_overrides import select as select_override

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',type=Path)
    p.add_argument('--samples',type=int,default=96)
    args=p.parse_args()
    project=load_project(args.project)
    base=ROOT/'build'/project['id'];audio=base/'audio'/project['language']
    timeline=json.loads((audio/'timeline.json').read_text('utf8'))
    check_audio(project,timeline)
    total=0;entries=[];shot_evidence=[]
    for shot in project['shots']:
        folder=base/'shots'/shot['id']
        metadata=json.loads((folder/'render.json').read_text('utf8'))
        path=folder/'video.mp4'
        if not metadata.get('complete') or not path.exists():raise ValueError(f'Incomplete {shot["id"]}')
        if metadata['width']!=project['width'] or metadata['height']!=project['height']:raise ValueError('Wrong output dimensions')
        expected_signature,start,count=render_signature(shot,project,timeline,project['width'],project['height'],args.samples)
        if metadata['signature']!=expected_signature or metadata['frames']!=count or metadata['start_frame']!=start:
            raise ValueError(f'Stale shot {shot["id"]}: render again before assembly')
        corrected=select_override(args.project,project,shot,expected_signature)
        if corrected:
            path,metadata=corrected
            if metadata['frames']!=count:raise ValueError('Correction duration differs')
        actual=hashlib.sha256(path.read_bytes()).hexdigest()
        if actual!=metadata['video_sha256']:raise ValueError(f'Changed shot file {path}')
        shot_evidence.append(dict(shot=shot['id'],frames=metadata['frames'],sha256=actual,override=bool(corrected),source=path.relative_to(ROOT).as_posix()))
        total+=metadata['frames']
        entries.append("file '"+path.as_posix().replace("'","'\\''")+"'")
        entries.append(f'duration {count/project["fps"]:.12f}')
    expected=round(timeline['duration']*project['fps'])
    if total!=expected:raise ValueError(f'Frame count {total} != {expected}')
    concat=base/'concat.txt';concat.write_text('\n'.join(entries)+'\n','utf8')
    out=ROOT/'outputs';out.mkdir(exist_ok=True)
    name=f'{project["id"]}-{project["language"]}-{project["width"]}x{project["height"]}'
    final=out/(name+'.mp4');partial=out/(name+'.partial.mp4')
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(concat),'-i',str(audio/'master.wav'),
                    '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','192k','-t',f'{total/project["fps"]:.8f}',
                    '-video_track_timescale','30000','-movflags','+faststart',str(partial)],check=True)
    decode=subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(partial),'-f','null','-'],capture_output=True,text=True)
    if decode.returncode:raise RuntimeError(decode.stderr)
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(partial)]))
    video=next(s for s in info['streams'] if s['codec_type']=='video')
    sound=next(s for s in info['streams'] if s['codec_type']=='audio')
    if int(video['nb_frames'])!=total:raise ValueError('Mux frame count changed')
    if Fraction(video['avg_frame_rate'])!=project['fps']:raise ValueError('Mux changed the constant frame rate')
    packets=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts','-of','json',str(partial)]))['packets']
    timestamps=sorted(p['pts'] for p in packets)
    step=30000//project['fps']
    if timestamps!=[i*step for i in range(total)]:raise ValueError('Nonuniform video frame timestamps')
    if abs(float(video['duration'])-float(sound['duration']))>.06:raise ValueError('A/V duration drift')
    measurements=subprocess.run(['ffmpeg','-hide_banner','-i',str(partial),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True)
    os.replace(partial,final)
    shutil.copyfile(audio/'captions.srt',out/(name+'.srt'))
    qa=dict(file=final.name,sha256=hashlib.sha256(final.read_bytes()).hexdigest(),full_decode=True,frames=total,
            duration=float(video['duration']),width=video['width'],height=video['height'],fps=video['avg_frame_rate'],
            audio_duration=float(sound['duration']),source_duration=project['duration'],shot_count=len(shot_evidence),shots=shot_evidence,
            constant_frame_grid=True,time_base=video['time_base'],
            technical='passed',visual='pending',listening='not_performed',other_languages='not_tested',one_hour_production='not_tested')
    (out/(name+'.qa.json')).write_text(json.dumps(qa,ensure_ascii=False,indent=2),'utf8')
    (out/(name+'.audio-measurements.txt')).write_text(measurements.stderr[-2300:],'utf8')
    print(final)


if __name__=='__main__':main()
