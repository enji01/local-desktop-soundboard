"""Local audio collection CRUD, extension checks, and missing-file detection."""

import uuid
from pathlib import Path

from soundboard.models import SoundItem, clamp_volume

SUPPORTED_EXTENSIONS = frozenset({".mp3", ".wav", ".ogg"})


def is_supported_audio(file_path: Path | str) -> bool:
    """Return True if path has an allowed MVP audio extension."""
    return Path(file_path).suffix.lower() in SUPPORTED_EXTENSIONS


def is_file_available(item: SoundItem) -> bool:
    """Return True if the referenced local audio file exists on disk."""
    if not item.file_path:
        return False
    return Path(item.file_path).is_file()


def _generate_unique_id(existing_sounds: list[SoundItem]) -> str:
    existing_ids = {item.id for item in existing_sounds}
    while True:
        candidate = f"snd-{uuid.uuid4().hex[:8]}"
        if candidate not in existing_ids:
            return candidate


def create_sound_item(
    file_path: Path | str,
    existing_sounds: list[SoundItem],
) -> SoundItem:
    """Validate local audio file path and build a SoundItem without copying the file."""
    path_obj = Path(file_path)
    if not is_supported_audio(path_obj):
        raise ValueError(
            f"Format audio tidak didukung: '{path_obj.suffix}'. Gunakan .mp3, .wav, atau .ogg."
        )
    display_name = path_obj.stem.strip() or path_obj.name
    return SoundItem(
        id=_generate_unique_id(existing_sounds),
        name=display_name,
        file_path=str(path_obj.resolve()),
    )


def update_sound_item(
    sounds: list[SoundItem],
    sound_id: str,
    name: str | None = None,
    file_path: str | None = None,
    hotkey: str | None = None,
) -> list[SoundItem]:
    """Return updated list of SoundItems after modifying the matching ID."""
    updated: list[SoundItem] = []
    for item in sounds:
        if item.id != sound_id:
            updated.append(item)
            continue
        new_name = name.strip() if name is not None and name.strip() else item.name
        new_path = (
            file_path.strip() if file_path is not None and file_path.strip() else item.file_path
        )
        new_hotkey = item.hotkey if hotkey is None else hotkey.strip()
        updated.append(
            SoundItem(
                id=item.id,
                name=new_name,
                file_path=new_path,
                hotkey=new_hotkey,
                volume=item.volume,
            )
        )
    return updated


def delete_sound_item(sounds: list[SoundItem], sound_id: str) -> list[SoundItem]:
    """Return list of SoundItems excluding the specified ID."""
    return [item for item in sounds if item.id != sound_id]


def set_sound_volume(sounds: list[SoundItem], sound_id: str, volume: float) -> list[SoundItem]:
    """Return updated SoundItems with clamped volume applied to matching sound_id."""
    clamped = clamp_volume(volume, default=1.0)
    updated: list[SoundItem] = []
    for item in sounds:
        if item.id == sound_id:
            updated.append(
                SoundItem(
                    id=item.id,
                    name=item.name,
                    file_path=item.file_path,
                    hotkey=item.hotkey,
                    volume=clamped,
                )
            )
        else:
            updated.append(item)
    return updated
