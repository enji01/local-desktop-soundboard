# [TECH SPEC] [FEAT] Issue #11: Pemutaran Polyphonic & Kontrol Volume Bertingkat Auto-Save
- **Target GitHub Issue:** #11
- **Branch Terkait:** `feature/issue-11-polyphonic-volume-mixer`
- **Traceability (`PRD.md`):** `[Covers: FR-06, RULE-03, RULE-06]`
- **Arsip Permanen:** `docs/specs/issue-11-feat-polyphonic-volume-mixer.md`

## 1. Konsensus Arsitektur (Saran Mentor)
- **Live Per-Sound Volume & Polyphonic (`audio_engine.py`):**
  - Tambahkan `AudioEngine.set_sound_volume(sound_id, gain)` untuk mengubah `voice.gain` pada seluruh voice aktif secara *real-time* (di bawah `self._lock`), serta clamp aman `[0.0, 2.0]`.
  - Tambahkan cache dekode audio sederhana berbasis `(resolved_path, mtime_ns)` agar memicu pemutaran bertumpuk (*polyphonic*) yang cepat dan bebas stutter disk I/O.
- **Auto-Save Sliders (`sound_library.py` & `main_window.py`):**
  - Tambahkan `set_sound_volume(sounds, sound_id, volume)` di `sound_library.py`.
  - Hubungkan `card.volume_changed` dan 3 slider *Master Audio Bar* (`Mic Asli`, `Virtual Mic`, `Monitor`) langsung ke `AudioEngine` dan `save_config`.

## 2. 🎨 Kontrak Antarmuka (Mode Tanpa Timeout — `DESIGN.md` Dark Studio)
- **Master Audio Bar:** 3 slider sejajar (`0%–200%`) menampilkan persentase *tabular* langsung memperbarui mixer dan menyimpan ke `config.json`.
- **SoundCard Volume Slider:** Slider per kartu (`0%–200%`) langsung memengaruhi volume audio yang sedang berbunyi maupun pemutaran berikutnya.
- **Status Kontrak Visual:** `✅ VISUAL CONTRACT: PASS`.

## 3. Blast Radius & Rencana Bottom-Up
- `src/soundboard/audio_engine.py`, `src/soundboard/sound_library.py`, `src/soundboard/ui/main_window.py`
- `tests/test_audio_engine.py`, `tests/test_sound_library.py`, `tests/test_ui_shell.py`, `ROADMAP.md`
