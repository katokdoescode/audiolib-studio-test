# utils/audio.py
from typing import List
import numpy as np
import soundfile as sf
from pydub import AudioSegment
import pyloudnorm as pyln

def _to_audiosegment(wav: np.ndarray, sr: int) -> AudioSegment:
    wav16 = np.int16(np.clip(wav, -1.0, 1.0) * 32767.0)
    return AudioSegment(
        wav16.tobytes(), frame_rate=sr, sample_width=2, channels=1
    )

def crossfade_concat(pieces: List[np.ndarray], crossfade_ms: int, sample_rate: int) -> np.ndarray:
    if not pieces:
        return np.zeros(1, dtype=np.float32)
    seg = _to_audiosegment(pieces[0], sample_rate)
    for p in pieces[1:]:
        seg_next = _to_audiosegment(p, sample_rate)
        seg = seg.append(seg_next, crossfade=crossfade_ms)
    # Вернём в float32 [-1..1]
    arr = np.array(seg.get_array_of_samples()).astype(np.int16).astype(np.float32) / 32767.0
    return arr

def normalize_lufs(wav: np.ndarray, sr: int, target_lufs: float = -20.0) -> np.ndarray:
    meter = pyln.Meter(sr)
    loudness = meter.integrated_loudness(wav)
    gain = target_lufs - loudness
    wav_norm = pyln.normalize.loudness(wav, loudness, target_lufs)
    # Клиппинг-сафети
    wav_norm = np.clip(wav_norm, -0.999, 0.999).astype(np.float32)
    return wav_norm

def save_wav(path: str, wav: np.ndarray, sr: int):
    sf.write(path, wav, sr, subtype="PCM_16")
