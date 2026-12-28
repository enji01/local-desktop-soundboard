"""Modal dialog for editing sound name, recording hotkey, relocating path, or deleting."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from soundboard.hotkey_manager import find_hotkey_conflict, normalize_hotkey
from soundboard.models import DEFAULT_STOP_ALL_HOTKEY, SoundItem

QT_SPECIAL_KEYS = {
    Qt.Key.Key_Space: "space",
    Qt.Key.Key_Return: "enter",
    Qt.Key.Key_Enter: "enter",
    Qt.Key.Key_Tab: "tab",
    Qt.Key.Key_Escape: "esc",
    Qt.Key.Key_Backspace: "backspace",
    Qt.Key.Key_Delete: "delete",
    Qt.Key.Key_Up: "up",
    Qt.Key.Key_Down: "down",
    Qt.Key.Key_Left: "left",
    Qt.Key.Key_Right: "right",
}


def format_qt_key_event(event: QKeyEvent) -> str:
    """Convert Qt key press event into canonical hotkey string."""
    key = event.key()
    modifier_keys = {
        Qt.Key.Key_Control,
        Qt.Key.Key_Shift,
        Qt.Key.Key_Alt,
        Qt.Key.Key_Meta,
    }
    if key in modifier_keys:
        return ""

    parts: list[str] = []
    mods = event.modifiers()
    if mods & Qt.KeyboardModifier.ControlModifier:
        parts.append("ctrl")
    if mods & Qt.KeyboardModifier.AltModifier:
        parts.append("alt")
    if mods & Qt.KeyboardModifier.ShiftModifier:
        parts.append("shift")
    if mods & Qt.KeyboardModifier.MetaModifier:
        parts.append("meta")

    if key in QT_SPECIAL_KEYS:
        parts.append(QT_SPECIAL_KEYS[key])
    elif Qt.Key.Key_F1 <= key <= Qt.Key.Key_F24:
        parts.append(f"f{key - Qt.Key.Key_F1 + 1}")
    else:
        text = event.text().strip().lower()
        if not text and Qt.Key.Key_A <= key <= Qt.Key.Key_Z:
            text = chr(ord("a") + (key - Qt.Key.Key_A))
        elif not text and Qt.Key.Key_0 <= key <= Qt.Key.Key_9:
            text = chr(ord("0") + (key - Qt.Key.Key_0))
        if not text:
            return ""
        parts.append(text)

    return normalize_hotkey("+".join(parts))


class EditSoundDialog(QDialog):
    """Modal dialog to rename a sound item, record unique hotkey, relocate path, or delete."""

    def __init__(
        self,
        item: SoundItem,
        existing_sounds: list[SoundItem] | None = None,
        stop_all_hotkey: str = DEFAULT_STOP_ALL_HOTKEY,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Sound")
        self.setFixedWidth(440)
        self.item = item
        self._existing_sounds = existing_sounds or []
        self._stop_all_hotkey = stop_all_hotkey
        self.delete_confirmed = False
        self._recording = False

        self._build_ui()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        layout.addWidget(QLabel("Nama Tampilan"))
        self.name_input = QLineEdit(self.item.name)
        layout.addWidget(self.name_input)

        layout.addWidget(QLabel("Lokasi File Audio (.mp3, .wav, .ogg)"))
        path_row = QHBoxLayout()
        path_row.setSpacing(8)
        self.path_input = QLineEdit(self.item.file_path)
        self.path_input.setReadOnly(True)
        path_row.addWidget(self.path_input, stretch=1)

        browse_btn = QPushButton("Pilih Ulang...")
        browse_btn.clicked.connect(self._browse_file)
        path_row.addWidget(browse_btn)
        layout.addLayout(path_row)

        layout.addWidget(QLabel("Custom Hotkey"))
        hk_row = QHBoxLayout()
        hk_row.setSpacing(8)
        self.hotkey_input = QLineEdit(self.item.hotkey)
        self.hotkey_input.setPlaceholderText("Contoh: ctrl+alt+1 (kosongkan bila tanpa hotkey)")
        hk_row.addWidget(self.hotkey_input, stretch=1)

        self.record_btn = QPushButton("Rekam Hotkey")
        self.record_btn.setCheckable(True)
        self.record_btn.toggled.connect(self._on_record_toggled)
        hk_row.addWidget(self.record_btn)

        clear_hk_btn = QPushButton("Hapus")
        clear_hk_btn.clicked.connect(lambda: self.hotkey_input.setText(""))
        hk_row.addWidget(clear_hk_btn)
        layout.addLayout(hk_row)

        self.error_label = QLabel("")
        self.error_label.setObjectName("MissingBadge")
        self.error_label.setVisible(False)
        self.error_label.setWordWrap(True)
        layout.addWidget(self.error_label)

        action_row = QHBoxLayout()
        action_row.setSpacing(8)
        self.delete_btn = QPushButton("Hapus Sound")
        self.delete_btn.setObjectName("StopAllButton")
        self.delete_btn.clicked.connect(self._on_delete)
        action_row.addWidget(self.delete_btn)

        action_row.addStretch()

        cancel_btn = QPushButton("Batal")
        cancel_btn.clicked.connect(self.reject)
        action_row.addWidget(cancel_btn)

        save_btn = QPushButton("Simpan")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self._on_save)
        action_row.addWidget(save_btn)

        layout.addLayout(action_row)

    def _on_record_toggled(self, checked: bool) -> None:
        self._recording = checked
        self.record_btn.setText("Tekan Tombol..." if checked else "Rekam Hotkey")
        if checked:
            self.setFocus()

    def keyPressEvent(self, event: QKeyEvent) -> None:
        """Capture key combination when Hotkey Recorder toggle is active."""
        if self._recording:
            combo = format_qt_key_event(event)
            if combo:
                self.hotkey_input.setText(combo)
                self.record_btn.setChecked(False)
            return
        super().keyPressEvent(event)

    def _browse_file(self) -> None:
        selected, _ = QFileDialog.getOpenFileName(
            self,
            "Pilih File Audio Pengganti",
            "",
            "Audio Files (*.mp3 *.wav *.ogg)",
        )
        if selected:
            self.path_input.setText(selected)

    def _on_delete(self) -> None:
        self.delete_confirmed = True
        self.accept()

    def _on_save(self) -> None:
        if not self.name_input.text().strip():
            self.error_label.setText("Nama tampilan tidak boleh kosong.")
            self.error_label.setVisible(True)
            return

        candidate_hotkey = normalize_hotkey(self.hotkey_input.text())
        if self.hotkey_input.text().strip() and not candidate_hotkey:
            self.error_label.setText("Format hotkey tidak valid.")
            self.error_label.setVisible(True)
            return

        conflict = find_hotkey_conflict(
            self._existing_sounds,
            candidate_hotkey,
            exclude_sound_id=self.item.id,
            stop_all_hotkey=self._stop_all_hotkey,
        )
        if conflict is not None:
            self.error_label.setText(
                f"Hotkey '{candidate_hotkey}' sudah dipakai oleh '{conflict}'. "
                "Pilih kombinasi lain."
            )
            self.error_label.setVisible(True)
            return

        self.hotkey_input.setText(candidate_hotkey)
        self.accept()

    def values(self) -> tuple[str, str, str]:
        """Return (name, file_path, hotkey) entered by user."""
        return (
            self.name_input.text().strip(),
            self.path_input.text().strip(),
            normalize_hotkey(self.hotkey_input.text()),
        )
