"""Sample both sides of every chapter join in the final feature film."""
import json
from pathlib import Path
import subprocess

from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
FILM=ROOT/'outputs/satamadigim-sise/satamadigim-sise-tr-1280x720.mp4'
OUT=ROOT/'tests/results'


def main():
    qa=json.loads(FILM.with_suffix('.qa.json').read_text('utf8'))
    rows=qa['chapters']
    if qa.get('technical')!='passed' or len(rows)!=9:raise ValueError('Feature not ready')
    sheet=Image.new('RGB',(1280,840),'#0b1720')
    pen=ImageDraw.Draw(sheet)
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',17) if Path('C:/Windows/Fonts/arial.ttf').exists() else ImageFont.load_default()
    samples=[]
    for boundary in range(1,9):
        for side,seconds in [('before',rows[boundary-1]['start']+rows[boundary-1]['duration']-.5),
                             ('after',rows[boundary]['start']+.5)]:
            frame=OUT/f'bottle-join-{boundary:02}-{side}.jpg'
            subprocess.run(['ffmpeg','-y','-v','error','-ss',str(seconds),'-i',str(FILM),'-frames:v','1',str(frame)],check=True)
            image=Image.open(frame).convert('RGB');image.thumbnail((320,180))
            index=(boundary-1)*2+(side=='after');x=index%4*320;y=index//4*210
            sheet.paste(image,(x,y));pen.text((x+5,y+181),f'{boundary:02} {side} {seconds:.1f}s',font=font,fill='#e5f0e9')
            samples.append(dict(boundary=boundary,side=side,seconds=seconds,frame=frame.relative_to(ROOT).as_posix()))
    contact=OUT/'bottle-chapter-joins.jpg';sheet.save(contact,quality=89)
    (OUT/'bottle-chapter-joins.json').write_text(json.dumps(dict(status='generated_not_reviewed',film=FILM.relative_to(ROOT).as_posix(),
        sample_count=len(samples),contact=contact.relative_to(ROOT).as_posix(),samples=samples,
        scope='Half-second before and after each of eight joins; no continuous playback'),ensure_ascii=False,indent=2)+'\n','utf8')
    print(contact)


if __name__=='__main__':main()
