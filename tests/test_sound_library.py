import pytest

from soundboard.models import SoundItem
from soundboard.sound_library import (
    create_sound_item,
    delete_sound_item,
    is_file_available,
    is_supported_audio,
    set_sound_volume,
    update_sound_item,
)


def test_is_supported_audio_accepts_mp3_wav_ogg_case_insensitive():
    assert is_supported_audio("clip.mp3") is True
    assert is_supported_audio("CLIP.WAV") is True
    assert is_supported_audio("effect.Ogg") is True
    assert is_supported_audio("notes.txt") is False
    assert is_supported_audio("video.mp4") is False


def test_create_sound_item_uses_original_path_and_stem_name(tmp_path):
    audio_file = tmp_path / "Airhorn_Effect.wav"
    audio_file.write_bytes(b"RIFFfake")

    item = create_sound_item(audio_file, existing_sounds=[])
    assert item.name == "Airhorn_Effect"
    assert item.file_path == str(audio_file.resolve())
    assert is_file_available(item) is True

    audio_file.unlink()
    assert is_file_available(item) is False


def test_create_sound_item_rejects_unsupported_extension(tmp_path):
    bad_file = tmp_path / "readme.txt"
    bad_file.write_text("hello", encoding="utf-8")

    with pytest.raises(ValueError, match="Format audio tidak didukung"):
        create_sound_item(bad_file, existing_sounds=[])


def test_update_and_delete_sound_item():
    items = [
        SoundItem(id="a1", name="One", file_path="C:/one.wav"),
        SoundItem(id="a2", name="Two", file_path="C:/two.mp3"),
    ]

    updated = update_sound_item(items, "a1", name="One Renamed", file_path="D:/one.wav")
    assert updated[0].name == "One Renamed"
    assert updated[0].file_path == "D:/one.wav"

    remaining = delete_sound_item(updated, "a1")
    assert [i.id for i in remaining] == ["a2"]


def test_set_sound_volume_updates_and_clamps():
    items = [SoundItem(id="a1", name="One", file_path="C:/one.wav", volume=1.0)]
    updated = set_sound_volume(items, "a1", 3.5)
    assert updated[0].volume == 2.0

