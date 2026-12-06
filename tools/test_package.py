"""Exercise cached assembly after unpacking the delivery kit into a separate directory."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import zipfile

ROOT=Path(__file__).resolve().parents[1]


def main():
    archive=ROOT/'downloads/minecraft-video-studio-kit.zip'
    destination=(ROOT/'tests/artifacts'/f'package-{time.time_ns()}').resolve()
    destination.mkdir(parents=True)
    with zipfile.ZipFile(archive) as z:
        for member in z.namelist():
            path=(destination/member).resolve()
            if destination not in path.parents:raise ValueError('Unsafe archive path')
        z.extractall(destination)
    project=destination/'minecraft-video-studio'
    assert not (project/'runtime.local.json').exists()
    rows=[]
    for name in ['01-cizgiler','02-kumanda']:
        stem=f'{name}-tr-1080x1920'
        delivered=json.loads((ROOT/'outputs'/(stem+'.qa.json')).read_text('utf8'))
        began=time.time()
        result=subprocess.run([sys.executable,str(project/'studio.py'),'assemble',name,'--samples','96'],cwd=project,capture_output=True,text=True)
        if result.returncode:raise RuntimeError(result.stdout+'\n'+result.stderr)
        qa=json.loads((project/'outputs'/(stem+'.qa.json')).read_text('utf8'))
        assert qa['technical']=='passed' and qa['full_decode']
        assert qa['sha256']==delivered['sha256'], 'Reassembled output differs from delivered file'
        rows.append(dict(project=name,sha256=qa['sha256'],same_output=True,seconds=round(time.time()-began,2)))
    report=dict(status='passed',scope='Both films reassembled from the unpacked kit in a different folder on this same Windows machine, with no runtime.local.json. Existing system Python and FFmpeg were used.',
                new_machine_tts_or_render_installation='not_tested',listening='not_performed',
                source_archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),extracted_to=project.relative_to(ROOT).as_posix(),films=rows)
    (ROOT/'tests/results/package.json').write_text(json.dumps(report,indent=2),'utf8')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
