"""Real-time dual-output AudioEngine mixing physical mic and soundboard voices."""

import threading
import time
from collections import deque
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import sounddevice as sd

from soundboard.audio_devices import AudioDeviceInfo, list_audio_devices
from soundboard.mixer import (
    BLOCK_SIZE,
    TARGET_CHANNELS,
    TARGET_SAMPLE_RATE,
    decode_audio_file,
    mix_audio_buffers,
)
from soundboard.models import AudioDeviceConfig, MasterVolumes, clamp_volume


@dataclass
class PlaybackVoice:
    """Single active sound playback cursor."""

    sound_id: str
    samples: np.ndarray
    position: int = 0
    gain: float = 1.0


class AudioEngine:
    """Thread-safe mixer engine streaming to Virtual Cable and Monitor Headset."""

    def __init__(
        self,
        devices: AudioDeviceConfig,
        volumes: MasterVolumes,
        on_error: Callable[[str], None] | None = None,
        on_level: Callable[[float], None] | None = None,
        on_active_changed: Callable[[set[str]], None] | None = None,
    ) -> None:
        self.devices = devices
        self.volumes = volumes
        self._on_error = on_error
        self._on_level = on_level
        self._on_active_changed = on_active_changed

        self._lock = threading.Lock()
        self._voices: list[PlaybackVoice] = []
        self._mic_queue: deque[np.ndarray] = deque(maxlen=4)
        self._decode_cache: dict[tuple[str, int], np.ndarray] = {}

        self._running = False
        self._thread: threading.Thread | None = None
        self._input_stream: object | None = None
        self._virtual_stream: object | None = None
        self._monitor_stream: object | None = None
        self.last_error = ""

    def active_sound_ids(self) -> set[str]:
        """Return IDs of sounds currently playing."""
        with self._lock:
            return {voice.sound_id for voice in self._voices}

    def update_volumes(self, volumes: MasterVolumes) -> None:
        """Update master gain settings live."""
        with self._lock:
            self.volumes = volumes

    def set_sound_volume(self, sound_id: str, gain: float) -> None:
        """Update gain of all currently active voices for sound_id in real time."""
        clamped = clamp_volume(gain, default=1.0)
        with self._lock:
            for voice in self._voices:
                if voice.sound_id == sound_id:
                    voice.gain = clamped

    def configure_devices(self, devices: AudioDeviceConfig) -> None:
        """Apply new device selections and restart streams if engine is running."""
        was_running = self._running
        if was_running:
            self.stop()
        self.devices = devices
        if was_running:
            self.start()

    def play_sound(
        self,
        sound_id: str,
        samples: np.ndarray,
        gain: float = 1.0,
        allow_overlap: bool = True,
    ) -> None:
        """Queue decoded stereo float32 samples for immediate playback."""
        if len(samples) == 0:
            return
        with self._lock:
            if not allow_overlap:
                self._voices = [v for v in self._voices if v.sound_id != sound_id]
            self._voices.append(PlaybackVoice(sound_id=sound_id, samples=samples, gain=gain))
        self._notify_active()

    def play_file(
        self,
        sound_id: str,
        file_path: Path | str,
        gain: float = 1.0,
        allow_overlap: bool = True,
    ) -> bool:
        """Decode local audio file (with mtime cache) and play; return False on error."""
        path_obj = Path(file_path)
        try:
            cache_key = (str(path_obj.resolve()), path_obj.stat().st_mtime_ns)
            samples = self._decode_cache.get(cache_key)
            if samples is None:
                samples = decode_audio_file(path_obj)
                if len(self._decode_cache) >= 32:
                    self._decode_cache.clear()
                self._decode_cache[cache_key] = samples
        except Exception as exc:
            self._set_error(f"Gagal memutar audio '{path_obj.name}': {exc}")
            return False
        self.play_sound(sound_id, samples, gain=gain, allow_overlap=allow_overlap)
        return True

    def stop_all(self) -> None:
        """Stop all active soundboard voices immediately (mic passthrough continues)."""
        with self._lock:
            self._voices.clear()
        self._notify_active()

    def process_block(
        self,
        mic_chunk: np.ndarray | None = None,
        frames: int = BLOCK_SIZE,
    ) -> tuple[np.ndarray, np.ndarray, float]:
        """Mix one block of mic input and active playback voices."""
        if mic_chunk is None or len(mic_chunk) != frames:
            mic = np.zeros((frames, TARGET_CHANNELS), dtype=np.float32)
        else:
            mic = mic_chunk

        chunks: list[tuple[np.ndarray, float]] = []
        finished = False

        with self._lock:
            volumes = self.volumes
            remaining: list[PlaybackVoice] = []
            for voice in self._voices:
                end = min(voice.position + frames, len(voice.samples))
                slice_data = voice.samples[voice.position : end]
                if len(slice_data) < frames:
                    padded = np.zeros((frames, TARGET_CHANNELS), dtype=np.float32)
                    padded[: len(slice_data)] = slice_data
                    chunks.append((padded, voice.gain))
                    finished = True
                else:
                    chunks.append((slice_data, voice.gain))
                    voice.position = end
                    if voice.position < len(voice.samples):
                        remaining.append(voice)
                    else:
                        finished = True
            self._voices = remaining

        if finished:
            self._notify_active()

        return mix_audio_buffers(
            mic_chunk=mic,
            sound_chunks=chunks,
            mic_gain=volumes.mic,
            virtual_gain=volumes.virtual_output,
            monitor_gain=volumes.monitor,
        )

    def start(self) -> None:
        """Open configured streams and start non-blocking mixer loop."""
        if self._running:
            return
        self.last_error = ""
        self._open_streams()
        self._running = True
        self._thread = threading.Thread(target=self._run_loop, name="AudioMixerLoop", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        """Stop mixer loop and close all hardware audio streams cleanly."""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=1.0)
            self._thread = None
        self._close_streams()
        self._mic_queue.clear()

    def _find_device_index(self, devices: list[AudioDeviceInfo], target_name: str) -> int | None:
        if not target_name:
            return None
        for dev in devices:
            if dev.name == target_name:
                return dev.index
        return None

    def _open_streams(self) -> None:
        inputs, outputs = list_audio_devices()
        mic_idx = self._find_device_index(inputs, self.devices.mic_device)
        virtual_idx = self._find_device_index(outputs, self.devices.virtual_output_device)
        monitor_idx = self._find_device_index(outputs, self.devices.monitor_output_device)

        if mic_idx is not None:
            try:
                stream = sd.InputStream(
                    device=mic_idx,
                    samplerate=TARGET_SAMPLE_RATE,
                    channels=TARGET_CHANNELS,
                    blocksize=BLOCK_SIZE,
                    dtype="float32",
                    callback=self._on_mic_input,
                )
                stream.start()
                self._input_stream = stream
            except Exception as exc:
                self._set_error(f"Gagal membuka Mic '{self.devices.mic_device}': {exc}")

        if virtual_idx is not None:
            try:
                stream = sd.OutputStream(
                    device=virtual_idx,
                    samplerate=TARGET_SAMPLE_RATE,
                    channels=TARGET_CHANNELS,
                    blocksize=BLOCK_SIZE,
                    dtype="float32",
                )
                stream.start()
                self._virtual_stream = stream
            except Exception as exc:
                self._set_error(
                    f"Gagal membuka Virtual Cable '{self.devices.virtual_output_device}': {exc}"
                )

        if monitor_idx is not None:
            try:
                stream = sd.OutputStream(
                    device=monitor_idx,
                    samplerate=TARGET_SAMPLE_RATE,
                    channels=TARGET_CHANNELS,
                    blocksize=BLOCK_SIZE,
                    dtype="float32",
                )
                stream.start()
                self._monitor_stream = stream
            except Exception as exc:
                self._set_error(
                    f"Gagal membuka Monitor '{self.devices.monitor_output_device}': {exc}"
                )

    def _close_streams(self) -> None:
        for attr in ("_input_stream", "_virtual_stream", "_monitor_stream"):
            stream = getattr(self, attr)
            if stream is not None:
                try:
                    stream.stop()
                    stream.close()
                except Exception:
                    pass
                setattr(self, attr, None)

    def _on_mic_input(self, indata: np.ndarray, frames: int, time_info, status) -> None:
        del time_info, status
        if len(indata) > 0:
            self._mic_queue.append(indata.copy())

    def _run_loop(self) -> None:
        block_duration = BLOCK_SIZE / TARGET_SAMPLE_RATE
        while self._running:
            mic_chunk = self._mic_queue.popleft() if self._mic_queue else None
            virtual_out, monitor_out, level = self.process_block(mic_chunk, frames=BLOCK_SIZE)

            if self._on_level is not None:
                self._on_level(level)

            wrote_any = False
            if self._virtual_stream is not None:
                try:
                    self._virtual_stream.write(virtual_out)
                    wrote_any = True
                except Exception as exc:
                    self._set_error(f"Virtual Cable terputus: {exc}")
                    self._close_single_stream("_virtual_stream")

            if self._monitor_stream is not None:
                try:
                    self._monitor_stream.write(monitor_out)
                    wrote_any = True
                except Exception as exc:
                    self._set_error(f"Monitor Headset terputus: {exc}")
                    self._close_single_stream("_monitor_stream")

            if not wrote_any:
                time.sleep(block_duration)

    def _close_single_stream(self, attr: str) -> None:
        stream = getattr(self, attr)
        if stream is not None:
            try:
                stream.stop()
                stream.close()
            except Exception:
                pass
            setattr(self, attr, None)

    def _notify_active(self) -> None:
        if self._on_active_changed is not None:
            self._on_active_changed(self.active_sound_ids())

    def _set_error(self, message: str) -> None:
        self.last_error = message
        if self._on_error is not None:
            self._on_error(message)
