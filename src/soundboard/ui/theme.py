"""Dark Studio (V1) theme tokens and stylesheet for PySide6."""

DARK_STUDIO_QSS = """
QWidget {
    background-color: #121417;
    color: #F3F4F6;
    font-family: "Segoe UI", sans-serif;
    font-size: 13px;
}

QFrame#HeaderBar, QFrame#MasterAudioBar {
    background-color: #1C1F26;
    border: 1px solid #2E3440;
    border-radius: 8px;
}

QFrame#EmptyStateCard, QFrame#SoundCard {
    background-color: #1C1F26;
    border: 1px solid #2E3440;
    border-radius: 8px;
}

QFrame#SoundCard:hover {
    background-color: #252A34;
    border: 1px solid #3B82F6;
}

QFrame#SoundCard[playing="true"] {
    border: 2px solid #22C55E;
}

QFrame#SoundCard[missing="true"] {
    border: 1px solid #EF4444;
}

QFrame#WarningBanner {
    background-color: #2B1F14;
    border: 1px solid #F59E0B;
    border-radius: 8px;
}

QFrame#ErrorBanner {
    background-color: #2B1518;
    border: 1px solid #EF4444;
    border-radius: 8px;
}

QLabel#SecondaryLabel {
    color: #9CA3AF;
    font-size: 12px;
}

QLabel#HotkeyBadge {
    background-color: #252A34;
    color: #9CA3AF;
    border: 1px solid #2E3440;
    border-radius: 4px;
    padding: 2px 6px;
    font-family: "Consolas", monospace;
    font-size: 11px;
}

QLabel#MissingBadge {
    color: #EF4444;
    font-size: 11px;
    font-weight: 600;
}

QLabel#PlayingBadge {
    color: #22C55E;
    font-size: 11px;
    font-weight: 600;
}

QPushButton {
    background-color: #252A34;
    color: #F3F4F6;
    border: 1px solid #2E3440;
    border-radius: 6px;
    padding: 6px 12px;
    font-weight: 500;
}

QPushButton:hover {
    background-color: #2E3440;
    border-color: #3B82F6;
}

QPushButton:focus, QComboBox:focus, QLineEdit:focus {
    border: 2px solid #3B82F6;
}

QPushButton#PrimaryButton {
    background-color: #3B82F6;
    border-color: #3B82F6;
    color: #FFFFFF;
}

QPushButton#PrimaryButton:hover {
    background-color: #2563EB;
}

QPushButton#StopAllButton {
    background-color: #EF4444;
    border-color: #EF4444;
    color: #FFFFFF;
    font-weight: 600;
}

QPushButton#StopAllButton:hover {
    background-color: #DC2626;
}

QPushButton#DisableHotkeysButton:checked {
    background-color: #F59E0B;
    border-color: #F59E0B;
    color: #121417;
    font-weight: 600;
}

QComboBox, QLineEdit {
    background-color: #1C1F26;
    border: 1px solid #2E3440;
    border-radius: 6px;
    padding: 6px 10px;
    color: #F3F4F6;
}

QScrollArea {
    border: none;
    background-color: transparent;
}

QSlider::groove:horizontal {
    height: 6px;
    background: #2E3440;
    border-radius: 3px;
}

QSlider::handle:horizontal {
    background: #3B82F6;
    width: 14px;
    height: 14px;
    margin: -4px 0;
    border-radius: 7px;
}

QProgressBar#LevelMeter {
    background-color: #252A34;
    border: 1px solid #2E3440;
    border-radius: 4px;
    text-align: center;
}

QProgressBar#LevelMeter::chunk {
    background-color: #22C55E;
    border-radius: 3px;
}
"""
