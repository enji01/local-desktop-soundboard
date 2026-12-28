import os

from PySide6.QtWidgets import QApplication

from soundboard.hotkey_manager import GlobalHotkeyService
from soundboard.models import AppConfig, AudioDeviceConfig, SoundItem
from soundboard.ui.audio_setup_dialog import AudioSetupDialog
from soundboard.ui.edit_sound_dialog import EditSoundDialog
from soundboard.ui.main_window import MainWindow
from soundboard.ui.theme import DARK_STUDIO_QSS


def _get_offscreen_app() -> QApplication:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    app.setStyleSheet(DARK_STUDIO_QSS)
    return app


def _make_fake_hotkey_service() -> GlobalHotkeyService:
    fake_listener = type(
        "FakeListener",
        (),
        {"start": lambda self: None, "stop": lambda self: None},
    )
    return GlobalHotkeyService(
        on_trigger=lambda _sid: None,
        on_stop_all=lambda: None,
        listener_factory=lambda _m: fake_listener(),
    )


def test_main_window_renders_empty_state_and_persists_toggle(tmp_path):
    _get_offscreen_app()
    cfg_path = tmp_path / "config.json"
    service = _make_fake_hotkey_service()
    window = MainWindow(config=AppConfig(), config_path=cfg_path, hotkey_service=service)

    assert window.windowTitle() == "Local Desktop Soundboard"
    assert window.minimumWidth() == 720
    assert window.minimumHeight() == 480

    window.disable_hotkeys_btn.setChecked(True)
    assert window.config.hotkeys_disabled is True
    assert service._disabled is True
    assert cfg_path.is_file()
    window.close()


def test_audio_setup_dialog_warning_banner_visibility(monkeypatch):
    _get_offscreen_app()
    fake_hostapis = [{"name": "Windows WASAPI"}]

    monkeypatch.setattr("soundboard.audio_devices.sd.query_hostapis", lambda: fake_hostapis)
    monkeypatch.setattr(
        "soundboard.audio_devices.sd.query_devices",
        lambda: [
            {
                "name": "Speakers (Realtek)",
                "max_input_channels": 0,
                "max_output_channels": 2,
                "hostapi": 0,
            }
        ],
    )
    dialog_no_cable = AudioSetupDialog(AudioDeviceConfig())
    assert dialog_no_cable.warning_banner.isHidden() is False

    monkeypatch.setattr(
        "soundboard.audio_devices.sd.query_devices",
        lambda: [
            {
                "name": "Microphone (Realtek)",
                "max_input_channels": 2,
                "max_output_channels": 0,
                "hostapi": 0,
            },
            {
                "name": "CABLE Input (VB-Audio Virtual Cable)",
                "max_input_channels": 0,
                "max_output_channels": 2,
                "hostapi": 0,
            },
        ],
    )
    dialog_with_cable = AudioSetupDialog(
        AudioDeviceConfig(
            mic_device="Microphone (Realtek)",
            virtual_output_device="CABLE Input (VB-Audio Virtual Cable)",
        )
    )
    assert dialog_with_cable.warning_banner.isHidden() is True
    selected = dialog_with_cable.selected_devices()
    assert selected.virtual_output_device == "CABLE Input (VB-Audio Virtual Cable)"


def test_main_window_imports_sounds_and_flags_missing_file(tmp_path):
    _get_offscreen_app()
    cfg_path = tmp_path / "config.json"
    wav_file = tmp_path / "boom.wav"
    wav_file.write_bytes(b"RIFFfake")

    window = MainWindow(
        config=AppConfig(),
        config_path=cfg_path,
        hotkey_service=_make_fake_hotkey_service(),
    )
    window.import_sound_paths([wav_file])

    assert len(window.config.sounds) == 1
    sound_id = window.config.sounds[0].id
    card = window._cards_by_id[sound_id]
    assert card.file_available is True
    assert card.missing_label.isHidden() is True

    wav_file.unlink()
    window.play_sound_by_id(sound_id)
    assert window.status_banner.isHidden() is False
    assert window._cards_by_id[sound_id].file_available is False

    window.delete_sound_by_id(sound_id)
    assert window.config.sounds == []
    window.close()


def test_edit_sound_dialog_rejects_duplicate_hotkey():
    _get_offscreen_app()
    s1 = SoundItem(id="s1", name="Airhorn", file_path="a.wav", hotkey="ctrl+alt+1")
    s2 = SoundItem(id="s2", name="Bell", file_path="b.wav", hotkey="")

    dialog = EditSoundDialog(s2, existing_sounds=[s1, s2], stop_all_hotkey="ctrl+shift+s")
    dialog.hotkey_input.setText("alt+ctrl+1")
    dialog._on_save()

    assert dialog.error_label.isHidden() is False
    assert "Airhorn" in dialog.error_label.text()
    assert dialog.result() == 0


def test_main_window_volume_sliders_update_engine_and_autosave(tmp_path):
    from soundboard.config_store import load_config

    _get_offscreen_app()
    cfg_path = tmp_path / "config.json"
    wav_file = tmp_path / "hit.wav"
    wav_file.write_bytes(b"RIFFfake")

    window = MainWindow(
        config=AppConfig(),
        config_path=cfg_path,
        hotkey_service=_make_fake_hotkey_service(),
    )
    window.import_sound_paths([wav_file])
    sound_id = window.config.sounds[0].id
    card = window._cards_by_id[sound_id]

    card.volume_slider.setValue(150)
    window.mic_slider.setValue(75)
    window.virtual_slider.setValue(120)
    window.monitor_slider.setValue(50)

    assert window.audio_engine.volumes.mic == 0.75
    assert window.audio_engine.volumes.virtual_output == 1.2
    assert window.audio_engine.volumes.monitor == 0.5

    reloaded = load_config(cfg_path)
    assert reloaded.sounds[0].volume == 1.5
    assert reloaded.volumes.mic == 0.75
    assert reloaded.volumes.virtual_output == 1.2
    assert reloaded.volumes.monitor == 0.5
    window.close()


def test_main_window_updates_playing_indicator_level_meter_and_error_banner(tmp_path):
    _get_offscreen_app()
    cfg_path = tmp_path / "config.json"
    wav_file = tmp_path / "ping.wav"
    wav_file.write_bytes(b"RIFFfake")

    window = MainWindow(
        config=AppConfig(),
        config_path=cfg_path,
        hotkey_service=_make_fake_hotkey_service(),
    )
    window.import_sound_paths([wav_file])
    sound_id = window.config.sounds[0].id
    card = window._cards_by_id[sound_id]

    assert card.playing_label.isHidden() is True
    window._apply_active_sounds({sound_id})
    assert card.is_playing is True
    assert card.playing_label.isHidden() is False

    window._apply_active_sounds(set())
    assert card.is_playing is False
    assert card.playing_label.isHidden() is True

    window._apply_level_meter(0.65)
    assert window.level_meter.value() == 65

    window.show_status_message("Virtual Cable terputus: device removed")
    assert window.status_banner.isHidden() is False
    assert "Virtual Cable terputus" in window.status_label.text()
    window.close()
