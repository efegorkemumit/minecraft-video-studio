"""Start the long local render as each chapter's measured audio becomes available."""
import json
from pathlib import Path
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'episodes/satamadigim-sise'


def render_chapter(number):
    project=BASE/f'{number:02}'/'project.json'
    data=json.loads(project.read_text('utf8'))
    timeline=ROOT/'build'/data['id']/'audio/tr/timeline.json'
    while True:
        if timeline.exists():
            measured=json.loads(timeline.read_text('utf8'))
            if measured.get('lines') and len(measured['lines'])==len(data['narration']):break
        print('WAIT MEASURED AUDIO',data['id'],flush=True)
        time.sleep(10)
    print('RENDER START',data['id'],flush=True)
    subprocess.run([sys.executable,'studio.py','render',str(project),'--samples','16'],cwd=ROOT,check=True)
    for shot in data['shots']:
        folder=ROOT/'build'/data['id']/'shots'/shot['id']
        meta=folder/'render.json'
        if not meta.exists() or not json.loads(meta.read_text('utf8')).get('complete') or not (folder/'video.mp4').exists():
            raise ValueError(f'Incomplete render {data["id"]} {shot["id"]}')
    print('RENDER COMPLETE',data['id'],flush=True)


def main():
    # Separate chapter locks; two EEVEE processes fit the verified local GPU.
    with ThreadPoolExecutor(max_workers=2) as pool:
        for result in pool.map(render_chapter,range(1,10)):
            pass


if __name__=='__main__':main()
