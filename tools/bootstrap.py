"""Configure existing local runtimes and optionally install verified portable Blender."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
VERSION='4.5.17'
URL=f'https://download.blender.org/release/Blender4.5/blender-{VERSION}-windows-x64.zip'
SHA256='282b9bfc14065d6341c0d70d83992f80bde09d99e0099bff260c94bbec93803d'

def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['blender','tts-python','tts-models','asr-python','asr-deps','asr-models']:p.add_argument('--'+name,type=Path)
    p.add_argument('--download-blender',action='store_true')
    args=p.parse_args();target=ROOT/'runtime.local.json'
    cfg=json.loads(target.read_text('utf-8-sig')) if target.exists() else dict(tts=dict(variant='v3',revision='5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18'),asr={})
    for engine in ['tts','asr']:
        cfg.setdefault(engine,{})
        for key in ['python','models','deps']:
            value=getattr(args,engine+'_'+key,None)
            if value:cfg[engine][key]=value.resolve().as_posix()
    for name in ['ffmpeg','ffprobe']:
        if shutil.which(name):cfg[name]=shutil.which(name)
    if args.blender:cfg['blender']=args.blender.resolve().as_posix()
    installed=ROOT/'.runtime'/f'blender-{VERSION}-windows-x64'/'blender.exe'
    if args.download_blender and not installed.is_file():
        folder=(ROOT/'.runtime').resolve();folder.mkdir(exist_ok=True)
        archive=folder/f'blender-{VERSION}-windows-x64.zip'
        if not archive.exists():
            partial=archive.with_suffix('.partial.zip');urllib.request.urlretrieve(URL,partial);partial.replace(archive)
        if hashlib.sha256(archive.read_bytes()).hexdigest()!=SHA256:raise ValueError('Blender SHA256 mismatch; no extraction performed')
        with zipfile.ZipFile(archive) as package:
            for item in package.infolist():
                path=(folder/item.filename).resolve()
                if not path.is_relative_to(folder):raise ValueError('Unsafe archive member')
            package.extractall(folder)
        (folder/'blender-source.json').write_text(json.dumps(dict(version=VERSION,url=URL,sha256=SHA256,verified=True),indent=2),'utf8')
    if installed.is_file() and not args.blender:cfg['blender']=installed.as_posix()
    if target.exists():
        backup=target.with_suffix('.previous.json')
        if not backup.exists():shutil.copyfile(target,backup)
    target.write_text(json.dumps(cfg,indent=2),'utf8')
    print(target)
    raise SystemExit(subprocess.call([sys.executable,str(ROOT/'studio.py'),'doctor'],cwd=ROOT))

if __name__=='__main__':main()
