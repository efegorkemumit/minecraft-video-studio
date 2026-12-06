"""Extract every completed chapter shot's middle frame for an honest visual review."""
import argparse
import json
from pathlib import Path
import subprocess

from PIL import Image,ImageDraw,ImageFont
from project_checks import render_signature

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'episodes/satamadigim-sise'
OUT=ROOT/'tests/results'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chapters',help='Comma-separated chapter numbers; default all nine')
    args=parser.parse_args()
    wanted=[int(x) for x in args.chapters.split(',')] if args.chapters else range(1,10)
    OUT.mkdir(parents=True,exist_ok=True)
    font_path='C:/Windows/Fonts/arial.ttf'
    font=ImageFont.truetype(font_path,18) if Path(font_path).exists() else ImageFont.load_default()
    records=[]
    for chapter in wanted:
        project=json.loads((BASE/f'{chapter:02}'/'project.json').read_text('utf8'))
        timeline=json.loads((ROOT/'build'/project['id']/'audio/tr/timeline.json').read_text('utf8'))
        sheet=Image.new('RGB',(1280,4*210),'#0b1720')
        pen=ImageDraw.Draw(sheet)
        for index,shot in enumerate(project['shots']):
            folder=ROOT/'build'/project['id']/'shots'/shot['id']
            metadata=json.loads((folder/'render.json').read_text('utf8'))
            expected=render_signature(shot,project,timeline,1280,720,16)[0]
            if not metadata.get('complete') or metadata.get('signature')!=expected:raise ValueError(f'Incomplete or stale {project["id"]} {shot["id"]}')
            video=folder/'video.mp4';frame=folder/'review-middle.jpg'
            midpoint=(metadata['frames']/project['fps'])/2
            subprocess.run(['ffmpeg','-y','-v','error','-ss',str(midpoint),'-i',str(video),'-frames:v','1',str(frame)],check=True)
            image=Image.open(frame).convert('RGB');image.thumbnail((320,180))
            x=(index%4)*320;y=(index//4)*210
            sheet.paste(image,(x,y));pen.text((x+6,y+181),f'{shot["id"]} {shot["camera"]} / {shot["action"]}',font=font,fill='#e2efdc')
        target=OUT/f'bottle-contact-{chapter:02}.jpg';sheet.save(target,quality=88)
        records.append(dict(chapter=chapter,shots=len(project['shots']),contact_sheet=target.relative_to(ROOT).as_posix(),scope='one middle frame per shot'))
        print('CONTACT',chapter,target,flush=True)
    (OUT/'bottle-visual-sampling.json').write_text(json.dumps(dict(status='generated_not_yet_human_reviewed',records=records),ensure_ascii=False,indent=2)+'\n','utf8')


if __name__=='__main__':main()
