"""Modal dialog for editing sound name, relocating missing path, or deleting."""

from PySide6.QtWidgets import (
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
)

from soundboard.models import SoundItem


class EditSoundDialog(QDialog):
    """Modal dialog to rename a sound item, relocate its file path, or delete it."""

    def __init__(self, item: SoundItem, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Edit Sound")
        self.setFixedWidth(440)
        self.item = item
        self.delete_confirmed = False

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
        self.hotkey_input = QLineEdit(self.item.hotkey)
        self.hotkey_input.setPlaceholderText("Contoh: ctrl+alt+1 (kosongkan bila tanpa hotkey)")
        layout.addWidget(self.hotkey_input)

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
        self.accept()

    def values(self) -> tuple[str, str, str]:
        """Return (name, file_path, hotkey) entered by user."""
        return (
            self.name_input.text().strip(),
            self.path_input.text().strip(),
            self.hotkey_input.text().strip().lower(),
        )
