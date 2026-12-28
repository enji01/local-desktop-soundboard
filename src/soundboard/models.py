"""Data models for Local Desktop Soundboard."""

from dataclasses import dataclass, field

MIN_VOLUME = 0.0
MAX_VOLUME = 2.0
DEFAULT_STOP_ALL_HOTKEY = "ctrl+shift+s"


def clamp_volume(value: object, default: float = 1.0) -> float:
    """Convert raw volume value to float clamped within [0.0, 2.0]."""
    if isinstance(value, bool):
        return default
    try:
        numeric = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default
    if numeric < MIN_VOLUME:
        return MIN_VOLUME
    if numeric > MAX_VOLUME:
        return MAX_VOLUME
    return numeric


@dataclass
class SoundItem:
    """Single imported local audio item bound to an optional hotkey."""

    id: str
    name: str
    file_path: str
    hotkey: str = ""
    volume: float = 1.0

    def __post_init__(self) -> None:
        self.volume = clamp_volume(self.volume, default=1.0)


@dataclass
class AudioDeviceConfig:
    """Selected Windows audio device names for routing."""

    mic_device: str = ""
    virtual_output_device: str = ""
    monitor_output_device: str = ""


@dataclass
class MasterVolumes:
    """Master gain levels for mic passthrough, virtual mic output, and local monitor."""

    mic: float = 1.0
    virtual_output: float = 1.0
    monitor: float = 0.8

    def __post_init__(self) -> None:
        self.mic = clamp_volume(self.mic, default=1.0)
        self.virtual_output = clamp_volume(self.virtual_output, default=1.0)
        self.monitor = clamp_volume(self.monitor, default=0.8)


@dataclass
class AppConfig:
    """Root application configuration persisted in %APPDATA%/Soundboard/config.json."""

    version: int = 1
    sounds: list[SoundItem] = field(default_factory=list)
    devices: AudioDeviceConfig = field(default_factory=AudioDeviceConfig)
    volumes: MasterVolumes = field(default_factory=MasterVolumes)
    hotkeys_disabled: bool = False
    stop_all_hotkey: str = DEFAULT_STOP_ALL_HOTKEY
