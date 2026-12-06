"""Small PCM WAV I/O without a second machine-specific audio dependency."""
import wave
import struct
import numpy as np


def read(path,dtype='float32'):
    try:
        with wave.open(str(path),'rb') as wav:
            sr=wav.getframerate();channels=wav.getnchannels();width=wav.getsampwidth();data=wav.readframes(wav.getnframes())
    except wave.Error:
        # Python 3.10 wave cannot read FFmpeg's 24-bit WAVE_FORMAT_EXTENSIBLE.
        with open(path,'rb') as f:
            header=f.read(12)
            if header[:4]!=b'RIFF' or header[8:]!=b'WAVE':raise ValueError('Not a RIFF WAV')
            fmt=None;data=None
            while True:
                chunk=f.read(8)
                if len(chunk)<8:break
                name,length=struct.unpack('<4sI',chunk);payload=f.read(length)
                if len(payload)!=length:raise ValueError('Truncated WAV chunk')
                if length%2:f.read(1)
                if name==b'fmt ':fmt=payload
                if name==b'data':data=payload
            if fmt is None or data is None:raise ValueError('Missing WAV format/data')
            encoding,channels,sr,_,_,bits=struct.unpack('<HHIIHH',fmt[:16])
            if encoding==65534:
                if len(fmt)<40 or fmt[24:40]!=bytes.fromhex('0100000000001000800000aa00389b71'):raise ValueError('Unsupported extensible WAV subtype')
            elif encoding!=1:raise ValueError('Only integer PCM is supported')
            width=bits//8
    if width==2:audio=np.frombuffer(data,dtype='<i2').astype(dtype)/32768
    elif width==3:
        b=np.frombuffer(data,dtype=np.uint8).reshape(-1,3)
        values=b[:,0].astype(np.int32)|(b[:,1].astype(np.int32)<<8)|(b[:,2].astype(np.int32)<<16)
        values=(values ^ 0x800000)-0x800000
        audio=values.astype(dtype)/8388608
    else:raise ValueError(f'Unsupported PCM width {width}')
    return (audio.reshape(-1,channels) if channels>1 else audio),sr


def write(path,audio,sr,subtype='PCM_16'):
    audio=np.asarray(audio)
    channels=audio.shape[1] if audio.ndim==2 else 1
    width=3 if subtype=='PCM_24' else 2
    if width==2:data=(np.clip(audio,-1,.999969)*32768).astype('<i2').tobytes()
    else:
        values=(np.clip(audio,-1,.9999998).ravel()*8388608).astype(np.int32)
        data=np.column_stack([values&255,(values>>8)&255,(values>>16)&255]).astype(np.uint8).tobytes()
    with wave.open(str(path),'wb') as wav:
        wav.setnchannels(channels);wav.setsampwidth(width);wav.setframerate(sr);wav.writeframes(data)
