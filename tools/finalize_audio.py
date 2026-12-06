"""Inspect new speech, fit independent timing, mix local sound, and export captions.

ASR and waveform checks are machine checks, never a listening sign-off.
"""
import argparse
import hashlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import audio_io as sf
from project_checks import load_project, voice_for_line

ROOT=Path(__file__).resolve().parents[1]


def normalize(text):
    text=text.casefold().replace('i\u0307','i')
    text=re.sub(r"\b10['’]?dan\b",'ondan',text)
    text=re.sub(r"\b8\s*['’]?\s*e\b",'sekize',text)
    text=re.sub(r'\b10\b','on',text)
    for spoken,numeric,canonical in [('altmış dört','64','altmisdort'),('otuz iki','32','otuziki'),('yirmi','20','yirmi'),
                                      ('dokuz','9','dokuz'),('sekiz','8','sekiz'),('yedi','7','yedi'),
                                      ('iki','2','iki'),('bir','1','bir')]:
        text=text.replace(spoken,canonical)
        text=re.sub(r'\b'+numeric+r'\b',canonical,text)
    for old,new in [('312','üçyüzoniki'),('4.000','dörtbin'),('4000','dörtbin'),('12','oniki')]:
        text=text.replace(old,new)
    text=re.sub(r'[^\w\s]','',text)
    text=re.sub(r'\s+',' ',text).strip().replace('â','a').replace('î','i').replace('û','u')
    text=text.replace('üç yüz on iki','üçyüzoniki').replace('dört bin','dörtbin').replace('on iki','oniki')
    text=text.replace('barkot','barkod').replace('baba annem','babaannem').replace('ta ki','taki')
    text=text.replace('oniki ye','onikiye').replace('oniki yi','onikiyi').replace('oniki de','onikide')
    return text.split()


def distance(a,b):
    dp=list(range(len(b)+1))
    for i,x in enumerate(a):
        row=[i+1]
        for j,y in enumerate(b):row.append(min(row[-1]+1,dp[j+1]+1,dp[j]+(x!=y)))
        dp=row
    return dp[-1]


def stamp(seconds):
    n=round(seconds*1000);h,n=divmod(n,3600000);m,n=divmod(n,60000);s,n=divmod(n,1000)
    return f'{h:02}:{m:02}:{s:02},{n:03}'


