"""Join validated chapters with explicit continuity checks and chapter metadata."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import subprocess
import os
from fractions import Fraction

ROOT=Path(__file__).resolve().parents[1]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def check_manifest(manifest):
    rows=manifest['chapters']
    if not rows:raise ValueError('No chapters')
    baseline=None;previous=None;total=0;checked=[];cache={}
    for row in rows:
        if not isinstance(row.get('state_in'),dict) or not isinstance(row.get('state_out'),dict):raise ValueError('Explicit chapter state_in and state_out objects are required')
        path=ROOT/row['video'];qa=ROOT/row['qa']
        if (path,qa) not in cache:
            data=json.loads(qa.read_text('utf8'))
            if data.get('technical')!='passed' or sha(path)!=data['sha256']:raise ValueError(f'Unverified chapter: {path}')
            stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(path)]))['streams']
            v=next(x for x in stream if x['codec_type']=='video');a=next(x for x in stream if x['codec_type']=='audio')
            fps=Fraction(v['avg_frame_rate'])
            spec=(v['codec_name'],v['width'],v['height'],str(fps),v['pix_fmt'],a['codec_name'],a['sample_rate'],a['channels'])
            cache[path,qa]=(data,spec,float(int(v['nb_frames'])/fps))
        data,spec,video_duration=cache[path,qa]
        if baseline and spec!=baseline:raise ValueError('Chapters must use the same codecs, size, fps, and audio layout')
        baseline=spec
        if row.get('language')!=manifest['language']:raise ValueError('Mixed language chapters')
        if row.get('continuity_id')!=manifest['continuity_id']:raise ValueError('Different character/world/voice bible')
        if previous is not None and row.get('state_in')!=previous:raise ValueError(f'Continuity break before {row["title"]}')
        previous=row.get('state_out')
        checked.append(dict(**row,duration=video_duration,start=total,sha256=data['sha256']))
        total+=video_duration
    return checked,total

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);p.add_argument('--validate-only',action='store_true');args=p.parse_args()
    manifest=json.loads(args.manifest.read_text('utf8'));rows,duration=check_manifest(manifest)
    if args.validate_only:print(json.dumps(dict(chapters=len(rows),duration=duration,status='valid')));return
    dest=ROOT/manifest['output'];dest.parent.mkdir(parents=True,exist_ok=True)
    folder=ROOT/'build'/'chapter-assembly'/manifest['id'];folder.mkdir(parents=True,exist_ok=True)
    concat=folder/'concat.txt';concat.write_text('\n'.join("file '"+(ROOT/r['video']).as_posix().replace("'","'\\''")+f"'\nduration {r['duration']:.12f}" for r in rows)+'\n','utf8')
    metadata=folder/'chapters.ffmetadata'
    def esc(s):return s.replace('\\','\\\\').replace('=','\\=').replace(';','\\;').replace('#','\\#').replace('\n',' ')
    chunks=[';FFMETADATA1']
    for row in rows:chunks.append(f'[CHAPTER]\nTIMEBASE=1/1000\nSTART={round(row["start"]*1000)}\nEND={round((row["start"]+row["duration"])*1000)}\ntitle={esc(row["title"])}')
    metadata.write_text('\n'.join(chunks),'utf8')
    partial=dest.with_suffix('.partial.mp4')
    subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(concat),'-i',str(metadata),'-map_metadata','1','-map_chapters','1',
                    '-c:v','copy','-c:a','aac','-b:a','192k','-af','aresample=async=1:first_pts=0','-t',str(duration),'-video_track_timescale','30000','-movflags','+faststart',str(partial)],check=True)
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(partial),'-f','null','-'],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_format','-show_streams','-show_chapters','-of','json',str(partial)]))
    actual=float(probe['format']['duration'])
    if abs(actual-duration)>.15:raise ValueError(f'Duration mismatch {actual} != {duration}')
    os.replace(partial,dest)
    evidence=dict(technical='passed',full_decode=True,sha256=sha(dest),duration=actual,chapters=rows,
                  visual='not_reviewed',listening='not_performed',continuity='manifest_state_checked',stress_test=manifest.get('stress_test',False))
    dest.with_suffix('.qa.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2),'utf8');print(dest)

if __name__=='__main__':main()
