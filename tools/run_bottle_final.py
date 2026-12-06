"""Wait for local TTS, repair speech, fit pacing, render and export the film/Shorts."""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'episodes/satamadigim-sise'
PROJECTS=[BASE/f'{i:02}'/'project.json' for i in range(1,10)]


def run(*args):
    print('RUN',*args,flush=True)
    subprocess.run([str(x) for x in args],cwd=ROOT,check=True)


def main():
    plan=ROOT/'build/bottle-retry-manifest.json'
    while True:
        try:
            if plan.exists() and len(json.loads(plan.read_text('utf8')))==9:break
        except json.JSONDecodeError:
            pass
        print('WAIT PREFLIGHT',flush=True)
        time.sleep(20)
    run(sys.executable,'tools/repair_bottle_speech.py')
    run(sys.executable,'tools/fit_bottle_timings.py')
    for project in PROJECTS:
        run(sys.executable,'studio.py','validate',project)
        run(sys.executable,'studio.py','audio',project)
        data=json.loads(project.read_text('utf8'))
        qa=json.loads((ROOT/'build'/data['id']/'audio/tr/speech-qa.json').read_text('utf8'))
        if qa['requires_retry']:raise ValueError(f'Unexpected failed speech after timing fit: {data["id"]}')
        if max(x['tempo'] for x in qa['lines'])>1.06:raise ValueError(f'Pacing still too fast: {data["id"]}')
    run(sys.executable,'tools/render_bottle_early.py')
    run(sys.executable,'tools/finish_bottle_series.py')
    print('ALL BOTTLE DELIVERABLES COMPLETE',flush=True)


if __name__=='__main__':main()
