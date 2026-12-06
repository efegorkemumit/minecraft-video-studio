"""Build the two skill-only archives from their canonical source folders."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    (ROOT / 'downloads').mkdir(exist_ok=True)
    for platform in ['codex', 'claude']:
        source = ROOT / platform / 'skills/minecraft-video-studio'
        target = ROOT / 'downloads' / f'minecraft-video-studio-{platform}.zip'
        with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(source.rglob('*')):
                if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
                    # Canonical LF matches Git checkouts on every platform.
                    archive.writestr('minecraft-video-studio/' + path.relative_to(source).as_posix(), path.read_bytes().replace(b'\r\n', b'\n'))
        with zipfile.ZipFile(target) as archive:
            assert archive.testzip() is None
        print(target.name)


if __name__ == '__main__':
    main()
