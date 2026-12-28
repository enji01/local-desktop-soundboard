import json

from soundboard.config_store import get_default_config_path, load_config, save_config
from soundboard.models import AppConfig, AudioDeviceConfig, MasterVolumes, SoundItem


def test_default_config_path_uses_appdata(tmp_path, monkeypatch):
    monkeypatch.setenv("APPDATA", str(tmp_path))
    config_path = get_default_config_path()
    assert config_path == tmp_path / "Soundboard" / "config.json"


def test_load_missing_file_returns_default_config(tmp_path):
    missing_path = tmp_path / "Soundboard" / "config.json"
    config = load_config(missing_path)

    assert isinstance(config, AppConfig)
    assert config.sounds == []
    assert config.hotkeys_disabled is False
    assert config.stop_all_hotkey == "ctrl+shift+s"
    assert config.volumes.mic == 1.0
    assert config.volumes.virtual_output == 1.0
    assert config.volumes.monitor == 0.8


def test_save_and_load_roundtrip(tmp_path):
    config_path = tmp_path / "nested" / "config.json"
    original = AppConfig(
        sounds=[
            SoundItem(
                id="snd-1",
                name="Rimshot",
                file_path="C:/audio/rimshot.wav",
                hotkey="ctrl+alt+1",
                volume=1.25,
            )
        ],
        devices=AudioDeviceConfig(
            mic_device="Microphone (Realtek(R) Audio)",
            virtual_output_device="CABLE Input (VB-Audio Virtual Cable)",
            monitor_output_device="Headphones (Realtek(R) Audio)",
        ),
        volumes=MasterVolumes(mic=0.9, virtual_output=1.1, monitor=0.6),
        hotkeys_disabled=True,
        stop_all_hotkey="ctrl+shift+x",
    )

    save_config(original, config_path)
    loaded = load_config(config_path)

    assert config_path.is_file()
    assert loaded == original


def test_load_corrupt_json_falls_back_safely(tmp_path):
    config_path = tmp_path / "config.json"
    config_path.write_text("{broken json!!!", encoding="utf-8")

    config = load_config(config_path)
    assert config == AppConfig()


def test_load_clamps_out_of_range_volumes(tmp_path):
    config_path = tmp_path / "config.json"
    payload = {
        "sounds": [
            {
                "id": "s1",
                "name": "Loud",
                "file_path": "a.mp3",
                "hotkey": "",
                "volume": 5.5,
            }
        ],
        "volumes": {"mic": -0.5, "virtual_output": 3.0, "monitor": "bad"},
    }
    config_path.write_text(json.dumps(payload), encoding="utf-8")

    loaded = load_config(config_path)
    assert loaded.sounds[0].volume == 2.0
    assert loaded.volumes.mic == 0.0
    assert loaded.volumes.virtual_output == 2.0
    assert loaded.volumes.monitor == 0.8
