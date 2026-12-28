"""Persistent JSON configuration storage for Local Desktop Soundboard."""

import json
import os
from dataclasses import asdict
from pathlib import Path

from soundboard.models import (
    DEFAULT_STOP_ALL_HOTKEY,
    AppConfig,
    AudioDeviceConfig,
    MasterVolumes,
    SoundItem,
    clamp_volume,
)


def get_default_config_path() -> Path:
    """Return %APPDATA%/Soundboard/config.json path on Windows."""
    appdata = os.environ.get("APPDATA")
    base_dir = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
    return base_dir / "Soundboard" / "config.json"


def _parse_sound_item(raw: object) -> SoundItem | None:
    if not isinstance(raw, dict):
        return None
    item_id = str(raw.get("id", "")).strip()
    name = str(raw.get("name", "")).strip()
    file_path = str(raw.get("file_path", "")).strip()
    if not item_id or not name or not file_path:
        return None
    hotkey = str(raw.get("hotkey", "")).strip()
    volume = clamp_volume(raw.get("volume", 1.0), default=1.0)
    return SoundItem(id=item_id, name=name, file_path=file_path, hotkey=hotkey, volume=volume)


def _parse_devices(raw: object) -> AudioDeviceConfig:
    if not isinstance(raw, dict):
        return AudioDeviceConfig()
    return AudioDeviceConfig(
        mic_device=str(raw.get("mic_device", "")),
        virtual_output_device=str(raw.get("virtual_output_device", "")),
        monitor_output_device=str(raw.get("monitor_output_device", "")),
    )


def _parse_volumes(raw: object) -> MasterVolumes:
    if not isinstance(raw, dict):
        return MasterVolumes()
    return MasterVolumes(
        mic=clamp_volume(raw.get("mic", 1.0), default=1.0),
        virtual_output=clamp_volume(raw.get("virtual_output", 1.0), default=1.0),
        monitor=clamp_volume(raw.get("monitor", 0.8), default=0.8),
    )


def load_config(path: Path | None = None) -> AppConfig:
    """Load configuration from disk, returning safe defaults if missing or corrupt."""
    target = path or get_default_config_path()
    if not target.is_file():
        return AppConfig()

    try:
        raw_text = target.read_text(encoding="utf-8")
        data = json.loads(raw_text)
    except (OSError, json.JSONDecodeError):
        return AppConfig()

    if not isinstance(data, dict):
        return AppConfig()

    raw_sounds = data.get("sounds", [])
    sounds: list[SoundItem] = []
    if isinstance(raw_sounds, list):
        for entry in raw_sounds:
            parsed = _parse_sound_item(entry)
            if parsed is not None:
                sounds.append(parsed)

    raw_stop_hotkey = data.get("stop_all_hotkey", DEFAULT_STOP_ALL_HOTKEY)
    stop_all_hotkey = str(raw_stop_hotkey).strip() or DEFAULT_STOP_ALL_HOTKEY

    return AppConfig(
        version=int(data.get("version", 1)) if isinstance(data.get("version", 1), int) else 1,
        sounds=sounds,
        devices=_parse_devices(data.get("devices")),
        volumes=_parse_volumes(data.get("volumes")),
        hotkeys_disabled=bool(data.get("hotkeys_disabled", False)),
        stop_all_hotkey=stop_all_hotkey,
    )


def save_config(config: AppConfig, path: Path | None = None) -> Path:
    """Persist AppConfig atomically to JSON on disk and return the target path."""
    target = path or get_default_config_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    temp_path = target.with_suffix(".tmp")

    payload = asdict(config)
    temp_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    os.replace(temp_path, target)
    return target
