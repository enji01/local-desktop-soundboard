"""Global hotkey normalization, conflict validation, and pynput listener wrapper."""

from collections.abc import Callable

from pynput import keyboard

from soundboard.models import DEFAULT_STOP_ALL_HOTKEY, SoundItem

MODIFIER_ORDER = ("ctrl", "alt", "shift", "meta")
MODIFIER_ALIASES = {
    "control": "ctrl",
    "ctrl": "ctrl",
    "alt": "alt",
    "option": "alt",
    "shift": "shift",
    "win": "meta",
    "super": "meta",
    "cmd": "meta",
    "meta": "meta",
}
SPECIAL_KEYS = {
    "space",
    "enter",
    "return",
    "tab",
    "esc",
    "escape",
    "backspace",
    "delete",
    "insert",
    "home",
    "end",
    "page_up",
    "page_down",
    "up",
    "down",
    "left",
    "right",
    *(f"f{n}" for n in range(1, 25)),
}


def normalize_hotkey(combo: str) -> str:
    """Return canonical lowercase hotkey string like 'ctrl+shift+1'."""
    parts = [token.strip().lower() for token in combo.split("+") if token.strip()]
    if not parts:
        return ""

    modifiers: set[str] = set()
    main_key = ""
    for token in parts:
        mapped = MODIFIER_ALIASES.get(token)
        if mapped is not None:
            modifiers.add(mapped)
        else:
            main_key = token

    if not main_key:
        return ""

    ordered = [mod for mod in MODIFIER_ORDER if mod in modifiers]
    ordered.append(main_key)
    return "+".join(ordered)


def to_pynput_combo(combo: str) -> str:
    """Convert canonical hotkey string into pynput GlobalHotKeys syntax."""
    normalized = normalize_hotkey(combo)
    if not normalized:
        return ""

    tokens = normalized.split("+")
    formatted: list[str] = []
    for token in tokens:
        if token in MODIFIER_ORDER or token in SPECIAL_KEYS:
            key_name = "cmd" if token == "meta" else token
            formatted.append(f"<{key_name}>")
        else:
            formatted.append(token)
    return "+".join(formatted)


def find_hotkey_conflict(
    sounds: list[SoundItem],
    candidate: str,
    exclude_sound_id: str | None = None,
    stop_all_hotkey: str = DEFAULT_STOP_ALL_HOTKEY,
) -> str | None:
    """Return conflicting item name ('Stop All' or sound name) if candidate is taken."""
    normalized = normalize_hotkey(candidate)
    if not normalized:
        return None

    if normalized == normalize_hotkey(stop_all_hotkey):
        return "Stop All"

    for item in sounds:
        if exclude_sound_id is not None and item.id == exclude_sound_id:
            continue
        if normalize_hotkey(item.hotkey) == normalized:
            return item.name

    return None


class GlobalHotkeyService:
    """Manages pynput GlobalHotKeys lifecycle with Disable Hotkeys support."""

    def __init__(
        self,
        on_trigger: Callable[[str], None],
        on_stop_all: Callable[[], None],
        listener_factory: Callable[[dict[str, Callable[[], None]]], object] | None = None,
    ) -> None:
        self._on_trigger = on_trigger
        self._on_stop_all = on_stop_all
        self._listener_factory = listener_factory or keyboard.GlobalHotKeys

        self._sounds: list[SoundItem] = []
        self._stop_all_hotkey = DEFAULT_STOP_ALL_HOTKEY
        self._disabled = False
        self._listener: object | None = None
        self.last_error = ""

    def update_bindings(
        self,
        sounds: list[SoundItem],
        stop_all_hotkey: str,
        disabled: bool,
    ) -> None:
        """Rebuild global hotkey registrations from current configuration."""
        self._sounds = list(sounds)
        self._stop_all_hotkey = stop_all_hotkey
        self._disabled = disabled
        self._restart_listener()

    def set_disabled(self, disabled: bool) -> None:
        """Toggle global hotkey listening without dropping saved bindings."""
        self._disabled = disabled
        self._restart_listener()

    def stop(self) -> None:
        """Stop active global hotkey listener cleanly."""
        if self._listener is not None:
            try:
                self._listener.stop()  # type: ignore[attr-defined]
            except Exception:
                pass
            self._listener = None

    def _restart_listener(self) -> None:
        self.stop()
        if self._disabled:
            return

        mapping: dict[str, Callable[[], None]] = {}
        for item in self._sounds:
            pynput_key = to_pynput_combo(item.hotkey)
            if pynput_key:
                sid = item.id
                mapping[pynput_key] = lambda sound_id=sid: self._fire_sound(sound_id)

        stop_key = to_pynput_combo(self._stop_all_hotkey)
        if stop_key:
            mapping[stop_key] = self._fire_stop_all

        if not mapping:
            return

        try:
            listener = self._listener_factory(mapping)
            listener.start()  # type: ignore[attr-defined]
            self._listener = listener
            self.last_error = ""
        except Exception as exc:
            self.last_error = f"Global hotkey listener tidak dapat dijalankan: {exc}"

    def _fire_sound(self, sound_id: str) -> None:
        if not self._disabled:
            self._on_trigger(sound_id)

    def _fire_stop_all(self) -> None:
        if not self._disabled:
            self._on_stop_all()
