"""Sound pad card widget following Dark Studio (DESIGN.md) tokens."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QSlider,
    QVBoxLayout,
)

from soundboard.models import SoundItem


class SoundCard(QFrame):
    """Grid card representing one imported sound with play, edit, delete, and volume."""

    play_requested = Signal(str)
    edit_requested = Signal(str)
    delete_requested = Signal(str)
    volume_changed = Signal(str, float)

    def __init__(
        self,
        item: SoundItem,
        file_available: bool,
        is_playing: bool = False,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.sound_id = item.id
        self.item = item
        self.file_available = file_available
        self.is_playing = is_playing

        self.setObjectName("SoundCard")
        self.setMinimumWidth(195)
        self.setProperty("missing", "true" if not file_available else "false")
        self.setProperty("playing", "true" if is_playing else "false")

        self._build_ui(item, file_available)

    def _build_ui(self, item: SoundItem, file_available: bool) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)

        top_row = QHBoxLayout()
        top_row.setSpacing(6)
        self.title_label = QLabel(item.name)
        self.title_label.setStyleSheet("font-weight: 600; font-size: 13px;")
        self.title_label.setWordWrap(True)
        top_row.addWidget(self.title_label, stretch=1)

        hotkey_text = item.hotkey if item.hotkey else "Tanpa Hotkey"
        self.hotkey_badge = QLabel(hotkey_text)
        self.hotkey_badge.setObjectName("HotkeyBadge")
        top_row.addWidget(self.hotkey_badge)
        layout.addLayout(top_row)

        self.missing_label = QLabel("File hilang — klik Edit untuk relokasi")
        self.missing_label.setObjectName("MissingBadge")
        self.missing_label.setVisible(not file_available)
        layout.addWidget(self.missing_label)

        self.playing_label = QLabel("● Sedang berbunyi")
        self.playing_label.setObjectName("PlayingBadge")
        self.playing_label.setVisible(self.is_playing)
        layout.addWidget(self.playing_label)

        vol_row = QHBoxLayout()
        vol_row.setSpacing(8)
        pct = int(round(item.volume * 100))
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 200)
        self.volume_slider.setValue(pct)
        self.volume_label = QLabel(f"{pct}%")
        self.volume_label.setObjectName("SecondaryLabel")
        self.volume_slider.valueChanged.connect(self._on_slider_changed)
        vol_row.addWidget(self.volume_slider, stretch=1)
        vol_row.addWidget(self.volume_label)
        layout.addLayout(vol_row)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(6)
        self.play_btn = QPushButton("Putar" if file_available else "Hilang")
        self.play_btn.setObjectName("PrimaryButton" if file_available else "")
        self.play_btn.clicked.connect(lambda: self.play_requested.emit(self.sound_id))
        btn_row.addWidget(self.play_btn, stretch=1)

        self.edit_btn = QPushButton("Edit")
        self.edit_btn.clicked.connect(lambda: self.edit_requested.emit(self.sound_id))
        btn_row.addWidget(self.edit_btn)

        self.delete_btn = QPushButton("Hapus")
        self.delete_btn.clicked.connect(lambda: self.delete_requested.emit(self.sound_id))
        btn_row.addWidget(self.delete_btn)
        layout.addLayout(btn_row)

    def _on_slider_changed(self, value: int) -> None:
        self.volume_label.setText(f"{value}%")
        self.volume_changed.emit(self.sound_id, value / 100.0)

    def set_playing(self, playing: bool) -> None:
        """Update playing visual border and status badge state."""
        self.is_playing = playing
        self.playing_label.setVisible(playing)
        self.setProperty("playing", "true" if playing else "false")
        self.style().unpolish(self)
        self.style().polish(self)
