"""Export a measured speech mix as a playable audition, with separate QA status."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

from project_checks import load_project, check_audio

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',type=Path)
    args=parser.parse_args()
    project=load_project(args.project)
    folder=ROOT/'build'/project['id']/'audio'/project['language']
    timeline=json.loads((folder/'timeline.json').read_text('utf8'))
    check_audio(project,timeline)
    output=ROOT/'outputs'/f'{project["id"]}-{project["language"]}.mp3'
    output.parent.mkdir(exist_ok=True)
    subprocess.run(['ffmpeg','-y','-v','error','-i',str(folder/'master.wav'),'-c:a','libmp3lame','-b:a','192k',
                    '-metadata',f'title={project["title"]}',str(output)],check=True)
    probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(output)]))
    stream=probe['streams'][0]
    duration=float(probe['format']['duration'])
    if len(probe['streams'])!=1 or stream['codec_type']!='audio' or abs(duration-timeline['duration'])>.1:
        raise ValueError('Export stream or duration mismatch')
    result=subprocess.run(['ffmpeg','-v','info','-xerror','-i',str(output),'-af','volumedetect','-f','null','-'],capture_output=True,text=True,encoding='utf-8',errors='replace',check=True)
    peak=float(re.search(r'max_volume:\s*([\d.-]+)',result.stderr).group(1))
    mean=float(re.search(r'mean_volume:\s*([\d.-]+)',result.stderr).group(1))
    if peak>=0 or mean< -60:raise ValueError('Clipping or silent audio export')
    report=dict(technical='passed',full_decode=True,file=output.relative_to(ROOT).as_posix(),
                sha256=hashlib.sha256(output.read_bytes()).hexdigest(),duration=duration,timeline_duration=timeline['duration'],
                sample_rate=int(stream['sample_rate']),channels=stream['channels'],sample_peak_dbfs=peak,mean_volume_dbfs=mean,
                speakers=list(project.get('voices',{'narrator':project.get('voice')})),line_count=len(timeline['lines']),
                machine_asr='all_lines_match_threshold',listening='not_performed',visual='not_applicable_audio_only',
                scope='Audio audition only; not a completed animated film or subjective voice approval')
    output.with_suffix('.qa.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print(json.dumps(report,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
