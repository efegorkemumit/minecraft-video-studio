"""Integration check: reuse completed shots, repair one corrupt frame, change one shot."""
import copy
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    sample=json.loads((ROOT/'episodes/01-cizgiler/project.json').read_text('utf8'))
    sample.update(id='cache-probe',duration=2.,width=320,height=568)
    sample['narration']=[dict(id='line-001',start=0.,end=2.,text='Bu bir üretim testi.')]
    a=copy.deepcopy(sample['shots'][0]);a.update(start=0,end=1.)
    b=copy.deepcopy(a);b.update(id='shot-002',start=1.,end=2.,place='classroom')
    sample['shots']=[a,b]
    folder=ROOT/'examples/cache-probe';folder.mkdir(parents=True,exist_ok=True);project=folder/'project.json'
    project.write_text(json.dumps(sample,ensure_ascii=False,indent=2),'utf8')
    out=ROOT/'build/cache-probe/shots';evidence=ROOT/'tests/results';evidence.mkdir(parents=True,exist_ok=True)
    cmd=[sys.executable,str(ROOT/'studio.py'),'render',str(project),'--samples','8']
    def run(label):
        start=time.time()
        with (evidence/(label+'.log')).open('w',encoding='utf8') as log:subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True,cwd=ROOT)
        return time.time()-start
    initial=run('cache-initial')
    original={x:digest(out/x/'video.mp4') for x in ['shot-001','shot-002']}
    stamps={p:p.stat().st_mtime_ns for p in out.glob('*/frames/*.png')}
    cached=run('cache-reuse')
    assert all(p.stat().st_mtime_ns==v for p,v in stamps.items()),'Cache rewrote frames'
    damaged=out/'shot-001/frames/frame-0007.png';damaged.write_bytes(b'broken-png')
    meta=out/'shot-001/render.json';m=json.loads(meta.read_text('utf8'));m['complete']=False;meta.write_text(json.dumps(m),'utf8')
    recovery=run('cache-recovery')
    changed=[p.relative_to(out).as_posix() for p,v in stamps.items() if p.stat().st_mtime_ns!=v]
    assert changed==['shot-001/frames/frame-0007.png'],changed
    assert damaged.stat().st_size>1000
    second_stamp=(out/'shot-002/video.mp4').stat().st_mtime_ns
    sample['shots'][0]['lines']=2;project.write_text(json.dumps(sample,ensure_ascii=False,indent=2),'utf8')
    edit=run('cache-scene-edit')
    assert digest(out/'shot-001/video.mp4')!=original['shot-001'],'Edited shot did not change'
    assert digest(out/'shot-002/video.mp4')==original['shot-002'],'Unedited shot changed'
    assert (out/'shot-002/video.mp4').stat().st_mtime_ns==second_stamp
    report=dict(status='passed',resolution=[320,568],fps=30,shots=2,frames=60,samples=8,cache='all frames reused',
                recovery='one truncated frame repaired, other frames unchanged',edit='only the edited scene rendered',
                timings=dict(initial=initial,cached=cached,recovery=recovery,edit=edit),scope='silent integration probe, not a full quality or long-film test')
    (evidence/'cache.json').write_text(json.dumps(report,indent=2),'utf8');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
