"""Prepare the two supplied reference reconstructions; this is not a story generator."""
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VOICE_SOURCE = ROOT/'assets/voices/eren.tr.wav'


def actor(kind, x=0, y=0, **kw):
    return dict(kind=kind, x=x, y=y, **kw)


def shot(t, place, kind='boy', camera='medium', action='talk', **kw):
    return dict(start=t, place=place, actors=kw.pop('actors', [actor(kind)]), camera=camera, action=action, **kw)


def write_episode(index, slug, title, reference, corrections, shots):
    local=ROOT/'references'/Path(reference).name
    if local.exists():reference=local.relative_to(ROOT).as_posix()
    source = ROOT / 'inspection' / f'reference-{index:03}'
    rows = json.loads((source / 'transcript.asr.json').read_text('utf8'))['segments']
    for i, row in enumerate(rows):
        row['text'] = corrections.get(i, row['text'].strip())
        row['text'] = row['text'].replace("12'ye",'on ikiye').replace("12'yi",'on ikiyi').replace("12'de",'on ikide').replace('312','üç yüz on iki')
    # Keep breaths and natural sentence groups; preserve the source time grid.
    groups = []
    group = None
    for row in rows:
        if group and (len((group['text'] + ' ' + row['text']).split()) > 23 or row['start'] - group['end'] > .9):
            groups.append(group)
            group = None
        if group is None:
            group = dict(start=row['start'], end=row['end'], text=row['text'])
        else:
            group['end'] = row['end']
            group['text'] += ' ' + row['text']
        if len(group['text'].split()) >= 13:
            groups.append(group)
            group = None
    if group:
        groups.append(group)
    duration = float(json.loads((source / 'probe.json').read_text('utf8'))['format']['duration'])
    for i, group in enumerate(groups):
        group['id'] = f'line-{i+1:03}'
        group['slot_end'] = groups[i+1]['start'] - .08 if i+1 < len(groups) else duration - .25
    for i, s in enumerate(shots):
        s['id'] = f'shot-{i+1:03}'
        s['end'] = shots[i+1]['start'] if i+1 < len(shots) else duration
    project = dict(schema_version=1, id=slug, title=title, language='tr',
                   fps=30, width=1080, height=1920, duration=duration,
                   source_reference=reference, source_sha256=json.loads((source/'probe.json').read_text('utf8'))['source_sha256'],
                   voice=dict(id='eren', reference='assets/voices/eren.tr.wav', engine='chatterbox-v3', seed=731),
                   narration=groups, shots=shots,
                   checks=dict(technical='pending', visual='pending', listening='not_performed'),
                   adaptation='Same supplied story and shot order; new synthetic Turkish narration; no automatic publication.')
    folder = ROOT / 'episodes' / slug
    folder.mkdir(parents=True, exist_ok=True)
    (folder/'project.json').write_text(json.dumps(project, ensure_ascii=False, indent=2), 'utf8')
    (folder/'script.tr.txt').write_text('\n\n'.join(g['text'] for g in groups), 'utf8')


