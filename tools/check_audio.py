"""Measure actual final mix waveforms; this is explicitly not a listening review."""
import json
from pathlib import Path
import numpy as np
import audio_io

ROOT=Path(__file__).resolve().parents[1]

def main():
    results={}
    for name,lang in [('01-cizgiler','tr'),('02-kumanda','tr'),('probe-en','en'),('probe-de','de')]:
        folder=ROOT/'build'/name/'audio'/lang
        wave,sr=audio_io.read(folder/'master.wav',dtype='float32');timeline=json.loads((folder/'timeline.json').read_text('utf8'))
        duration=len(wave)/sr;peak=float(abs(wave).max());finite=bool(np.isfinite(wave).all());clipped=int(np.count_nonzero(abs(wave)>=.9999))
        assert finite and clipped==0 and abs(duration-timeline['duration'])<.001
        qa=json.loads((folder/'speech-qa.json').read_text('utf8'))
        results[name]=dict(duration=duration,sample_rate=sr,channels=wave.shape[1] if wave.ndim>1 else 1,sample_peak_dbfs=round(float(20*np.log10(max(1e-12,peak))),2),
                           clipped_samples=clipped,finite=finite,asr_retry=qa['requires_retry'],listening='not_performed')
    (ROOT/'tests/results/audio-machine.json').write_text(json.dumps(results,indent=2),'utf8');print(json.dumps(results,indent=2))

if __name__=='__main__':main()