def mapping(t,anchors):
    return float(np.interp(t,[x[0] for x in anchors],[x[1] for x in anchors]))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('projects',nargs='+',type=Path)
    p.add_argument('--runtime',type=Path,default=ROOT/'runtime.local.json')
    args=p.parse_args()
    cfg=json.loads(args.runtime.read_text('utf-8-sig'))['asr']
    sys.path.insert(0,cfg['deps'])
    from faster_whisper import WhisperModel
    model=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=4,download_root=cfg['models'],local_files_only=True)
    for project_path in args.projects:
        project=load_project(project_path)
        folder=ROOT/'build'/project['id']/'audio'/project['language']
        lines=[];reviews=[];anchors=[[0,0]];newpos=0;outwords=[]
        for i,line in enumerate(project['narration']):
            raw=folder/'raw'/(line['id']+'.wav')
            digest=hashlib.sha256(raw.read_bytes()).hexdigest()
            metadata=json.loads(raw.with_suffix('.json').read_text('utf8'))
            reference=ROOT/voice_for_line(project,line)['reference']
            if (metadata.get('text')!=line['text'] or metadata.get('language')!=project['language']
                    or metadata.get('sha256')!=digest
                    or metadata.get('reference_sha256')!=hashlib.sha256(reference.read_bytes()).hexdigest()
                    or metadata.get('speaker')!=line.get('speaker')):
                raise ValueError(f'Stale speech for {line["id"]}: run speech again')
            cached=raw.with_suffix('.asr.json')
            if cached.exists() and json.loads(cached.read_text('utf8')).get('sha256')==digest:
                recognized=json.loads(cached.read_text('utf8'))['words']
            else:
                segments,_=model.transcribe(str(raw),language=project['language'],beam_size=5,word_timestamps=True,condition_on_previous_text=False)
                recognized=[dict(start=w.start,end=w.end,word=w.word,probability=w.probability) for seg in segments for w in (seg.words or [])]
                cached.write_text(json.dumps(dict(sha256=digest,words=recognized),ensure_ascii=False,indent=2),'utf8')
            if not recognized:raise ValueError(f'No speech recognized: {raw}')
            expected=normalize(line['text'])
            candidates=[]
            for k in range(1,len(recognized)+1):
                heard=normalize(' '.join(w['word'] for w in recognized[:k]))
                if heard and expected and heard[-1]==expected[-1]:
                    candidates.append((distance(expected,heard)/max(1,len(expected)),abs(len(heard)-len(expected)),k))
            missing_ending=not candidates
            if candidates:error,_,endindex=min(candidates)
            else:
                endindex=len(recognized)
                error=distance(expected,normalize(' '.join(w['word'] for w in recognized)))/max(1,len(expected))
            selected=recognized[:endindex]
            audio,sr=sf.read(raw,dtype='float32')
            if audio.ndim>1:audio=audio.mean(axis=1)
            a=max(0,selected[0]['start']-.065)
            b=min(len(audio)/sr,selected[-1]['end']+.17)
            trimmed=audio[round(a*sr):round(b*sr)]
            nominal_end=project['narration'][i+1]['start'] if i+1<len(project['narration']) else project['duration']
            nominal_duration=nominal_end-line['start']
            duration=max(nominal_duration,len(trimmed)/sr/1.25+.09)
            # Preserve the first leading gap and accumulate an explicit monotone time map.
            if i==0:newpos=line['start']
            anchors.append([line['start'],newpos])
            tempo=max(1.,len(trimmed)/sr/max(.2,duration-.09))
            clean=folder/(line['id']+'.trim.wav')
            fitted=folder/(line['id']+'.wav')
            sf.write(clean,trimmed,sr,subtype='PCM_16')
            subprocess.run(['ffmpeg','-y','-v','error','-i',str(clean),'-af',f'atempo={tempo:.8f},apad',
                            '-t',f'{duration:.8f}','-ar','48000','-ac','1',str(fitted)],check=True)
            clip,_=sf.read(fitted,dtype='float32')
            lines.append((newpos,clip,line))
            for w in selected:
                if w['start']<b:
                    word=dict(start=newpos+max(0,w['start']-a)/tempo,end=newpos+max(0,w['end']-a)/tempo,word=w['word'].strip(),line=line['id'])
                    if 'voices' in project:word['speaker']=line['speaker']
                    outwords.append(word)
            heard_norm=normalize(' '.join(w['word'].strip() for w in selected))
            missing_anchors=[v for v in ['üçyüzoniki','dörtbin','oniki','onikiye','onikiyi'] if v in expected and v not in heard_norm]
            reviews.append(dict(id=line['id'],text=line['text'],recognized=' '.join(w['word'].strip() for w in selected),
                                word_error_rate=round(error,4),missing_anchors=missing_anchors,missing_ending=missing_ending,status='machine_match' if error<=.22 and not missing_anchors and not missing_ending else 'needs_retry',
                                tempo=round(tempo,4),trim_start=a,trim_end=b,raw_sha256=digest,
                                source_start=line['start'],source_end=nominal_end,start=newpos,end=newpos+duration,
                                listening='not_performed'))
            if 'voices' in project:reviews[-1]['speaker']=line['speaker']
            newpos+=duration
            anchors.append([nominal_end,newpos])
            print(project['id'],line['id'],'WER',round(error,2),'tempo',round(tempo,2),flush=True)
        sr=48000;duration=math.ceil(newpos*project['fps'])/project['fps']
        anchors[-1][1]=duration
        voice=np.zeros(round(duration*sr),np.float32)
        for start,clip,_ in lines:
            offset=round(start*sr);length=min(len(clip),len(voice)-offset)
            voice[offset:offset+length]+=clip[:length]
        sf.write(folder/'narration.wav',voice,sr,subtype='PCM_24')
        rng=np.random.default_rng(291)
        ts=np.arange(len(voice))/sr
        # Very quiet original synthesized atmosphere; no borrowed soundtrack.
        suspense=(np.tanh((ts-duration*.36)/4)+1)*.5
        ambience=(np.sin(2*np.pi*55*ts)*.0015+np.sin(2*np.pi*82.4*ts+.1*np.sin(ts))*.0008)*suspense
        ambience+=rng.normal(0,.00017,len(ts))
        def tone(at,hz=.0,level=.025,length=.14,noise=False):
            offset=round(at*sr);n=min(round(length*sr),len(ambience)-offset)
            if n<=0:return
            t=np.arange(n)/sr
            wave=rng.normal(0,1,n) if noise else np.sin(2*np.pi*hz*t)
            envelope=np.minimum(t/.01,1)*np.exp(-t/(length*.28))
            ambience[offset:offset+n]+=wave*envelope*level
        for shot in project['shots']:
            reveal=shot.get('line_reveal')
            if reveal is not None:tone(mapping(shot['start']+reveal,anchors),780,.038,.22)
            if shot['action'] in ['remote','press_remote','silence']:
                tone(mapping(shot['start']+.2,anchors),950,.024,.12)
            if shot.get('shadow') and shot['camera'] in ['door','door_close']:
                for k in range(2):tone(mapping(shot['start']+.25+k*.38,anchors),90,.045,.1)
        fade=np.minimum(ts/.7,1)*np.minimum((duration-ts)/.8,1)
        ambience*=np.maximum(fade,0)
        sf.write(folder/'ambience.wav',ambience,sr,subtype='PCM_24')
        subprocess.run(['ffmpeg','-y','-v','error','-i',str(folder/'narration.wav'),'-i',str(folder/'ambience.wav'),
                        '-filter_complex','[0:a]loudnorm=I=-17:TP=-2:LRA=9[v];[v][1:a]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.85:level=false[a]',
                        '-map','[a]','-ar','48000','-ac','2','-c:a','pcm_s24le',str(folder/'master.wav')],check=True)
        timeline=dict(language=project['language'],duration=duration,source_duration=project['duration'],anchors=anchors,words=outwords,lines=reviews,
                      mouth_method='Approximate grapheme phases inside ASR word times; not phoneme forced alignment',listening='not_performed')
        (folder/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2),'utf8')
        (folder/'speech-qa.json').write_text(json.dumps(dict(lines=reviews,requires_retry=[r['id'] for r in reviews if r['status']=='needs_retry'],listening='not_performed'),ensure_ascii=False,indent=2),'utf8')
        captions='\n\n'.join(f'{i+1}\n{stamp(r["start"])} --> {stamp(r["end"]-.06)}\n{r["text"]}' for i,r in enumerate(reviews))+'\n'
        (folder/'captions.srt').write_text(captions,'utf8')
        print('TIMELINE',project['id'],duration,flush=True)


if __name__=='__main__':main()
