"""Application entry point for Local Desktop Soundboard."""

from soundboard.config_store import get_default_config_path, load_config


def main() -> int:
    """Load persisted configuration and return exit code."""
    _config = load_config(get_default_config_path())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
