"""Measure each Bottle chapter as soon as its raw speech is ready."""
import json
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'episodes/satamadigim-sise'


def main():
    manifest={}
    for number in range(1,10):
        project=BASE/f'{number:02}'/'project.json'
        data=json.loads(project.read_text('utf8'))
        folder=ROOT/'build'/data['id']/'audio/tr'
        raw=folder/'raw'
        needed={row['id'] for row in data['narration']}
        while not needed.issubset({p.stem for p in raw.glob('*.wav')}):
            print('WAIT SPEECH',data['id'],len(needed&{p.stem for p in raw.glob('*.wav')}),'/',len(needed),flush=True)
            time.sleep(10)
        if number>1 or not (folder/'speech-qa.json').exists():
            subprocess.run([sys.executable,'studio.py','audio',str(project)],cwd=ROOT,check=True)
        qa=json.loads((folder/'speech-qa.json').read_text('utf8'))
        manifest[data['id']]=qa['requires_retry']
        print('MEASURED',data['id'],'retry',qa['requires_retry'],'duration',json.loads((folder/'timeline.json').read_text('utf8'))['duration'],flush=True)
        (ROOT/'build/bottle-retry-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n','utf8')
    print('PREFLIGHT COMPLETE',flush=True)


if __name__=='__main__':main()
