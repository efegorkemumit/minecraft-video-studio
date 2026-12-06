"""Check real four-speaker audio, stale cast rejection and legacy cache compatibility."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile

from project_checks import load_project, check_audio, render_signature, voice_for_line

ROOT=Path(__file__).resolve().parents[1]


def main():
    project=load_project(ROOT/'examples/sise-prova-tr/project.json')
    timeline=json.loads((ROOT/'build/sise-prova-tr/audio/tr/timeline.json').read_text('utf8'))
    check_audio(project,timeline)
    checks=['four_speaker_measured_audio_passed']
    references={hashlib.sha256((ROOT/v['reference']).read_bytes()).hexdigest() for v in project['voices'].values()}
    assert len(references)==4
    assert {r['speaker'] for r in timeline['lines']}==set(project['voices'])
    assert {w['speaker'] for w in timeline['words']}==set(project['voices'])
    checks+=['four_distinct_reference_files','all_speakers_preserved_in_lines_and_words']
    with tempfile.TemporaryDirectory() as temporary:
        target=Path(temporary)/'candidate.json'
        for label,mutate in [
            ('unknown_speaker_rejected',lambda p:p['narration'][0].update(speaker='missing')),
            ('missing_speaker_rejected',lambda p:p['narration'][0].pop('speaker')),
            ('empty_cast_rejected',lambda p:p.update(voices={})),
        ]:
            changed=copy.deepcopy(project);mutate(changed)
            target.write_text(json.dumps(changed),'utf8')
            try:load_project(target)
            except ValueError:checks.append(label)
            else:raise AssertionError(label)
    for label,mutate in [
        ('changed_speaker_rejected',lambda p:p['narration'][0].update(speaker='duru')),
        ('changed_voice_reference_rejected',lambda p:p['voices']['mert'].update(reference=p['voices']['duru']['reference'])),
    ]:
        changed=copy.deepcopy(project);mutate(changed)
        try:check_audio(changed,timeline)
        except ValueError:checks.append(label)
        else:raise AssertionError(label)
    legacy=[]
    for slug in ['01-cizgiler','02-kumanda']:
        old=load_project(ROOT/f'episodes/{slug}/project.json')
        audio=json.loads((ROOT/f'build/{slug}/audio/tr/timeline.json').read_text('utf8'))
        check_audio(old,audio)
        assert voice_for_line(old,old['narration'][0])==old['voice']
        for shot in old['shots']:
            metadata=json.loads((ROOT/f'build/{slug}/shots'/shot['id']/'render.json').read_text('utf8'))
            signature,_,_=render_signature(shot,old,audio,1080,1920,96)
            assert metadata['signature']==signature,(slug,shot['id'])
        legacy.append({'id':slug,'unchanged_render_signatures':len(old['shots'])})
    checks.append('legacy_single_voice_audio_and_all_102_render_signatures_preserved')
    result=dict(status='passed',checks=checks,legacy=legacy,listening='not_performed',visual='not_performed',scope='TR audio audition; no EN/DE dubbing, dialogue animation or 15-20 minute film validated')
    (ROOT/'tests/results/multivoice.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
