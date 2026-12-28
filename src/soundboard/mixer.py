"""Pure NumPy audio decoding, resampling, and mixing helpers."""

from pathlib import Path

import numpy as np
import soundfile as sf

TARGET_SAMPLE_RATE = 48000
TARGET_CHANNELS = 2
BLOCK_SIZE = 1024


def to_stereo_float32(samples: np.ndarray) -> np.ndarray:
    """Normalize 1D/2D PCM array to shape (N, 2) float32."""
    arr = np.asarray(samples, dtype=np.float32)
    if arr.ndim == 1:
        return np.column_stack([arr, arr]).astype(np.float32, copy=False)
    if arr.shape[1] == 1:
        return np.repeat(arr, TARGET_CHANNELS, axis=1).astype(np.float32, copy=False)
    if arr.shape[1] > TARGET_CHANNELS:
        return arr[:, :TARGET_CHANNELS].astype(np.float32, copy=False)
    return arr.astype(np.float32, copy=False)


def resample_linear(samples: np.ndarray, src_sr: int, dst_sr: int) -> np.ndarray:
    """Resample 2D stereo array linearly from src_sr to dst_sr."""
    if src_sr <= 0 or dst_sr <= 0 or src_sr == dst_sr or len(samples) == 0:
        return samples
    target_frames = max(1, int(round(len(samples) * (dst_sr / src_sr))))
    src_positions = np.linspace(0.0, len(samples) - 1, num=target_frames, dtype=np.float32)
    base_indices = np.arange(len(samples), dtype=np.float32)
    left = np.interp(src_positions, base_indices, samples[:, 0])
    right = np.interp(src_positions, base_indices, samples[:, 1])
    return np.column_stack([left, right]).astype(np.float32)


def decode_audio_file(path: Path | str) -> np.ndarray:
    """Decode local audio file (.mp3, .wav, .ogg) into 48kHz stereo float32."""
    data, sample_rate = sf.read(str(path), dtype="float32", always_2d=True)
    stereo = to_stereo_float32(data)
    return resample_linear(stereo, int(sample_rate), TARGET_SAMPLE_RATE)


def mix_audio_buffers(
    mic_chunk: np.ndarray,
    sound_chunks: list[tuple[np.ndarray, float]],
    mic_gain: float,
    virtual_gain: float,
    monitor_gain: float,
) -> tuple[np.ndarray, np.ndarray, float]:
    """Mix mic input and active soundboard chunks into virtual and monitor outputs."""
    frames = len(mic_chunk)
    sound_sum = np.zeros((frames, TARGET_CHANNELS), dtype=np.float32)
    for chunk, item_gain in sound_chunks:
        sound_sum += chunk * float(item_gain)

    virtual_raw = (mic_chunk * float(mic_gain)) + (sound_sum * float(virtual_gain))
    monitor_raw = sound_sum * float(monitor_gain)

    virtual_out = np.clip(virtual_raw, -1.0, 1.0).astype(np.float32, copy=False)
    monitor_out = np.clip(monitor_raw, -1.0, 1.0).astype(np.float32, copy=False)

    peak = float(np.max(np.abs(virtual_out))) if frames > 0 else 0.0
    level = min(1.0, max(0.0, peak))
    return virtual_out, monitor_out, level
