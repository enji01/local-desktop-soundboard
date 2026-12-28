"""Application entry point for Local Desktop Soundboard."""

import sys

from PySide6.QtWidgets import QApplication

from soundboard.config_store import get_default_config_path, load_config
from soundboard.ui.main_window import MainWindow
from soundboard.ui.theme import DARK_STUDIO_QSS


def create_app(argv: list[str] | None = None) -> tuple[QApplication, MainWindow]:
    """Create configured QApplication and MainWindow with Dark Studio theme."""
    app = QApplication.instance() or QApplication(argv or sys.argv)
    app.setStyleSheet(DARK_STUDIO_QSS)
    config = load_config(get_default_config_path())
    window = MainWindow(config=config)
    window.audio_engine.start()
    return app, window


def main() -> int:
    """Launch desktop GUI event loop."""
    app, window = create_app()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
