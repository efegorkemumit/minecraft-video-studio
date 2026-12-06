"""Replace guessed line slots with measured speech lengths before final animation."""
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'episodes/satamadigim-sise'


def main():
    total=0;report=[]
    for number in range(1,10):
        path=BASE/f'{number:02}'/'project.json'
        project=json.loads(path.read_text('utf8'))
        qa=json.loads((ROOT/'build'/project['id']/'audio/tr/speech-qa.json').read_text('utf8'))
        if qa['requires_retry']:raise ValueError(f'Unrepaired speech in {project["id"]}')
        if len(qa['lines'])!=len(project['narration']) or len(qa['lines'])!=len(project['shots']):raise ValueError('Line/shot count mismatch')
        frame=0
        for line,shot,row in zip(project['narration'],project['shots'],qa['lines']):
            if line['id']!=row['id']:raise ValueError('Line order changed')
            start=frame/24
            duration=max(3.1,row['trim_end']-row['trim_start']+.32)
            frame+=math.ceil(duration*24)
            line['start']=start;shot['start']=start;shot['end']=frame/24
        project['duration']=frame/24
        project['timing_source']='Measured offline ASR selected speech bounds, plus 320 ms per line; no word-count estimate.'
        path.write_text(json.dumps(project,ensure_ascii=False,indent=2)+'\n','utf8')
        total+=project['duration']
        report.append(dict(chapter=number,seconds=project['duration'],lines=len(project['narration'])))
    result=dict(total_seconds=total,minutes=round(total/60,2),chapters=report)
    (BASE/'timing-report.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n','utf8')
    print(json.dumps(result,ensure_ascii=False,indent=2),flush=True)
    if not 900<=total<=1200:raise ValueError('Measured story outside 15-20 minute target')


if __name__=='__main__':main()
