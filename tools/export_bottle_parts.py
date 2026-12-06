"""Assemble selected completed chapters and export their sequential vertical parts."""
import argparse
from pathlib import Path
import subprocess
import sys

from finish_bottle_series import shorts

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chapters',required=True,help='Comma-separated one-based chapter numbers')
    args=parser.parse_args()
    for number in [int(x) for x in args.chapters.split(',')]:
        if not 1<=number<=9:raise ValueError(number)
        project=ROOT/'episodes/satamadigim-sise'/f'{number:02}'/'project.json'
        subprocess.run([sys.executable,'studio.py','assemble',str(project),'--samples','16'],cwd=ROOT,check=True)
        source=ROOT/'outputs'/f'sise-{number:02}-tr-tr-1280x720.mp4'
        shorts(number,source)


if __name__=='__main__':main()
