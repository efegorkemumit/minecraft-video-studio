"""Run the studio in the enclosing project, or at --root PATH."""
import argparse
from pathlib import Path
import subprocess
import sys
p=argparse.ArgumentParser(add_help=False);p.add_argument('--root',type=Path);a,rest=p.parse_known_args()
root=a.root
if root is None:
    root=next((d for d in Path(__file__).resolve().parents if (d/'studio.py').is_file() and (d/'engine').is_dir()),None)
if root is None:raise SystemExit('Use --root PATH to point to the Minecraft Video Studio project.')
root=root.resolve()
raise SystemExit(subprocess.call([sys.executable,str(root/'studio.py'),*rest],cwd=root))
