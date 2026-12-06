"""Validate portable source delivery without requiring model weights or Blender."""
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile
from project_checks import load_project

ROOT = Path(__file__).resolve().parents[1]
SOURCE_DIRS = ['engine', 'tools', 'episodes', 'examples', 'assets', 'references', 'codex', 'claude', 'site', 'outputs', 'inspection', 'docs', 'tests/results', 'downloads']


def source_files():
    files = {p for p in ROOT.iterdir() if p.is_file() and p.suffix in {'.md', '.py', '.html', '.txt', '.json'} and not p.name.startswith('runtime.local')}
    for name in ['.gitignore', '.gitattributes']:
        if (ROOT / name).is_file():
            files.add(ROOT / name)
    for folder in SOURCE_DIRS:
        for path in (ROOT / folder).rglob('*'):
            if not path.is_file() or '__pycache__' in path.parts or path.suffix in {'.pyc', '.log'}:
                continue
            # The new feature film and its nine Shorts ship as a release asset,
            # avoiding large binary history in ordinary Git clones and the v0.1 kit.
            if folder == 'outputs' and path.suffix == '.mp4' and (path.name.startswith('sise-') or 'satamadigim-sise' in path.parts):
                continue
            if folder == 'tests/results' and path.suffix not in {'.json', '.jpg'}:
                continue
            if folder == 'downloads' and not path.name.endswith(('-codex.zip', '-claude.zip', '-manifest.json', '.manifest.json')):
                continue
            files.add(path)
    return sorted(files)


def main():
    files = source_files()
    for path in files:
        assert path.stat().st_size < 100 * 1024 * 1024, f'Oversized Git file: {path}'
        if path.suffix == '.py':
            ast.parse(path.read_text('utf-8-sig'), filename=str(path))
        if path.suffix == '.json':
            json.loads(path.read_text('utf-8-sig'))
    projects = list((ROOT / 'episodes').rglob('project.json')) + list((ROOT / 'examples').rglob('project.json'))
    for project in projects:
        load_project(project)
    films = []
    for slug in ['01-cizgiler', '02-kumanda']:
        stem = f'{slug}-tr-1080x1920'
        qa = json.loads((ROOT / 'outputs' / (stem + '.qa.json')).read_text('utf8'))
        digest = hashlib.sha256((ROOT / 'outputs' / (stem + '.mp4')).read_bytes()).hexdigest()
        assert digest == qa['sha256'] and qa['full_decode'] and qa['technical'] == 'passed'
        films.append({'id': slug, 'sha256': digest})
    release_media=[]
    feature=ROOT/'outputs/satamadigim-sise/satamadigim-sise-tr-1280x720.mp4'
    if feature.exists():
        for path in [feature,*[ROOT/'outputs/satamadigim-sise/shorts'/f'part-{i:02}.mp4' for i in range(1,10)]]:
            qa=json.loads(path.with_suffix('.qa.json').read_text('utf8'))
            digest=hashlib.sha256(path.read_bytes()).hexdigest()
            assert qa['technical']=='passed' and qa['full_decode'] and digest==qa['sha256']
            release_media.append({'file':path.relative_to(ROOT).as_posix(),'sha256':digest})
    for item in json.loads((ROOT / 'references/manifest.json').read_text('utf8')):
        assert hashlib.sha256((ROOT / item['file']).read_bytes()).hexdigest() == item['sha256']
    for platform in ['codex', 'claude']:
        skill = ROOT / platform / 'skills/minecraft-video-studio'
        with zipfile.ZipFile(ROOT / 'downloads' / f'minecraft-video-studio-{platform}.zip') as archive:
            assert archive.testzip() is None
            expected = {'minecraft-video-studio/' + p.relative_to(skill).as_posix(): p for p in skill.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc'}
            assert set(archive.namelist()) == set(expected)
            for name, path in expected.items():
                assert archive.read(name) == path.read_bytes().replace(b'\r\n', b'\n'), name
    if (ROOT / '.git').exists():
        tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
        assert not any(p.startswith(('build/', '.runtime/', 'tests/artifacts/', '.agents/', '.claude/')) or Path(p).name.startswith('runtime.local') or p.endswith('-kit.zip') for p in tracked if p)
    report = {'status': 'passed', 'scope': 'Source distribution, syntax, projects, available delivered media hashes and skill archive contents; no new render or listening', 'source_files': len(files), 'source_bytes': sum(p.stat().st_size for p in files), 'projects': len(projects), 'films': films, 'release_media': release_media}
    (ROOT / 'tests/results/distribution.json').write_text(json.dumps(report, indent=2), 'utf8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
