"""Create frame evidence from the encoded film or preliminary Blender renders."""
import argparse
import json
import math
from pathlib import Path
import cv2
from PIL import Image,ImageDraw,ImageFont
from scene_overrides import recipes

ROOT=Path(__file__).resolve().parents[1]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',type=Path)
    p.add_argument('--previews',action='store_true')
    args=p.parse_args()
    project=json.loads(args.project.read_text('utf8'))
    base=ROOT/'build'/project['id'];out=base/'review';out.mkdir(parents=True,exist_ok=True)
    timeline_path=base/'audio'/project['language']/'timeline.json'
    timeline=json.loads(timeline_path.read_text('utf8')) if timeline_path.exists() else None
    if not args.previews:
        cap=cv2.VideoCapture(str(ROOT/'outputs'/f'{project["id"]}-{project["language"]}-{project["width"]}x{project["height"]}.mp4'))
    samples=[]
    corrections=recipes(args.project)
    for i,shot in enumerate(project['shots']):
        t=(shot['start']+shot['end'])/2
        if args.previews:
            path=base/'preview'/shot['id']/'preview.png'
            if shot['id'] in corrections and (base/'overrides'/shot['id']/'preview.png').exists():path=base/'overrides'/shot['id']/'preview.png'
            if not path.exists():continue
            im=Image.open(path).convert('RGB')
        else:
            import numpy as np
            t=float(np.interp(t,[a[0] for a in timeline['anchors']],[a[1] for a in timeline['anchors']]))
            cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,frame=cap.read()
            if not ok:raise RuntimeError(f'Cannot read final film at {t}')
            im=Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
        samples.append((shot['id'],t,im))
    for page in range(math.ceil(len(samples)/16)):
        batch=samples[page*16:page*16+16]
        sheet=Image.new('RGB',(min(4,len(batch))*240,math.ceil(len(batch)/4)*450),'#17232b');draw=ImageDraw.Draw(sheet)
        for j,(ident,t,im) in enumerate(batch):
            im=im.resize((240,426));x,y=j%4*240,j//4*450
            sheet.paste(im,(x,y+24));draw.text((x+5,y+5),f'{ident} / {t:.2f}s',fill='white')
        sheet.save(out/f'{"preview" if args.previews else "final"}-{page+1}.jpg',quality=92)
    if not args.previews:cap.release()
    print(out, len(samples),'shots')


if __name__=='__main__':main()
