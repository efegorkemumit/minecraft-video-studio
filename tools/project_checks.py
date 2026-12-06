"""Shared read-only validation for projects, measured audio and render provenance."""
import bisect
import hashlib
import json
import math
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
PLACES={'town','clocktown','kitchen','living','classroom','mirror','bathroom','hall','stairs','bedroom','shed','yard','exterior'}
CAMERAS={'close','forehead','medium','wide','two','group','side','food','mirror','mirror_detail','crawl','run','house','aerial','tv','note','hands','bed','bed_close','window','door','door_close','clock','stairs','monster','monster_close'}
ACTORS={'boy','boy2','pajamas','mother','nightmother','father','grandpa','grandma','teacher','realtor','orange','phone','friend','driver','shadow','none'}
ACTIONS={'still','talk','gesture','question','determined','call','wave','panic','rub','phone','read','write','eat','inspect_remote','shrug','deny','nervous','walk','run','descend','crawl','block','cheer','hug','give_note','give_remote','press_remote','hold_hand','silence','cry','lock','knock','reach','grow','wake','sit_up','worried','sad','relieved','shocked','confused','smile','uncanny_smile','count','remote','take_remote','tired'}

def voice_for_line(project,line):
    """Resolve an explicit cast, or retain the legacy single-voice contract."""
    if 'voices' in project:
        speaker=line.get('speaker')
        if speaker not in project['voices']:
            raise ValueError(f'Unknown or missing speaker: {line["id"]}: {speaker}')
        return project['voices'][speaker]
    if 'speaker' in line:
        raise ValueError('A speaker requires a voices cast')
    return project['voice']

def load_project(path):
    project=json.loads(Path(path).read_text('utf-8-sig'))
    if project.get('schema_version')!=1:raise ValueError('Unsupported schema_version')
    if not re.fullmatch(r'[a-z0-9][a-z0-9-]{0,79}',project['id']):raise ValueError('id must be a safe unique slug')
    if project['language'] not in {'tr','en','de'}:raise ValueError('Supported languages: tr, en, de')
    if project['fps'] not in {24,25,30,50,60}:raise ValueError('Unsupported fps')
    if not math.isfinite(project['duration']) or project['duration']<=0:raise ValueError('Invalid duration')
    for field in ['width','height']:
        n=project[field]
        if not isinstance(n,int) or n<64 or n%2:raise ValueError('Dimensions must be even integers >=64')
    for collection in ['shots','narration']:
        if not project[collection]:raise ValueError(f'Empty {collection}')
        ids=[s['id'] for s in project[collection]]
        if len(ids)!=len(set(ids)) or any(not re.fullmatch(r'[a-z0-9-]+',i) for i in ids):raise ValueError(f'Invalid {collection} ids')
    cursor=0
    for shot in project['shots']:
        if abs(shot['start']-cursor)>1e-5 or shot['end']<=shot['start']:raise ValueError(f'Gap/overlap: {shot["id"]}')
        cursor=shot['end']
        if shot['place'] not in PLACES or shot['camera'] not in CAMERAS or shot['action'] not in ACTIONS:raise ValueError(f'Unknown scene preset: {shot["id"]}')
        if not shot['actors'] or any(a['kind'] not in ACTORS for a in shot['actors']):raise ValueError('Unknown actor')
        if 'line_reveal' in shot and not 0<=shot['line_reveal']<shot['end']-shot['start']:raise ValueError('Line reveal outside shot')
    if abs(cursor-project['duration'])>1e-5:raise ValueError('Shot coverage must equal source duration')
    starts=[line['start'] for line in project['narration']]
    if starts!=sorted(set(starts)) or starts[0]<0 or starts[-1]>=cursor:raise ValueError('Narration time grid is invalid')
    if any(not line['text'].strip() for line in project['narration']):raise ValueError('Empty narration')
    if 'voices' in project:
        if not isinstance(project['voices'],dict) or not project['voices']:raise ValueError('Empty or invalid voices cast')
        for speaker in project['voices']:
            if not re.fullmatch(r'[a-z0-9][a-z0-9-]*',speaker):raise ValueError('Invalid speaker id')
    for line in project['narration']:
        voice=voice_for_line(project,line)
        if not (ROOT/voice['reference']).is_file():raise ValueError('Missing voice reference')
        if not isinstance(voice['seed'],int):raise ValueError('Voice seed must be an integer')
    return project

def map_time(t,anchors):
    a=[p[0] for p in anchors];b=[p[1] for p in anchors]
    i=min(len(a)-2,max(0,bisect.bisect_right(a,t)-1))
    ratio=(t-a[i])/max(1e-8,a[i+1]-a[i])
    return b[i]+ratio*(b[i+1]-b[i])

def check_audio(project,timeline):
    if timeline['language']!=project['language']:raise ValueError('Audio language differs')
    rows=timeline['lines']
    if [(r['id'],r['text']) for r in rows]!=[(r['id'],r['text']) for r in project['narration']]:raise ValueError('Stale narration: run speech and audio again')
    failed=[r['id'] for r in rows if r['status']!='machine_match']
    if failed:raise ValueError(f'Speech requires repair: {failed}')
    for row,line in zip(rows,project['narration']):
        raw=ROOT/'build'/project['id']/'audio'/project['language']/'raw'/(row['id']+'.wav')
        if hashlib.sha256(raw.read_bytes()).hexdigest()!=row['raw_sha256']:raise ValueError('Audio changed since measured timeline')
        metadata=json.loads(raw.with_suffix('.json').read_text('utf8'))
        reference=ROOT/voice_for_line(project,line)['reference']
        if 'voices' in project and (row.get('speaker')!=line['speaker'] or metadata.get('speaker')!=line['speaker']):
            raise ValueError('Speaker changed: synthesize and measure again')
        if metadata['reference_sha256']!=hashlib.sha256(reference.read_bytes()).hexdigest():raise ValueError('Voice reference changed: synthesize and measure again')
    a=timeline['anchors']
    if any(x[0]>y[0] or x[1]>y[1] for x,y in zip(a,a[1:])):raise ValueError('Nonmonotone audio timeline')
    if abs(a[-1][1]-timeline['duration'])>1e-6:raise ValueError('Timeline end differs from duration')

def render_signature(shot,project,timeline,width,height,samples):
    engine_hash=hashlib.sha256(b''.join(p.read_bytes() for p in sorted((ROOT/'engine').glob('*.py')))).hexdigest()
    if project.get('renderer')=='bottle_story_v1':
        engine_hash=hashlib.sha256((engine_hash+hashlib.sha256((ROOT/'tools/story_renderer.py').read_bytes()).hexdigest()).encode()).hexdigest()
    fps=project['fps'];start=round(map_time(shot['start'],timeline['anchors'])*fps);end=round(map_time(shot['end'],timeline['anchors'])*fps)
    words=[dict(word=w['word'],start=round(w['start']-start/fps,5),end=round(w['end']-start/fps,5)) for w in timeline['words'] if w['end']>=start/fps and w['start']<=end/fps]
    spec=dict(shot=shot,frames=end-start,width=width,height=height,samples=samples,engine=engine_hash,voice=words)
    return hashlib.sha256(json.dumps(spec,sort_keys=True).encode()).hexdigest(),start,end-start
