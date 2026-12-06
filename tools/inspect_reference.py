"""Inspect a supplied local reference without changing it or downloading models."""
import argparse
import hashlib
import json
import math
import subprocess
import sys
from pathlib import Path

import cv2
from PIL import Image, ImageDraw


def inspect(source, output, runtime, interval=1.5):
    output.mkdir(parents=True, exist_ok=True)
    probe = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_format', '-show_streams', '-of', 'json', str(source)]))
    probe['source_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
    (output / 'probe.json').write_text(json.dumps(probe, indent=2, ensure_ascii=False), 'utf8')
    result = subprocess.run(['ffmpeg', '-v', 'error', '-xerror', '-i', str(source), '-f', 'null', '-'], capture_output=True, text=True)
    (output / 'decode.json').write_text(json.dumps({'exit_code': result.returncode, 'full_decode': result.returncode == 0, 'stderr': result.stderr}, indent=2), 'utf8')
    cap = cv2.VideoCapture(str(source))
    count = math.ceil(float(probe['format']['duration']) / interval)
    for page in range(math.ceil(count / 16)):
        sheet = Image.new('RGB', (960, 1800), '#17202a')
        draw = ImageDraw.Draw(sheet)
        for j in range(16):
            index = page * 16 + j
            if index >= count:
                break
            t = index * interval
            cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
            ok, frame = cap.read()
            if not ok:
                raise RuntimeError(f'Cannot read {t}')
            im = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
            im.thumbnail((240, 426))
            x, y = j % 4 * 240, j // 4 * 450
            sheet.paste(im, (x, y + 24))
            draw.text((x + 8, y + 4), f'{t:05.1f}s', fill='white')
        sheet.save(output / f'visual-{page + 1}.jpg', quality=91)
    cap.release()
    print('Visual and technical inspection generated.', flush=True)
    if runtime:
        config = json.loads(runtime.read_text('utf8'))['asr']
        sys.path.insert(0, config['deps'])
        from faster_whisper import WhisperModel
        model = WhisperModel('small', device='cpu', compute_type='int8', cpu_threads=4, download_root=config['models'], local_files_only=True)
        segments, info = model.transcribe(str(source), language='tr', word_timestamps=True, beam_size=5, condition_on_previous_text=False)
        rows = []
        for seg in segments:
            rows.append({'start': seg.start, 'end': seg.end, 'text': seg.text, 'words': [{'start': w.start, 'end': w.end, 'word': w.word, 'probability': w.probability} for w in seg.words or []]})
            print(f'{seg.start:.2f} {seg.text}', flush=True)
        (output / 'transcript.asr.json').write_text(json.dumps({'status': 'automatic_unreviewed', 'model': 'faster-whisper small', 'language': info.language, 'segments': rows}, ensure_ascii=False, indent=2), 'utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--runtime', type=Path)
    parser.add_argument('--interval', type=float, default=1.5)
    args = parser.parse_args()
    inspect(args.source, args.output, args.runtime, args.interval)
