"""Retry only machine-failed lines across all chapters with one local model load per pass."""
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'episodes/satamadigim-sise'
PROJECTS=[BASE/f'{number:02}'/'project.json' for number in range(1,10)]


def failed_lines():
    failures={}
    for project in PROJECTS:
        data=json.loads(project.read_text('utf8'))
        qa=ROOT/'build'/data['id']/'audio/tr/speech-qa.json'
        if not qa.exists():raise ValueError(f'Run preflight first: {qa}')
        lines=json.loads(qa.read_text('utf8'))['requires_retry']
        if lines:failures[data['id']]=lines
    return failures


def main():
    cfg=json.loads((ROOT/'runtime.local.json').read_text('utf8'))
    for offset in [101,202,303,404,505]:
        failures=failed_lines()
        if not failures:break
        print('RETRY',offset,failures,flush=True)
        plan=ROOT/'build/bottle-retry-plan.json';plan.write_text(json.dumps(failures,ensure_ascii=False,indent=2),'utf8')
        subprocess.run([cfg['tts']['python'],'tools/synthesize.py',*[str(p) for p in PROJECTS],
                        '--only-manifest',str(plan),'--seed-offset',str(offset)],cwd=ROOT,check=True)
        for project in PROJECTS:
            if json.loads(project.read_text('utf8'))['id'] in failures:
                subprocess.run([cfg['asr']['python'],'tools/finalize_audio.py',str(project)],cwd=ROOT,check=True)
    failures=failed_lines()
    report=dict(status='passed' if not failures else 'needs_manual_repair',failed=failures,listening='not_performed')
    (ROOT/'tests/results/bottle-speech.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print(report,flush=True)
    if failures:raise SystemExit(1)


if __name__=='__main__':main()
