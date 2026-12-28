import os

from PySide6.QtWidgets import QApplication

from soundboard.models import AppConfig, AudioDeviceConfig
from soundboard.ui.audio_setup_dialog import AudioSetupDialog
from soundboard.ui.main_window import MainWindow
from soundboard.ui.theme import DARK_STUDIO_QSS


def _get_offscreen_app() -> QApplication:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    app.setStyleSheet(DARK_STUDIO_QSS)
    return app


def test_main_window_renders_empty_state_and_persists_toggle(tmp_path):
    _get_offscreen_app()
    cfg_path = tmp_path / "config.json"
    window = MainWindow(config=AppConfig(), config_path=cfg_path)

    assert window.windowTitle() == "Local Desktop Soundboard"
    assert window.minimumWidth() == 720
    assert window.minimumHeight() == 480

    window.disable_hotkeys_btn.setChecked(True)
    assert window.config.hotkeys_disabled is True
    assert cfg_path.is_file()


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

    window = MainWindow(config=AppConfig(), config_path=cfg_path)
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

