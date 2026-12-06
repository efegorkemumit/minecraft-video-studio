"""Build editable chapter projects from the authored Turkish line/shot scripts."""
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'episodes/satamadigim-sise'
CAST={
    'anlatici':dict(id='eren',reference='assets/voices/eren.tr.wav',engine='chatterbox-v3',seed=731),
    'mert':dict(id='ses-e03',reference='assets/voices/mert.tr.wav',engine='chatterbox-v3',seed=2032),
    'duru':dict(id='ses-k01',reference='assets/voices/ada.tr.wav',engine='chatterbox-v3',seed=2026),
    'satici':dict(id='ses-e04',reference='assets/voices/kaan.tr.wav',engine='chatterbox-v3',seed=2033),
}
ACTORS={'mert':'friend','duru':'teacher','satici':'grandpa','anlatici':'friend'}
TITLES=['Satıcının şartı','Dileğin bedeli','Şişeden kurtulmak','Geri dönüş','Son para','Başka bir pazar','Gizli alıcı','Birbirini kurtarmak','Son sahibin kararı']

def seller_actor(chapter):
    return 'realtor' if chapter==4 else 'driver' if chapter==7 else 'father' if chapter in [8,9] else 'grandpa'

def owner_at(chapter,line):
    if chapter==1:return 'satici' if line<16 else 'mert'
    if chapter==2:return 'mert'
    if chapter==3:return 'mert' if line<5 else 'satici' if line==5 else None
    if chapter==4:return 'mert' if line>=12 else None
    if chapter in [5,6]:return 'mert'
    if chapter==7:return 'mert' if line<4 else 'satici' if line<8 else 'duru'
    if chapter==8:return 'duru' if line<10 else 'satici'
    return 'satici' if line<9 else None


def main():
    results=[]
    for index,title in enumerate(TITLES,1):
        raw=(BASE/'script'/f'{index:02}.txt').read_text('utf8').strip().splitlines()
        narration=[];shots=[];frame=0;word_count=0
        for j,row in enumerate(raw,1):
            speaker,place,camera,action,text=row.split('|',4)
            assert speaker in CAST and text and place and camera and action
            words=len(text.split());word_count+=words
            # The measured ASR audio may extend a slot; these are only source anchors.
            seconds=max(3.1,words/2.35+.85)
            start=frame/24;frame+=math.ceil(seconds*24);end=frame/24
            line_id=f'line-{j:03}'
            narration.append(dict(id=line_id,speaker=speaker,start=start,text=text))
            lead=seller_actor(index) if speaker=='satici' else ACTORS[speaker]
            actors=[dict(kind=lead,x=0,y=0)]
            if camera in ['wide','two','group']:
                owner=owner_at(index,j)
                actors=([dict(kind=seller_actor(index),x=-.8,y=0),dict(kind='friend',x=.8,y=.2)] if owner=='satici' else
                        [dict(kind='friend',x=-.8,y=0),dict(kind='teacher',x=.8,y=.2)])
            if camera in ['bed','bed_close']:
                actors=[dict(kind='friend',x=0,y=0,lying=True)]
            if index==3 and j==3:
                actors=[dict(kind='friend',x=-.8,y=0),dict(kind='realtor',x=.8,y=0)]
            if index==3 and j==5:
                actors=[dict(kind='realtor',x=-.8,y=0),dict(kind='friend',x=.8,y=0)]
            if index==7 and j==1:
                actors=[dict(kind='friend',x=-1.5,y=0),dict(kind='teacher',x=0,y=0),dict(kind='driver',x=1.5,y=0)]
            if index==7 and j==4:
                actors=[dict(kind='driver',x=-.8,y=0),dict(kind='friend',x=.8,y=0)]
            if index==7 and j in [7,8]:
                actors=[dict(kind='driver',x=-.8,y=0),dict(kind='teacher',x=.8,y=0)]
            if index==8 and j==3:
                actors=[dict(kind='father',x=-1.5,y=0),dict(kind='friend',x=0,y=0),dict(kind='teacher',x=1.5,y=0)]
            if index==8 and j==6:
                actors=[dict(kind='father',x=0,y=0)]
            if index==8 and j==10:
                actors=[dict(kind='father',x=-.8,y=0),dict(kind='teacher',x=.8,y=0)]
            shot=dict(id=f'shot-{j:03}',start=start,end=end,place=place,camera=camera,action=action,actors=actors)
            owner=owner_at(index,j)
            shot['bottle_owner']=owner
            shot['seller_actor_kind']=seller_actor(index)
            if index==3 and j==5:shot['seller_actor_kind']='realtor'
            if index==2 and j==5:shot['ruined_house']=True
            if index>=6 and place=='town':shot['port_scene']=True
            if index==6 and j==1:shot['label']='YABANCI LİMAN'
            if place in ['town','yard','exterior'] and index in [2,4,5,7,8,9]:shot['night']=False
            if speaker!='anlatici' and camera in ['close','medium'] and len(text)<55:shot['bubble']=text
            shots.append(shot)
        slug=f'sise-{index:02}-tr'
        project=dict(schema_version=1,id=slug,title=f'Satamadığım Şişe — {title}',language='tr',fps=24,width=1280,height=720,
                     duration=frame/24,renderer='bottle_story_v1',source_work=dict(title='The Bottle Imp',author='Robert Louis Stevenson',
                     url='https://www.gutenberg.org/files/329/329-h/329-h.htm',adaptation='Yeni Türkçe Minecraft uyarlaması'),
                     continuity_id='satamadigim-sise-v1',chapter=index,voices=CAST,narration=narration,shots=shots,
                     checks=dict(technical='pending',visual='pending',listening='not_performed'))
        path=BASE/f'{index:02}'/'project.json';path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(project,ensure_ascii=False,indent=2)+'\n','utf8')
        results.append(dict(chapter=index,id=slug,lines=len(raw),words=word_count,nominal_duration=project['duration']))
    print(json.dumps(results,ensure_ascii=False,indent=2))


if __name__=='__main__':main()
