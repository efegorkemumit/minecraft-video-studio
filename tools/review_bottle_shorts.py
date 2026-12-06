"""Sample opening and middle frames from each sequential vertical part."""
import json
from pathlib import Path
import subprocess

from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'tests/results'
SHORTS=ROOT/'outputs/satamadigim-sise/shorts'


def main():
    font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',22) if Path('C:/Windows/Fonts/arial.ttf').exists() else ImageFont.load_default()
    records=[]
    for label in ['opening','middle']:
        sheet=Image.new('RGB',(810,3*510),'#09151b');pen=ImageDraw.Draw(sheet)
        for number in range(1,10):
            movie=SHORTS/f'part-{number:02}.mp4'
            qa=json.loads(movie.with_suffix('.qa.json').read_text('utf8'))
            if qa.get('technical')!='passed' or not qa.get('full_decode'):raise ValueError(movie)
            at=2 if label=='opening' else qa['duration']/2
            frame=OUT/f'bottle-short-{number:02}-{label}.jpg'
            subprocess.run(['ffmpeg','-y','-v','error','-ss',str(at),'-i',str(movie),'-frames:v','1',str(frame)],check=True)
            image=Image.open(frame).convert('RGB');image.thumbnail((270,480))
            x=((number-1)%3)*270;y=((number-1)//3)*510
            sheet.paste(image,(x,y));pen.text((x+8,y+482),f'{number:02}  {qa["duration"]:.1f} sn',font=font,fill='#d7ebe5')
            if label=='opening':records.append(dict(part=number,duration=qa['duration'],file=qa['file']))
        sheet.save(OUT/f'bottle-shorts-{label}.jpg',quality=89)
    (OUT/'bottle-shorts-visual.json').write_text(json.dumps(dict(status='generated_not_reviewed',parts=records,
        opening_sheet='tests/results/bottle-shorts-opening.jpg',middle_sheet='tests/results/bottle-shorts-middle.jpg',
        scope='Two sampled frames per part; no full-speed viewing or listening'),ensure_ascii=False,indent=2)+'\n','utf8')
    print('SHORT VISUAL SHEETS',len(records))


if __name__=='__main__':main()
