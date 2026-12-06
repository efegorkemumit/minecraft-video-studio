"""Package the verified feature film and ordered Shorts for the GitHub release."""
import hashlib
import json
import os
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
MEDIA=ROOT/'outputs/satamadigim-sise'
FILM=MEDIA/'satamadigim-sise-tr-1280x720.mp4'
SHORTS=[MEDIA/'shorts'/f'part-{i:02}.mp4' for i in range(1,10)]


def digest(path):
    hasher=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            hasher.update(chunk)
    return hasher.hexdigest()


def main():
    rows=[]
    for index,path in enumerate([FILM,*SHORTS]):
        qa=json.loads(path.with_suffix('.qa.json').read_text('utf8'))
        if qa.get('technical')!='passed' or not qa.get('full_decode') or digest(path)!=qa['sha256']:
            raise ValueError(f'Unverified media: {path}')
        if index and ((qa['width'],qa['height'])!=(1080,1920) or qa['duration']>180 or qa.get('part')!=index):
            raise ValueError(f'Invalid sequential Short: {path}')
        if not index and not 900<=qa['duration']<=1200:
            raise ValueError('Feature length outside 15 to 20 minutes')
        rows.append(dict(file=path.relative_to(ROOT).as_posix(),sha256=qa['sha256'],bytes=path.stat().st_size,duration=qa['duration']))
    files=[FILM,*SHORTS,*[path.with_suffix('.qa.json') for path in [FILM,*SHORTS]],ROOT/'series.html',ROOT/'NOTICES.md',
           ROOT/'episodes/satamadigim-sise/YAYIN-SIRASI.md']
    target=ROOT/'downloads/satamadigim-sise-media.zip';target.parent.mkdir(exist_ok=True)
    partial=target.with_suffix('.partial.zip')
    with zipfile.ZipFile(partial,'w') as archive:
        for path in files:
            compression=zipfile.ZIP_STORED if path.suffix=='.mp4' else zipfile.ZIP_DEFLATED
            archive.write(path,path.relative_to(ROOT).as_posix(),compress_type=compression)
    with zipfile.ZipFile(partial) as archive:
        if archive.testzip() is not None:raise ValueError('Corrupt media archive')
        if set(archive.namelist())!={path.relative_to(ROOT).as_posix() for path in files}:raise ValueError('Wrong archive contents')
    os.replace(partial,target)
    report=dict(status='passed',archive=target.relative_to(ROOT).as_posix(),archive_bytes=target.stat().st_size,
                media=rows,scope='Verified source hashes and ZIP CRC; no upload or playback approval')
    (target.parent/'satamadigim-sise-media.manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n','utf8')
    print(json.dumps(dict(status='passed',archive=report['archive'],archive_bytes=report['archive_bytes'],files=len(rows)),ensure_ascii=False))


if __name__=='__main__':main()
