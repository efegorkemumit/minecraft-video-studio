"""Compact progress report from persisted scene manifests and render frame counts."""
import json
from pathlib import Path
from project_checks import map_time

ROOT=Path(__file__).resolve().parents[1]
for project in sorted((ROOT/'episodes').glob('*/project.json')):
    p=json.loads(project.read_text('utf8'));base=ROOT/'build'/p['id']
    timeline=json.loads((base/'audio'/p['language']/'timeline.json').read_text('utf8'))
    total=round(timeline['duration']*p['fps']);finished=0;ready=0;elapsed=0;active=None;partial=0
    for shot in p['shots']:
        folder=base/'shots'/shot['id'];meta=folder/'render.json'
        if not meta.exists():continue
        m=json.loads(meta.read_text('utf8'))
        if m.get('complete'):finished+=m['frames'];ready+=1;elapsed+=m['elapsed']
        else:active=shot['id'];partial=len(list((folder/'frames').glob('*.png')))
    print(json.dumps(dict(id=p['id'],ready_shots=ready,total_shots=len(p['shots']),active=active,complete_frames=finished,active_frames=partial,total_frames=total,percent=round((finished+partial)/total*100,1),mean_seconds_per_completed_frame=round(elapsed/max(1,finished),2))))
