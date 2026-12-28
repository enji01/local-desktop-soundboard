"""Audio Device Setup Dialog for Mic, Virtual Audio Cable, and Local Monitor."""

from PySide6.QtWidgets import (
    QComboBox,
    QDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QVBoxLayout,
)

from soundboard.audio_devices import AudioDeviceInfo, has_virtual_cable, list_audio_devices
from soundboard.models import AudioDeviceConfig


class AudioSetupDialog(QDialog):
    """Modal dialog for selecting input mic, virtual cable output, and monitor headset."""

    def __init__(self, current_devices: AudioDeviceConfig, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Pengaturan Perangkat Audio")
        self.setFixedWidth(440)
        self._current_devices = current_devices

        self.inputs: list[AudioDeviceInfo] = []
        self.outputs: list[AudioDeviceInfo] = []

        self._build_ui()
        self.reload_devices()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        self.warning_banner = QFrame()
        self.warning_banner.setObjectName("WarningBanner")
        banner_layout = QVBoxLayout(self.warning_banner)
        banner_layout.setContentsMargins(12, 10, 12, 10)
        banner_label = QLabel(
            "Virtual Audio Cable belum terdeteksi.\n"
            "Pasang driver VB-Cable (vb-audio.com/Cable) agar suara keluar "
            "ke Discord/OBS/Meet/Zoom."
        )
        banner_label.setWordWrap(True)
        banner_layout.addWidget(banner_label)
        layout.addWidget(self.warning_banner)

        layout.addWidget(QLabel("Mikrofon Fisik (Input)"))
        self.mic_combo = QComboBox()
        layout.addWidget(self.mic_combo)

        layout.addWidget(QLabel("Virtual Audio Cable (Output ke Discord / Meet / Zoom)"))
        self.virtual_combo = QComboBox()
        layout.addWidget(self.virtual_combo)

        layout.addWidget(QLabel("Monitor Headset / Speaker Lokal (Output)"))
        self.monitor_combo = QComboBox()
        layout.addWidget(self.monitor_combo)

        button_row = QHBoxLayout()
        button_row.setSpacing(8)
        self.refresh_btn = QPushButton("Muat Ulang Perangkat")
        self.refresh_btn.clicked.connect(self.reload_devices)
        button_row.addWidget(self.refresh_btn)
        button_row.addStretch()

        cancel_btn = QPushButton("Batal")
        cancel_btn.clicked.connect(self.reject)
        button_row.addWidget(cancel_btn)

        save_btn = QPushButton("Simpan")
        save_btn.setObjectName("PrimaryButton")
        save_btn.clicked.connect(self.accept)
        button_row.addWidget(save_btn)

        layout.addLayout(button_row)

    def reload_devices(self) -> None:
        self.inputs, self.outputs = list_audio_devices()
        self.warning_banner.setVisible(not has_virtual_cable(self.outputs))

        self.mic_combo.clear()
        self.mic_combo.addItem("(Tidak dipilih)", "")
        for dev in self.inputs:
            self.mic_combo.addItem(f"{dev.name} [{dev.host_api}]", dev.name)

        self.virtual_combo.clear()
        self.virtual_combo.addItem("(Tidak dipilih)", "")
        for dev in self.outputs:
            self.virtual_combo.addItem(f"{dev.name} [{dev.host_api}]", dev.name)

        self.monitor_combo.clear()
        self.monitor_combo.addItem("(Tidak dipilih)", "")
        for dev in self.outputs:
            self.monitor_combo.addItem(f"{dev.name} [{dev.host_api}]", dev.name)

        self._select_by_data(self.mic_combo, self._current_devices.mic_device)
        self._select_by_data(self.virtual_combo, self._current_devices.virtual_output_device)
        self._select_by_data(self.monitor_combo, self._current_devices.monitor_output_device)

    @staticmethod
    def _select_by_data(combo: QComboBox, value: str) -> None:
        if not value:
            return
        idx = combo.findData(value)
        if idx >= 0:
            combo.setCurrentIndex(idx)

    def selected_devices(self) -> AudioDeviceConfig:
        """Return chosen device names from combo boxes."""
        return AudioDeviceConfig(
            mic_device=str(self.mic_combo.currentData() or ""),
            virtual_output_device=str(self.virtual_combo.currentData() or ""),
            monitor_output_device=str(self.monitor_combo.currentData() or ""),
        )
