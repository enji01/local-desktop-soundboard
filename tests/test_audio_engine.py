import numpy as np

from soundboard.audio_engine import AudioEngine
from soundboard.models import AudioDeviceConfig, MasterVolumes


def test_audio_engine_process_block_mixes_and_advances_voice():
    engine = AudioEngine(devices=AudioDeviceConfig(), volumes=MasterVolumes(1.0, 1.0, 0.5))
    samples = np.full((2048, 2), 0.4, dtype=np.float32)
    engine.play_sound("snd-1", samples, gain=1.0)

    assert engine.active_sound_ids() == {"snd-1"}

    mic_block = np.full((1024, 2), 0.2, dtype=np.float32)
    virtual_out, monitor_out, _ = engine.process_block(mic_block, frames=1024)
    assert np.allclose(virtual_out, 0.6)
    assert np.allclose(monitor_out, 0.2)
    assert engine.active_sound_ids() == {"snd-1"}

    # Second block finishes the 2048-frame clip
    engine.process_block(mic_block, frames=1024)
    assert engine.active_sound_ids() == set()


def test_audio_engine_stop_all_clears_active_voices():
    engine = AudioEngine(devices=AudioDeviceConfig(), volumes=MasterVolumes())
    samples = np.full((4096, 2), 0.5, dtype=np.float32)
    engine.play_sound("snd-1", samples)
    assert "snd-1" in engine.active_sound_ids()

    engine.stop_all()
    assert engine.active_sound_ids() == set()


def test_audio_engine_handles_stream_open_failure_gracefully(monkeypatch):
    from soundboard.audio_devices import AudioDeviceInfo

    def _boom(*args, **kwargs):
        raise RuntimeError("Device unavailable")

    monkeypatch.setattr("soundboard.audio_engine.sd.OutputStream", _boom)
    monkeypatch.setattr(
        "soundboard.audio_engine.list_audio_devices",
        lambda: (
            [],
            [
                AudioDeviceInfo(
                    index=7,
                    name="Broken Cable",
                    host_api="Windows WASAPI",
                    is_input=False,
                )
            ],
        ),
    )

    engine = AudioEngine(
        devices=AudioDeviceConfig(virtual_output_device="Broken Cable"),
        volumes=MasterVolumes(),
    )
    engine.start()
    assert "Broken Cable" in engine.last_error or "Device unavailable" in engine.last_error
    engine.stop()
