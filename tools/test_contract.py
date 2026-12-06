"""Exercise production failure boundaries without generating placeholder footage."""
import copy
import json
from pathlib import Path
from project_checks import load_project,check_audio,render_signature

ROOT=Path(__file__).resolve().parents[1]

def main():
    root=ROOT/'build/contract-test';root.mkdir(parents=True,exist_ok=True)
    source=ROOT/'episodes/01-cizgiler/project.json';base=load_project(source)
    timeline=json.loads((ROOT/'build/01-cizgiler/audio/tr/timeline.json').read_text('utf8'))
    check_audio(base,timeline)
    tests=['valid_full_project','valid_measured_audio']
    def reject(label,mutate):
        changed=copy.deepcopy(base);mutate(changed);target=root/'candidate.json';target.write_text(json.dumps(changed),'utf8')
        try:load_project(target)
        except ValueError:tests.append(label);return
        raise AssertionError(label+' was accepted')
    reject('timeline_gap_rejected',lambda p:p['shots'][1].update(start=2.0))
    reject('timeline_overlap_rejected',lambda p:p['shots'][1].update(start=1.0))
    reject('unknown_actor_rejected',lambda p:p['shots'][1]['actors'][0].update(kind='unknown'))
    reject('unsafe_build_id_rejected',lambda p:p.update(id='../outside'))
    reject('duplicate_shot_ids_rejected',lambda p:p['shots'][1].update(id=p['shots'][0]['id']))
    reject('outside_reveal_rejected',lambda p:p['shots'][0].update(line_reveal=40))
    changed=copy.deepcopy(base);changed['narration'][0]['text']='Changed narration'
    try:check_audio(changed,timeline)
    except ValueError:tests.append('stale_narration_rejected')
    else:raise AssertionError('Stale narration accepted')
    shot=base['shots'][0];signature,_,_=render_signature(shot,base,timeline,1080,1920,96)
    changed=copy.deepcopy(shot);changed['lines']+=1
    assert render_signature(changed,base,timeline,1080,1920,96)[0]!=signature
    tests.append('scene_data_change_invalidates_render')
    assert render_signature(shot,base,timeline,1080,1920,48)[0]!=signature
    tests.append('sample_count_change_invalidates_render')
    meta=json.loads((ROOT/'build/01-cizgiler/shots/shot-001/render.json').read_text('utf8'))
    assert meta['signature']==signature
    tests.append('independent_signature_matches_actual_blender_render')
    report=dict(status='passed',checks=tests)
    (ROOT/'tests/results/contract.json').write_text(json.dumps(report,indent=2),'utf8');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
