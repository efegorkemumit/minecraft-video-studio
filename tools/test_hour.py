"""One-hour concat/decode stress test using repeated existing 8-second probe footage."""
import copy
import json
from pathlib import Path
import subprocess
import sys
import time
from chapters import check_manifest

ROOT=Path(__file__).resolve().parents[1]

def main():
    base=dict(title='English probe',video='outputs/probe-en-en-576x1024.mp4',qa='outputs/probe-en-en-576x1024.qa.json',language='en',continuity_id='probe-v1',state_in={'scene':'town','actor':'grandpa'},state_out={'scene':'town','actor':'grandpa'})
    short=dict(id='chapter-example',language='en',continuity_id='probe-v1',output='outputs/chapter-example.mp4',stress_test=True,chapters=[copy.deepcopy(base),copy.deepcopy(base)])
    folder=ROOT/'examples/chapters';folder.mkdir(parents=True,exist_ok=True)
    (folder/'manifest.json').write_text(json.dumps(short,indent=2),'utf8')
    broken=copy.deepcopy(short);broken['chapters'][1]['state_in']['scene']='bedroom'
    try:check_manifest(broken)
    except ValueError as e:
        if 'Continuity break' not in str(e):raise
    else:raise AssertionError('Continuity mismatch was accepted')
    full=copy.deepcopy(short);full.update(id='hour-stress',output='tests/results/hour-stress.mp4',chapters=[])
    for i in range(450):
        row=copy.deepcopy(base);row['title']=f'Repeated probe {i+1:03}'
        full['chapters'].append(row)
    manifest=folder/'hour-stress.json';manifest.write_text(json.dumps(full,indent=2),'utf8')
    began=time.time()
    subprocess.run([sys.executable,str(ROOT/'tools/chapters.py'),str(manifest)],check=True,cwd=ROOT)
    qa=json.loads((ROOT/'tests/results/hour-stress.qa.json').read_text('utf8'))
    assert abs(qa['duration']-3600)<.15
    report=dict(status='passed',duration=qa['duration'],chapters=450,unique_source_seconds=8,elapsed_seconds=time.time()-began,
                output='tests/results/hour-stress.mp4',full_decode=True,continuity_negative_test='passed',
                scope='Repeated 8-second 576x1024 EN clip; validates chapter assembly and duration only',
                one_hour_original_story_animation='not_tested',one_hour_visual_review='not_performed',listening='not_performed')
    (ROOT/'tests/results/hour-stress.json').write_text(json.dumps(report,indent=2),'utf8');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
