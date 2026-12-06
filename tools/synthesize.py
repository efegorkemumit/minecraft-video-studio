"""Synthesize cached, versioned lines with the existing free local Chatterbox runtime."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import time
from project_checks import load_project, voice_for_line

os.environ.update(HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1')
ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('projects', nargs='+', type=Path)
    parser.add_argument('--runtime', type=Path, default=ROOT/'runtime.local.json')
    parser.add_argument('--only', help='Comma separated line ids; use with one project')
    parser.add_argument('--only-manifest',type=Path,help='JSON project id to line ids; batch repairs with one model load')
    parser.add_argument('--seed-offset', type=int, default=0)
    args = parser.parse_args()
    cfg = json.loads(args.runtime.read_text('utf-8-sig'))['tts']
    wanted_by_project=json.loads(args.only_manifest.read_text('utf8')) if args.only_manifest else None
    import soundfile as sf
    import torch
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    torch.set_num_threads(4)
    model = ChatterboxMultilingualTTS.from_local(Path(cfg['models']), device='cuda', t3_model=cfg['variant'])
    for project_path in args.projects:
        project = load_project(project_path)
        folder = ROOT/'build'/project['id']/'audio'/project['language']/'raw'
        folder.mkdir(parents=True, exist_ok=True)
        wanted = set(wanted_by_project.get(project['id'],[])) if wanted_by_project is not None else set(args.only.split(',')) if args.only else None
        if wanted_by_project is not None and not wanted:continue
        for i, line in enumerate(project['narration']):
            if wanted and line['id'] not in wanted:
                continue
            profile = voice_for_line(project,line)
            voice = ROOT/profile['reference']
            reference_sha256 = hashlib.sha256(voice.read_bytes()).hexdigest()
            seed = profile['seed'] + i * 17 + args.seed_offset
            target = folder/(line['id']+'.wav')
            metadata = target.with_suffix('.json')
            if not args.seed_offset and metadata.exists():
                previous=json.loads(metadata.read_text('utf8'))
                if (previous.get('text')==line['text'] and previous.get('language')==project['language']
                        and previous.get('reference_sha256')==reference_sha256
                        and previous.get('speaker')==line.get('speaker')):
                    seed=previous['seed']
            spec = dict(text=line['text'], language=project['language'], seed=seed,
                        reference_sha256=reference_sha256,
                        model_revision=cfg['revision'], variant=cfg['variant'],
                        exaggeration=.35, temperature=.55, cfg_weight=0., repetition_penalty=1.75)
            if 'voices' in project:spec['speaker']=line['speaker']
            signature = hashlib.sha256(json.dumps(spec, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            if target.exists() and metadata.exists():
                old = json.loads(metadata.read_text('utf8'))
                if old.get('signature') == signature and old.get('sha256') == hashlib.sha256(target.read_bytes()).hexdigest():
                    print('CACHE', project['id'], line['id'], flush=True)
                    continue
            start = time.time()
            torch.manual_seed(seed)
            audio = model.generate(line['text'], language_id=project['language'], audio_prompt_path=str(voice),
                                   exaggeration=.35, cfg_weight=0., temperature=.55, repetition_penalty=1.75).squeeze().detach().cpu().numpy()
            partial = target.with_suffix('.partial.wav')
            sf.write(partial, audio, model.sr, subtype='PCM_16')
            partial.replace(target)
            metadata.write_text(json.dumps(dict(**spec, signature=signature, sha256=hashlib.sha256(target.read_bytes()).hexdigest(),
                                               duration=len(audio)/model.sr, elapsed=time.time()-start), ensure_ascii=False, indent=2), 'utf8')
            print('DONE', project['id'], line['id'], round(len(audio)/model.sr,2), 'seconds', flush=True)


if __name__ == '__main__':
    main()
