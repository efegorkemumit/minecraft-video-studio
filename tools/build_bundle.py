"""Package executable studio sources, examples, skills, final videos and test evidence."""
import hashlib
import json
import posixpath
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlparse,unquote
import zipfile
from check_distribution import source_files

ROOT=Path(__file__).resolve().parents[1]

class PageLinks(HTMLParser):
    def __init__(self):super().__init__();self.links=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        self.links.extend(a[k] for k in ['src','href','poster'] if a.get(k))

def main():
    targets=['01-cizgiler-tr-1080x1920','02-kumanda-tr-1080x1920']
    for target in targets:
        qa=json.loads((ROOT/'outputs'/(target+'.qa.json')).read_text('utf8'))
        if qa['technical']!='passed':raise ValueError('Both main films must pass before packaging')
        if hashlib.sha256((ROOT/'outputs'/(target+'.mp4')).read_bytes()).hexdigest()!=qa['sha256']:raise ValueError('Output changed after QA')
    files=set(source_files())
    files.discard(ROOT/'downloads/kit-manifest.json')
    # Keep editable scenes, valid clip caches and audio, but omit thousands of PNG frames.
    for name in ['01-cizgiler','02-kumanda','probe-en','probe-de']:
        lang=name.removeprefix('probe-') if name.startswith('probe-') else 'tr'
        folder=ROOT/'build'/name/'audio'/lang
        if not (folder/'timeline.json').is_file():raise ValueError(f'Missing measured audio cache for {name}; use the full working kit')
        for folder in [ROOT/'build'/name/'review',folder]:
            for path in folder.rglob('*'):
                if path.is_file() and path.suffix in {'.jpg','.json','.srt','.wav'}:files.add(path)
        for group in ['shots','overrides']:
            for folder in (ROOT/'build'/name/group).glob('shot-*'):
                for path in folder.glob('*'):
                    if path.is_file() and path.suffix in {'.blend','.mp4','.png','.json'}:files.add(path)
    out=ROOT/'downloads/minecraft-video-studio-kit.zip';out.parent.mkdir(exist_ok=True)
    partial=out.with_suffix('.partial.zip')
    manifest=[]
    with zipfile.ZipFile(partial,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=4) as archive:
        for path in sorted(files):
            arc=path.relative_to(ROOT).as_posix();data=path.read_bytes()
            if arc=='index.html':
                text=data.decode('utf8').replace('<a class="button secondary" href="https://github.com/efegorkemumit/minecraft-video-studio/releases/latest">Tam çalışma paketini indir ↓</a>','<span>Bu klasör tam çalışma paketidir.</span>').replace('downloads/kit-manifest.json','PACKAGE-MANIFEST.json')
                data=text.encode('utf8')
            elif arc=='SONUC.md':
                data=data.decode('utf8').replace('[Tam çalışma paketi](https://github.com/efegorkemumit/minecraft-video-studio/releases/latest)','Bu klasördeki tam çalışma paketi').encode('utf8')
            archive.writestr('minecraft-video-studio/'+arc,data)
            manifest.append(dict(path=arc,bytes=len(data),sha256=hashlib.sha256(data).hexdigest()))
        archive.writestr('minecraft-video-studio/PACKAGE-MANIFEST.json',json.dumps(manifest,ensure_ascii=False,indent=2))
    with zipfile.ZipFile(partial) as archive:
        bad=archive.testzip()
        if bad:raise ValueError(f'Corrupt zip entry {bad}')
        names=set(archive.namelist());checked=0
        for relative in ['index.html','codex/kurulum.html','claude/kurulum.html']:
            full='minecraft-video-studio/'+relative;parser=PageLinks();parser.feed(archive.read(full).decode('utf8'))
            for link in parser.links:
                u=urlparse(link)
                if u.scheme or not u.path:continue
                target=posixpath.normpath(posixpath.join(posixpath.dirname(full),unquote(u.path)))
                if target not in names:raise ValueError(f'Broken packaged link: {relative} -> {link}')
                checked+=1
    partial.replace(out)
    report=dict(file=out.name,bytes=out.stat().st_size,sha256=hashlib.sha256(out.read_bytes()).hexdigest(),entries=len(manifest),archive_crc='passed',packaged_html_links=checked,
                includes='Source renderer, CLI, voices, two projects, editable Blender scenes, rendered scene caches, audio tracks, skills, documentation, final videos and test evidence',
                excludes='Blender binary, TTS/ASR runtimes and model weights, full frame cache, one-hour repeated stress MP4',
                clean_machine_installation='not_tested')
    (ROOT/'downloads/kit-manifest.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf8');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
