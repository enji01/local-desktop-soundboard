from soundboard.hotkey_manager import (
    GlobalHotkeyService,
    find_hotkey_conflict,
    normalize_hotkey,
    to_pynput_combo,
)
from soundboard.models import SoundItem


def test_normalize_and_convert_hotkey_to_pynput():
    assert normalize_hotkey("Shift + Ctrl + A") == "ctrl+shift+a"
    assert normalize_hotkey("  alt + f1  ") == "alt+f1"
    assert to_pynput_combo("ctrl+shift+1") == "<ctrl>+<shift>+1"
    assert to_pynput_combo("alt+space") == "<alt>+<space>"
    assert to_pynput_combo("f9") == "<f9>"


def test_find_hotkey_conflict_detects_duplicate_sound_and_stop_all():
    sounds = [
        SoundItem(id="s1", name="Airhorn", file_path="a.wav", hotkey="ctrl+alt+1"),
        SoundItem(id="s2", name="Applause", file_path="b.wav", hotkey="ctrl+alt+2"),
    ]

    assert (
        find_hotkey_conflict(
            sounds,
            "alt+ctrl+1",
            exclude_sound_id="s2",
            stop_all_hotkey="ctrl+shift+s",
        )
        == "Airhorn"
    )
    assert (
        find_hotkey_conflict(
            sounds,
            "ctrl+alt+1",
            exclude_sound_id="s1",
            stop_all_hotkey="ctrl+shift+s",
        )
        is None
    )
    assert (
        find_hotkey_conflict(
            sounds,
            "shift+ctrl+s",
            exclude_sound_id="s1",
            stop_all_hotkey="ctrl+shift+s",
        )
        == "Stop All"
    )
    assert (
        find_hotkey_conflict(
            sounds,
            "",
            exclude_sound_id="s1",
            stop_all_hotkey="ctrl+shift+s",
        )
        is None
    )


def test_global_hotkey_service_respects_disabled_flag():
    triggered: list[str] = []
    created_mappings: list[dict] = []

    class FakeListener:
        def __init__(self, mapping):
            self.mapping = mapping
            self.started = False
            self.stopped = False
            created_mappings.append(mapping)

        def start(self):
            self.started = True

        def stop(self):
            self.stopped = True

    service = GlobalHotkeyService(
        on_trigger=triggered.append,
        on_stop_all=lambda: triggered.append("STOP_ALL"),
        listener_factory=FakeListener,
    )
    sounds = [SoundItem(id="s1", name="Airhorn", file_path="a.wav", hotkey="ctrl+alt+1")]
    service.update_bindings(sounds, stop_all_hotkey="ctrl+shift+s", disabled=False)

    assert len(created_mappings) == 1
    mapping = created_mappings[0]
    assert "<ctrl>+<alt>+1" in mapping
    assert "<ctrl>+<shift>+s" in mapping

    mapping["<ctrl>+<alt>+1"]()
    mapping["<ctrl>+<shift>+s"]()
    assert triggered == ["s1", "STOP_ALL"]

    # When Disable Hotkeys is True, listener stops and triggers are ignored
    service.set_disabled(True)
    triggered.clear()
    mapping["<ctrl>+<alt>+1"]()
    assert triggered == []
