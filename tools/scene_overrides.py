"""Select explicitly versioned scene corrections without changing unrelated renders."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def recipes(project_path):
    path=Path(project_path).with_name('overrides.json')
    return json.loads(path.read_text('utf8')) if path.exists() else {}

def signature(base_signature,recipe):
    tool_sha=hashlib.sha256((ROOT/'tools/render_overrides.py').read_bytes()).hexdigest()
    return hashlib.sha256(json.dumps(dict(base=base_signature,recipe=recipe,tool=tool_sha),sort_keys=True).encode()).hexdigest()

def select(project_path,project,shot,base_signature):
    rules=recipes(project_path)
    if shot['id'] not in rules:return None
    folder=ROOT/'build'/project['id']/'overrides'/shot['id']
    path=folder/'video.mp4';meta=folder/'render.json'
    if not meta.exists():raise ValueError(f'Missing scene correction {shot["id"]}: render its override first')
    m=json.loads(meta.read_text('utf8'))
    if not m.get('complete') or m['signature']!=signature(base_signature,rules[shot['id']]) or not path.exists():raise ValueError('Stale scene correction')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=m['video_sha256']:raise ValueError('Changed scene correction file')
    if (m['width'],m['height'])!=(project['width'],project['height']):raise ValueError('Correction dimensions differ')
    return path,m
