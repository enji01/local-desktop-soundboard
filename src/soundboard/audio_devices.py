"""Audio device enumeration and Virtual Audio Cable detection helpers."""

from dataclasses import dataclass

import sounddevice as sd

HOST_API_PRIORITY = {
    "Windows WASAPI": 3,
    "Windows DirectSound": 2,
    "MME": 1,
}

VIRTUAL_CABLE_KEYWORDS = ("cable", "vb-audio", "virtual")


@dataclass(frozen=True)
class AudioDeviceInfo:
    """Normalized representation of an audio input or output device."""

    index: int
    name: str
    host_api: str
    is_input: bool


def _host_api_name(hostapis: list[dict], host_idx: int) -> str:
    if 0 <= host_idx < len(hostapis):
        return str(hostapis[host_idx].get("name", ""))
    return ""


def _pick_preferred(
    existing: AudioDeviceInfo | None,
    candidate: AudioDeviceInfo,
) -> AudioDeviceInfo:
    if existing is None:
        return candidate
    existing_rank = HOST_API_PRIORITY.get(existing.host_api, 0)
    candidate_rank = HOST_API_PRIORITY.get(candidate.host_api, 0)
    return candidate if candidate_rank > existing_rank else existing


def list_audio_devices() -> tuple[list[AudioDeviceInfo], list[AudioDeviceInfo]]:
    """Return deduplicated (input_devices, output_devices) prioritizing WASAPI."""
    try:
        raw_devices = list(sd.query_devices())
        raw_hostapis = list(sd.query_hostapis())
    except Exception:
        return [], []

    inputs_by_name: dict[str, AudioDeviceInfo] = {}
    outputs_by_name: dict[str, AudioDeviceInfo] = {}

    for idx, dev in enumerate(raw_devices):
        name = str(dev.get("name", "")).strip()
        if not name:
            continue
        host_api = _host_api_name(raw_hostapis, int(dev.get("hostapi", -1)))

        if int(dev.get("max_input_channels", 0)) > 0:
            item = AudioDeviceInfo(index=idx, name=name, host_api=host_api, is_input=True)
            inputs_by_name[name] = _pick_preferred(inputs_by_name.get(name), item)

        if int(dev.get("max_output_channels", 0)) > 0:
            item = AudioDeviceInfo(index=idx, name=name, host_api=host_api, is_input=False)
            outputs_by_name[name] = _pick_preferred(outputs_by_name.get(name), item)

    return list(inputs_by_name.values()), list(outputs_by_name.values())


def has_virtual_cable(devices: list[AudioDeviceInfo]) -> bool:
    """Return True if any output device matches common Virtual Audio Cable names."""
    for dev in devices:
        lowered = dev.name.lower()
        if any(keyword in lowered for keyword in VIRTUAL_CABLE_KEYWORDS):
            return True
    return False