def main():
    (ROOT/'assets/voices').mkdir(parents=True, exist_ok=True)
    if not VOICE_SOURCE.is_file():raise FileNotFoundError('Packaged synthetic voice reference is missing')
    one = [
      shot(0,'town','grandpa','medium',lines=5),
      shot(1.55,'town','grandpa','medium',lines=85),
      shot(2.40,'town','orange','close','rub',lines=1,bubble='Bugün topladım!'),
      shot(4.80,'town','grandpa','medium',lines=85,label='4.000 ÇİZGİ',seated=True),
      shot(6.65,'town','grandpa','forehead',lines=85,scan=True),
      shot(8.25,'classroom','teacher','close','gesture'),
      shot(10.55,'town','realtor','medium','nervous',lines=28),
      shot(12.65,'living','phone','wide','phone',seated=True,bubble='Yoldayım!',lines=3),
      shot(16.65,'town','boy','medium','shrug',label='0 ÇİZGİ'),
      shot(19.65,'classroom','teacher','medium','gesture',bubble='Ödevin nerede?'),
      shot(21.95,'kitchen','mother','medium','talk',lines=72,label='312 ÇİZGİ'),
      shot(24.30,'mirror','mother','mirror','count',lines=72,reflection_lines=72,label='312'),
      shot(25.75,'kitchen','boy','side','walk',actors=[actor('boy',-.8,0),actor('mother',.7,1.2,lines=0)]),
      shot(27.0,'kitchen','mother','close',lines=0,label='0 ÇİZGİ'),
      shot(28.35,'kitchen','father','medium','read',seated=True),
      shot(29.50,'kitchen','father','food','eat',seated=True),
      shot(31.65,'kitchen','mother','two','call',actors=[actor('mother',-.75,0),actor('boy',.85,-.15,seated=True)]),
      shot(33.85,'mirror','mother','mirror','smile',lines=0,reflection_lines=0),
      shot(35.10,'mirror','mother','close','uncanny_smile',lines=0),
      shot(36.55,'hall','boy','close','worried'),
      shot(38.1,'bathroom','none','mirror_detail','still',covered=True),
      shot(40.25,'exterior','none','house','still',night=True),
      shot(41.85,'kitchen','boy','close','question',bubble='Beni seviyor musun?'),
      shot(44.55,'kitchen','mother','medium','smile',bubble='Evet.',label='ÇİZGİ YOK',lines=0),
      shot(46.60,'kitchen','boy','medium','question',bubble='Sen benim annem misin?'),
      shot(50.00,'kitchen','mother','close','uncanny_smile',bubble='Evet.',lines=0,line_reveal=1.9),
      shot(53.65,'mirror','mother','mirror','worried',lines=1,reflection_lines=1),
      shot(55.70,'kitchen','mother','side','block',lines=1),
      shot(57.90,'kitchen','boy','medium','determined'),
      shot(61.0,'kitchen','boy','medium','question',bubble='Annem çatıda mı?'),
      shot(62.35,'kitchen','mother','medium','deny',lines=1,bubble='Hayır.'),
      shot(63.40,'kitchen','boy','medium','question',bubble='Bodrumda mı?'),
      shot(64.65,'kitchen','mother','close','deny',lines=1,bubble='Hayır.'),
      shot(65.65,'kitchen','boy','medium','question',bubble='Bahçedeki kulübede mi?'),
      shot(67.05,'kitchen','mother','close','nervous',lines=1,line_reveal=.45,bubble='Hayır.'),
      shot(69.45,'kitchen','boy','crawl','crawl'),
      shot(70.65,'yard','boy','run','run',night=True),
      shot(71.50,'shed','mother','medium','sad',lines=72,label='312 ÇİZGİ',night=True),
      shot(73.60,'shed','boy','close','relieved',night=True,tear=True),
      shot(75.00,'shed','mother','close','relieved',lines=72,night=True),
      shot(76.50,'kitchen','mother','two','still',actors=[actor('mother',-.7,0,lines=72),actor('boy',.8,0)]),
      shot(78.10,'bathroom','none','mirror_detail','still',covered=False,towel_floor=True),
      shot(79.65,'bathroom','mother','mirror','worried',lines=72,reflection_lines=1,extra_boy=True),
      shot(82.40,'bathroom','mother','close','uncanny_smile',lines=1,label='1 ÇİZGİ'),
      shot(83.90,'bathroom','mother','two','hug',actors=[actor('mother',-.28,.3,lines=72),actor('boy',.18,-.16)]),
      shot(85.15,'bathroom','mother','medium','question',lines=72,bubble='Beni merak ettin mi?'),
      shot(86.80,'bathroom','boy','medium','shrug',tear=True,bubble='Hiç.'),
      shot(89.20,'bathroom','boy','close','sad',lines=0,line_reveal=.25,tear=True),
    ]
    corrections1 = {0:'Bu kasabada kim yalan söylerse alnında bir çizgi çıkıyor ve o çizgi bir daha silinmiyor.',2:'Uzaktan barkod gibi görünüyor.',6:'Çünkü evden çıkmadığın alnından belli oluyor.',13:'Babam fark etmedi bile.',15:'Annem bana adımla soyadımla seslendi.',27:'Ve alnında ilk çizgisi çıktı.',35:'Bahçedeki kulübede mi? Hayır.',46:'Ağlamamak için omuzlarımı hafifçe kaldırdım.',48:'İlk çizgim öyle çıktı.'}
    write_episode(1,'01-cizgiler','Alnındaki Çizgiler',r'references/ssstik.io_1796497796984.mp4',corrections1,one)
    two = [
      shot(0,'town','friend','medium','talk',remote=True,actors=[actor('friend',0,0),actor('father',1.35,1.0)]),
      shot(1.55,'town','friend','two','remote',actors=[actor('teacher',-.8,-.2,remote=True),actor('friend',.8,.4,mute=True)]),
      shot(2.80,'town','driver','two','remote',actors=[actor('father',-.8,-.3,remote=True),actor('driver',.8,.4)]),
      shot(4.10,'clocktown','driver','medium','talk',mute=True),
      shot(5.70,'clocktown','driver','clock','still',mute=False),
      shot(6.40,'living','father','two','cheer',actors=[actor('mother',-.95,-.1,remote=True),actor('father',.8,.5,seated=True,mute=True)]),
      shot(8.20,'classroom','friend','side','talk',seated=True,mute=True,remote_foreground=True),
      shot(10.50,'living','grandma','medium','remote',seated=True,remote=True),
      shot(12.55,'living','none','tv','still',tv_mute=True),
      shot(14.35,'living','boy2','medium','inspect_remote',seated=True,remote=True),
      shot(16.10,'bedroom','pajamas','bed','wake'),
      shot(17.05,'kitchen','boy2','medium','wave',bubble='Günaydın!'),
      shot(18.50,'kitchen','father','medium','read',seated=True),
      shot(20.05,'town','boy2','two','question',actors=[actor('boy2',-.8,0),actor('driver',.9,.2)]),
      shot(21.70,'classroom','boy2','two','question',actors=[actor('boy2',-.65,0,seated=True),actor('friend',.7,.1,seated=True)]),
      shot(23.10,'town','boy2','medium','worried',mute=True,crowd=True),
      shot(26.45,'town','mother','group','tired',actors=[actor('father',-1.2,.35,tired=True),actor('mother',0,0,tired=True),actor('friend',1.2,.35,tired=True)]),
      shot(28.45,'hall','father','side','lock',tired=True),
      shot(30.35,'kitchen','mother','two','give_note',actors=[actor('mother',-.75,0,tired=True),actor('boy2',.8,0)]),
      shot(32.50,'kitchen','none','note','still',note='12 olmadan\nuyu'),
      shot(34.65,'exterior','none','house','still',night=True),
      shot(36.05,'bedroom','pajamas','bed','worried',night=True,clock=True),
      shot(38.15,'hall','none','door','still',night=True,shadow=True),
      shot(39.50,'hall','none','door_close','still',night=True,shadow=True,bubble='Anne, kapıyı aç!'),
      shot(41.75,'bedroom','pajamas','bed_close','shocked',night=True),
      shot(43.0,'bedroom','pajamas','bed','sit_up',night=True),
      shot(44.25,'exterior','shadow','monster','knock',night=True,particles=True),
      shot(47.65,'hall','mother','side','lock',night=True,mute=True,shadow=True),
      shot(49.70,'hall','none','clock','still',night=True),
      shot(51.25,'exterior','none','house','still',night=True),
      shot(52.70,'stairs','pajamas','stairs','descend',night=True),
      shot(54.0,'hall','pajamas','medium','panic',night=True,bubble='Anne açma! Ben buradayım!'),
      shot(57.0,'hall','none','door_close','still',night=True,shadow=True,bubble='Anne açma! Ben buradayım!'),
      shot(59.20,'hall','nightmother','close','confused',night=True,shadow=True),
      shot(61.50,'hall','pajamas','side','take_remote',night=True,remote=True),
      shot(63.50,'hall','pajamas','two','give_remote',night=True,actors=[actor('nightmother',-.75,0),actor('pajamas',.75,-.3,remote=True)],shadow=True),
      shot(65.80,'hall','nightmother','hands','press_remote',night=True,actors=[actor('nightmother',-.7,0,remote=True),actor('pajamas',.7,-.3)],shadow=True),
      shot(68.45,'hall','nightmother','two','silence',night=True,actors=[actor('nightmother',-.7,0,remote=True),actor('pajamas',.7,-.3,mute=True)],shadow=True),
      shot(70.65,'hall','nightmother','close','worried',night=True,remote=True,shadow=True),
      shot(72.70,'hall','pajamas','close','cry',night=True,mute=True,tear=True),
      shot(74.55,'hall','nightmother','two','hold_hand',night=True,actors=[actor('nightmother',-.65,0,remote=True),actor('pajamas',.65,0)],shadow=True),
      shot(77.35,'kitchen','grandma','medium','write',seated=True),
      shot(79.70,'town','driver','medium','talk',mute=True,particles=True),
      shot(81.50,'town','friend','wide','talk',mute=True,crowd=True,particles=True),
      shot(83.20,'town','none','aerial','still',particles=True),
      shot(85.75,'exterior','shadow','monster','grow',night=True,particles=True),
      shot(87.90,'exterior','shadow','monster_close','reach',night=True),
      shot(89.70,'exterior','shadow','monster','still',night=True,particles=True),
      shot(91.85,'bedroom','pajamas','window','still',night=True,shadow=True,particles=True),
      shot(93.40,'bedroom','none','clock','still',night=True),
      shot(94.65,'bedroom','nightmother','bed','remote',night=True,actors=[actor('pajamas',0,0,lying=True,mute=True),actor('nightmother',-.8,-.5,remote=True)]),
      shot(97.45,'bedroom','none','window','still',night=True,shadow=True,bubble='Anne...'),
      shot(99.55,'bedroom','pajamas','bed','hold_hand',night=True,actors=[actor('pajamas',.3,0,lying=True),actor('nightmother',-.5,0,lying=True,remote=True)]),
      shot(101.20,'exterior','shadow','monster','grow',night=True),
    ]
    corrections2 = {1:'Günde bir kere birine doğrultup basıyorsun.',5:'Babaannem de kimseyi bulamazsa televizyondaki adama basıyor.',13:'Bütün kasaba beni sessize almıştı.',16:'Kapılara yeni kilit takıyorlardı.',18:'On iki olmadan uyu, yazıyordu.',19:'Ta ki o geceye kadar.',33:'Annem bir bana, bir kapıya baktı. Eli kilidin üzerindeydi.',39:'Ama kapıyı bıraktı. Çünkü elini ben tutuyordum.',40:'Sabah babaannem kağıda her şeyi yazdı.',46:'Şimdi her gece on ikide annem beni sessize alıyor, sonra gelip yanıma yatıyor.'}
    write_episode(2,'02-kumanda','Sessize Alınan Kasaba',r'references/ssstik.io_1796499007996.mp4',corrections2,two)
    print('Prepared two projects with synthetic voice identity and shot timelines.')


if __name__ == '__main__':
    import sys
    if '--overwrite-initial-projects' not in sys.argv:
        raise SystemExit('Historical initializer: pass --overwrite-initial-projects only in a disposable copy. Final edits will be replaced.')
    main()
