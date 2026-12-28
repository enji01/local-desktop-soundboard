import numpy as np
import soundfile as sf

from soundboard.mixer import TARGET_SAMPLE_RATE, decode_audio_file, mix_audio_buffers


def test_mix_audio_buffers_combines_mic_and_sound_with_clipping_guard():
    mic = np.full((4, 2), 0.7, dtype=np.float32)
    sound = np.full((4, 2), 0.6, dtype=np.float32)

    virtual_out, monitor_out, level = mix_audio_buffers(
        mic_chunk=mic,
        sound_chunks=[(sound, 1.0)],
        mic_gain=1.0,
        virtual_gain=1.0,
        monitor_gain=0.5,
    )

    assert virtual_out.dtype == np.float32
    assert monitor_out.dtype == np.float32
    assert np.allclose(virtual_out, 1.0)  # 0.7 + 0.6 clipped safely to 1.0
    assert np.allclose(monitor_out, 0.3)  # monitor excludes mic echo, 0.6 * 0.5 = 0.3
    assert 0.99 <= level <= 1.0


def test_mix_audio_buffers_supports_polyphonic_sum():
    mic = np.zeros((4, 2), dtype=np.float32)
    s1 = np.full((4, 2), 0.25, dtype=np.float32)
    s2 = np.full((4, 2), 0.5, dtype=np.float32)

    virtual_out, monitor_out, _ = mix_audio_buffers(
        mic_chunk=mic,
        sound_chunks=[(s1, 1.0), (s2, 0.5)],
        mic_gain=1.0,
        virtual_gain=1.0,
        monitor_gain=1.0,
    )

    assert np.allclose(virtual_out, 0.5)
    assert np.allclose(monitor_out, 0.5)


def test_decode_audio_file_converts_mono_and_resamples_to_48khz(tmp_path):
    wav_path = tmp_path / "tone_mono.wav"
    t = np.linspace(0, 0.1, 2205, endpoint=False, dtype=np.float32)
    mono = 0.5 * np.sin(2 * np.pi * 440 * t)
    sf.write(wav_path, mono, 22050)

    decoded = decode_audio_file(wav_path)
    assert decoded.dtype == np.float32
    assert decoded.ndim == 2
    assert decoded.shape[1] == 2
    # 0.1s at 48000 Hz ~= 4800 frames
    assert 4750 <= decoded.shape[0] <= 4850
    assert TARGET_SAMPLE_RATE == 48000
