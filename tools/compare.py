"""Produce paired source/output frames and motion strips from encoded final media."""
import argparse
import json
import math
from pathlib import Path
import cv2
from PIL import Image,ImageDraw,ImageFont
from project_checks import load_project,map_time

ROOT=Path(__file__).resolve().parents[1]

def frame(cap,seconds,size=(270,480)):
    cap.set(cv2.CAP_PROP_POS_MSEC,seconds*1000);ok,pixels=cap.read()
    if not ok:raise ValueError(f'Cannot decode {seconds:.3f}s')
    return Image.fromarray(cv2.cvtColor(pixels,cv2.COLOR_BGR2RGB)).resize(size)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('project',type=Path);args=p.parse_args()
    project=load_project(args.project);base=ROOT/'build'/project['id'];out=base/'review';out.mkdir(parents=True,exist_ok=True)
    timeline=json.loads((base/'audio'/project['language']/'timeline.json').read_text('utf8'))
    video=ROOT/'outputs'/f'{project["id"]}-{project["language"]}-{project["width"]}x{project["height"]}.mp4'
    ref=cv2.VideoCapture(str(ROOT/project['source_reference']));final=cv2.VideoCapture(str(video))
    rows=[]
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',14)
    for i,shot in enumerate(project['shots']):
        t=(shot['start']+shot['end'])/2;new=map_time(t,timeline['anchors'])
        rows.append((shot['id'],t,new,frame(ref,t),frame(final,new)))
    for page in range(math.ceil(len(rows)/8)):
        sheet=Image.new('RGB',(1080,2040),'#101e29');d=ImageDraw.Draw(sheet)
        for j,(ident,t,new,a,b) in enumerate(rows[page*8:page*8+8]):
            x=(j%2)*540;y=(j//2)*510
            d.text((x+5,y+5),f'{ident} | REF {t:.2f}s',font=font,fill='#d7e6ef')
            d.text((x+275,y+5),f'RENDER {new:.2f}s',font=font,fill='#9ddba1')
            sheet.paste(a,(x,y+30));sheet.paste(b,(x+270,y+30))
        sheet.save(out/f'compare-{page+1}.jpg',quality=91)
    motions=[s for s in project['shots'] if s['action'] in {'crawl','walk','run','descend','give_note','give_remote','press_remote','hold_hand','hug','grow','sit_up','block'}]
    for page in range(math.ceil(len(motions)/4)):
        sheet=Image.new('RGB',(1080,2040),'#101e29');d=ImageDraw.Draw(sheet)
        for row,shot in enumerate(motions[page*4:page*4+4]):
            for column,fraction in enumerate([.05,.35,.65,.95]):
                t=shot['start']+(shot['end']-shot['start'])*fraction;new=map_time(t,timeline['anchors'])
                x=column*270;y=row*510
                d.text((x+5,y+5),f'{shot["id"]} {shot["action"]} {new:.2f}s',font=font,fill='white')
                sheet.paste(frame(final,new),(x,y+30))
        sheet.save(out/f'motion-final-{page+1}.jpg',quality=91)
    ref.release();final.release();print(out)

if __name__=='__main__':main()
