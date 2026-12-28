"""Main Soundboard window following Dark Studio L1 layout."""

from collections.abc import Callable
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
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
from soundboard.models import AppConfig
from soundboard.ui.audio_setup_dialog import AudioSetupDialog


class MainWindow(QMainWindow):
    """Primary desktop window with Header Bar, Sound Pad Grid, and Master Audio Bar."""

    def __init__(
        self,
        config: AppConfig,
        config_path: Path | None = None,
        audio_engine: AudioEngine | None = None,
        on_config_changed: Callable[[AppConfig], None] | None = None,
    ) -> None:
        super().__init__()
        self.config = config
        self._config_path = config_path
        self._on_config_changed = on_config_changed
        self.audio_engine = audio_engine or AudioEngine(
            devices=config.devices,
            volumes=config.volumes,
        )

        self.setWindowTitle("Local Desktop Soundboard")
        self.resize(920, 620)
        self.setMinimumSize(720, 480)

        self._build_ui()
        self.refresh_grid()

    def _build_ui(self) -> None:
        root = QWidget()
        self.setCentralWidget(root)

        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        main_layout.addWidget(self._build_header_bar())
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

    def refresh_grid(self) -> None:
        """Render Empty State when no sounds are imported."""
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

            empty_layout.addWidget(title)
            empty_layout.addWidget(subtitle)
            empty_layout.addWidget(self.empty_import_btn, alignment=Qt.AlignmentFlag.AlignCenter)
            self.grid_layout.addWidget(empty_card, 0, 0)

    def _persist_and_notify(self) -> None:
        save_config(self.config, self._config_path)
        if self._on_config_changed is not None:
            self._on_config_changed(self.config)

    def _on_toggle_hotkeys(self, checked: bool) -> None:
        self.config.hotkeys_disabled = checked
        self._persist_and_notify()

    def open_audio_setup(self) -> None:
        """Open modal dialog for choosing audio devices."""
        dialog = AudioSetupDialog(self.config.devices, parent=self)
        if dialog.exec() == AudioSetupDialog.DialogCode.Accepted:
            self.config.devices = dialog.selected_devices()
            self.audio_engine.configure_devices(self.config.devices)
            self._persist_and_notify()

    def closeEvent(self, event: QCloseEvent) -> None:
        """Stop audio engine streams cleanly on window close."""
        self.audio_engine.stop()
        super().closeEvent(event)
