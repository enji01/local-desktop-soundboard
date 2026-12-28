"""Main Soundboard window following Dark Studio L1 layout."""

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QFileDialog,
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from soundboard.audio_engine import AudioEngine
from soundboard.config_store import save_config
from soundboard.hotkey_manager import GlobalHotkeyService
from soundboard.models import AppConfig, MasterVolumes, SoundItem
from soundboard.sound_library import (
    create_sound_item,
    delete_sound_item,
    is_file_available,
    set_sound_volume,
    update_sound_item,
)
from soundboard.ui.audio_setup_dialog import AudioSetupDialog
from soundboard.ui.edit_sound_dialog import EditSoundDialog
from soundboard.ui.sound_card import SoundCard

GRID_COLUMNS = 3


class HotkeyBridge(QObject):
    """Thread-safe Qt signal bridge from pynput daemon thread to UI main thread."""

    sound_triggered = Signal(str)
    stop_all_triggered = Signal()


class EngineSignalBridge(QObject):
    """Thread-safe Qt signal bridge from AudioEngine worker thread to UI main thread."""

    level_updated = Signal(float)
    error_occurred = Signal(str)
    active_changed = Signal(object)


class MainWindow(QMainWindow):
    """Primary desktop window with Header Bar, Sound Pad Grid, and Master Audio Bar."""

    def __init__(
        self,
        config: AppConfig,
        config_path: Path | None = None,
        audio_engine: AudioEngine | None = None,
        hotkey_service: GlobalHotkeyService | None = None,
        on_config_changed: Callable[[AppConfig], None] | None = None,
    ) -> None:
        super().__init__()
        self.config = config
        self._config_path = config_path
        self._on_config_changed = on_config_changed
        self._engine_bridge = EngineSignalBridge(self)
        self._engine_bridge.level_updated.connect(self._apply_level_meter)
        self._engine_bridge.error_occurred.connect(self.show_status_message)
        self._engine_bridge.active_changed.connect(self._apply_active_sounds)

        self.audio_engine = audio_engine or AudioEngine(
            devices=config.devices,
            volumes=config.volumes,
            on_error=self._engine_bridge.error_occurred.emit,
            on_level=self._engine_bridge.level_updated.emit,
            on_active_changed=self._engine_bridge.active_changed.emit,
        )
        self._hotkey_bridge = HotkeyBridge(self)
        self._hotkey_bridge.sound_triggered.connect(self.play_sound_by_id)
        self._hotkey_bridge.stop_all_triggered.connect(self.audio_engine.stop_all)
        self.hotkey_service = hotkey_service or GlobalHotkeyService(
            on_trigger=self._hotkey_bridge.sound_triggered.emit,
            on_stop_all=self._hotkey_bridge.stop_all_triggered.emit,
        )
        self._cards_by_id: dict[str, SoundCard] = {}

        self.setWindowTitle("Local Desktop Soundboard")
        self.resize(920, 620)
        self.setMinimumSize(720, 480)

        self._build_ui()
        self.refresh_grid()
        self.sync_hotkeys()

    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)

        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        main_layout.addWidget(self._build_header_bar())

        self.status_banner = QFrame()
        self.status_banner.setObjectName("ErrorBanner")
        self.status_banner.setVisible(False)
        status_layout = QHBoxLayout(self.status_banner)
        status_layout.setContentsMargins(12, 8, 12, 8)
        self.status_label = QLabel("")
        self.status_label.setWordWrap(True)
        dismiss_btn = QPushButton("Tutup")
        dismiss_btn.clicked.connect(lambda: self.status_banner.setVisible(False))
        status_layout.addWidget(self.status_label, stretch=1)
        status_layout.addWidget(dismiss_btn)
        main_layout.addWidget(self.status_banner)

        main_layout.addWidget(self._build_sound_grid_area(), stretch=1)
        main_layout.addWidget(self._build_master_audio_bar())

    def _build_header_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("HeaderBar")
        bar.setFixedHeight(52)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(8)

        title = QLabel("Soundboard")
        title.setStyleSheet("font-size: 15px; font-weight: 600;")
        layout.addWidget(title)

        self.import_btn = QPushButton("+ Import Sound")
        self.import_btn.setObjectName("PrimaryButton")
        self.import_btn.clicked.connect(self.import_sounds_dialog)
        layout.addWidget(self.import_btn)

        layout.addStretch()

        self.disable_hotkeys_btn = QPushButton("Disable Hotkeys")
        self.disable_hotkeys_btn.setObjectName("DisableHotkeysButton")
        self.disable_hotkeys_btn.setCheckable(True)
        self.disable_hotkeys_btn.setChecked(self.config.hotkeys_disabled)
        self.disable_hotkeys_btn.toggled.connect(self._on_toggle_hotkeys)
        layout.addWidget(self.disable_hotkeys_btn)

        self.stop_all_btn = QPushButton(f"Stop All ({self.config.stop_all_hotkey})")
        self.stop_all_btn.setObjectName("StopAllButton")
        self.stop_all_btn.clicked.connect(self.audio_engine.stop_all)
        layout.addWidget(self.stop_all_btn)

        self.audio_setup_btn = QPushButton("Audio Setup")
        self.audio_setup_btn.clicked.connect(self.open_audio_setup)
        layout.addWidget(self.audio_setup_btn)

        return bar

    def _build_sound_grid_area(self) -> QScrollArea:
        self.grid_scroll = QScrollArea()
        self.grid_scroll.setWidgetResizable(True)

        self.grid_container = QWidget()
        self.grid_layout = QGridLayout(self.grid_container)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)
        self.grid_layout.setSpacing(12)

        self.grid_scroll.setWidget(self.grid_container)
        return self.grid_scroll

    def _build_master_audio_bar(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("MasterAudioBar")
        bar.setFixedHeight(68)

        layout = QHBoxLayout(bar)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(16)

        self.mic_slider, self.mic_value_label = self._create_mixer_slider(
            "Mic Asli", self.config.volumes.mic, layout
        )
        self.virtual_slider, self.virtual_value_label = self._create_mixer_slider(
            "Virtual Mic", self.config.volumes.virtual_output, layout
        )
        self.monitor_slider, self.monitor_value_label = self._create_mixer_slider(
            "Monitor", self.config.volumes.monitor, layout
        )
        self.mic_slider.valueChanged.connect(self._on_master_volume_changed)
        self.virtual_slider.valueChanged.connect(self._on_master_volume_changed)
        self.monitor_slider.valueChanged.connect(self._on_master_volume_changed)

        meter_col = QVBoxLayout()
        meter_col.setSpacing(4)
        meter_label = QLabel("Sinyal Output")
        meter_label.setObjectName("SecondaryLabel")
        self.level_meter = QProgressBar()
        self.level_meter.setObjectName("LevelMeter")
        self.level_meter.setRange(0, 100)
        self.level_meter.setValue(0)
        self.level_meter.setTextVisible(False)
        self.level_meter.setFixedWidth(120)
        self.level_meter.setFixedHeight(14)
        meter_col.addWidget(meter_label)
        meter_col.addWidget(self.level_meter)
        layout.addLayout(meter_col)

        return bar

    def _create_mixer_slider(
        self,
        label_text: str,
        initial_gain: float,
        parent_layout: QHBoxLayout,
    ) -> tuple[QSlider, QLabel]:
        col = QVBoxLayout()
        col.setSpacing(4)

        top_row = QHBoxLayout()
        title = QLabel(label_text)
        title.setObjectName("SecondaryLabel")
        pct = int(round(initial_gain * 100))
        val_label = QLabel(f"{pct}%")
        val_label.setObjectName("SecondaryLabel")
        top_row.addWidget(title)
        top_row.addStretch()
        top_row.addWidget(val_label)

        slider = QSlider(Qt.Orientation.Horizontal)
        slider.setRange(0, 200)
        slider.setValue(pct)
        slider.valueChanged.connect(lambda v, lbl=val_label: lbl.setText(f"{v}%"))

        col.addLayout(top_row)
        col.addWidget(slider)
        parent_layout.addLayout(col, stretch=1)
        return slider, val_label

    def show_status_message(self, message: str) -> None:
        """Display non-blocking warning/error message in banner."""
        self.status_label.setText(message)
        self.status_banner.setVisible(bool(message))

    def _apply_level_meter(self, level: float) -> None:
        pct = max(0, min(100, int(round(level * 100))))
        self.level_meter.setValue(pct)

    def _apply_active_sounds(self, active_ids: set[str]) -> None:
        for sound_id, card in self._cards_by_id.items():
            card.set_playing(sound_id in active_ids)

    def refresh_grid(self) -> None:
        """Render Empty State or SoundCard grid from current configuration."""
        self._cards_by_id.clear()
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        if not self.config.sounds:
            empty_card = QFrame()
            empty_card.setObjectName("EmptyStateCard")
            empty_layout = QVBoxLayout(empty_card)
            empty_layout.setContentsMargins(24, 32, 24, 32)
            empty_layout.setSpacing(10)
            empty_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

            title = QLabel("Belum ada sound lokal")
            title.setStyleSheet("font-size: 15px; font-weight: 600;")
            title.setAlignment(Qt.AlignmentFlag.AlignCenter)
            subtitle = QLabel("Impor file .mp3, .wav, atau .ogg untuk mulai mengisi soundboard.")
            subtitle.setObjectName("SecondaryLabel")
            subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

            self.empty_import_btn = QPushButton("+ Import Sound")
            self.empty_import_btn.setObjectName("PrimaryButton")
            self.empty_import_btn.clicked.connect(self.import_sounds_dialog)

            empty_layout.addWidget(title)
            empty_layout.addWidget(subtitle)
            empty_layout.addWidget(self.empty_import_btn, alignment=Qt.AlignmentFlag.AlignCenter)
            self.grid_layout.addWidget(empty_card, 0, 0)
            return

        active_ids = self.audio_engine.active_sound_ids()
        for idx, sound in enumerate(self.config.sounds):
            card = SoundCard(
                item=sound,
                file_available=is_file_available(sound),
                is_playing=sound.id in active_ids,
            )
            card.play_requested.connect(self.play_sound_by_id)
            card.edit_requested.connect(self.edit_sound_by_id)
            card.delete_requested.connect(self.delete_sound_by_id)
            card.volume_changed.connect(self._on_sound_volume_changed)
            self._cards_by_id[sound.id] = card
            self.grid_layout.addWidget(card, idx // GRID_COLUMNS, idx % GRID_COLUMNS)

        row_count = (len(self.config.sounds) + GRID_COLUMNS - 1) // GRID_COLUMNS
        self.grid_layout.setRowStretch(row_count, 1)

    def import_sounds_dialog(self) -> None:
        """Open file picker and import selected local audio files."""
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Impor File Audio Lokal",
            "",
            "Audio Files (*.mp3 *.wav *.ogg)",
        )
        if not paths:
            return
        self.import_sound_paths(paths)

    def import_sound_paths(self, paths: list[str | Path]) -> None:
        """Add valid local audio files into configuration and refresh grid."""
        errors: list[str] = []
        for path in paths:
            try:
                new_item = create_sound_item(path, self.config.sounds)
                self.config.sounds.append(new_item)
            except ValueError as exc:
                errors.append(str(exc))

        self._persist_and_notify()
        self.refresh_grid()
        if errors:
            self.show_status_message(" | ".join(errors))

    def _find_sound(self, sound_id: str) -> SoundItem | None:
        for item in self.config.sounds:
            if item.id == sound_id:
                return item
        return None

    def play_sound_by_id(self, sound_id: str) -> None:
        """Play sound item if file exists, otherwise show non-crashing relocation notice."""
        item = self._find_sound(sound_id)
        if item is None:
            return
        if not is_file_available(item):
            self.show_status_message(
                f"File untuk '{item.name}' tidak ditemukan. Klik Edit untuk memilih ulang file."
            )
            self.refresh_grid()
            return
        self.audio_engine.play_file(item.id, item.file_path, gain=item.volume)

    def edit_sound_by_id(self, sound_id: str) -> None:
        """Open EditSoundDialog for renaming, relocating path, or deleting item."""
        item = self._find_sound(sound_id)
        if item is None:
            return
        dialog = EditSoundDialog(
            item,
            existing_sounds=self.config.sounds,
            stop_all_hotkey=self.config.stop_all_hotkey,
            parent=self,
        )
        if dialog.exec() != EditSoundDialog.DialogCode.Accepted:
            return
        if dialog.delete_confirmed:
            self.delete_sound_by_id(sound_id)
            return

        new_name, new_path, new_hotkey = dialog.values()
        self.config.sounds = update_sound_item(
            self.config.sounds,
            sound_id=sound_id,
            name=new_name,
            file_path=new_path,
            hotkey=new_hotkey,
        )
        self._persist_and_notify()
        self.sync_hotkeys()
        self.refresh_grid()

    def delete_sound_by_id(self, sound_id: str) -> None:
        """Remove sound item from configuration and refresh grid."""
        self.config.sounds = delete_sound_item(self.config.sounds, sound_id)
        self._persist_and_notify()
        self.sync_hotkeys()
        self.refresh_grid()

    def sync_hotkeys(self) -> None:
        """Apply current sound hotkeys and Disable Hotkeys toggle to listener."""
        self.hotkey_service.update_bindings(
            sounds=self.config.sounds,
            stop_all_hotkey=self.config.stop_all_hotkey,
            disabled=self.config.hotkeys_disabled,
        )

    def _persist_and_notify(self) -> None:
        save_config(self.config, self._config_path)
        if self._on_config_changed is not None:
            self._on_config_changed(self.config)

    def _on_toggle_hotkeys(self, checked: bool) -> None:
        self.config.hotkeys_disabled = checked
        self.hotkey_service.set_disabled(checked)
        self._persist_and_notify()

    def _on_sound_volume_changed(self, sound_id: str, volume: float) -> None:
        self.config.sounds = set_sound_volume(self.config.sounds, sound_id, volume)
        self.audio_engine.set_sound_volume(sound_id, volume)
        self._persist_and_notify()

    def _on_master_volume_changed(self, _value: int) -> None:
        self.config.volumes = MasterVolumes(
            mic=self.mic_slider.value() / 100.0,
            virtual_output=self.virtual_slider.value() / 100.0,
            monitor=self.monitor_slider.value() / 100.0,
        )
        self.audio_engine.update_volumes(self.config.volumes)
        self._persist_and_notify()

    def open_audio_setup(self) -> None:
        """Open modal dialog for choosing audio devices."""
        dialog = AudioSetupDialog(self.config.devices, parent=self)
        if dialog.exec() == AudioSetupDialog.DialogCode.Accepted:
            self.config.devices = dialog.selected_devices()
            self.audio_engine.configure_devices(self.config.devices)
            self._persist_and_notify()

    def closeEvent(self, event: QCloseEvent) -> None:
        """Stop global hotkey listener and audio engine streams cleanly on close."""
        self.hotkey_service.stop()
        self.audio_engine.stop()
        super().closeEvent(event)
