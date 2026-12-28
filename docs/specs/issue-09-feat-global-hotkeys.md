# [TECH SPEC] [FEAT] Issue #9: Sistem Custom Global Hotkey, Anti-Bentrok, & Stop All
- **Target GitHub Issue:** #9
- **Branch Terkait:** `feature/issue-9-global-hotkeys`
- **Traceability (`PRD.md`):** `[Covers: FR-05, RULE-05]`
- **Arsip Permanen:** `docs/specs/issue-09-feat-global-hotkeys.md`

## 1. Konsensus Arsitektur (Saran Mentor)
- **Normalisasi & Validasi Bentrok (`hotkey_manager.py`):**
  - `normalize_hotkey("Shift + Ctrl + 1")` menghasilkan bentuk kanonik `"ctrl+shift+1"` (urutkan modifier: `ctrl`, `alt`, `shift`, `meta` + key lowercase).
  - `to_pynput_combo("ctrl+shift+1")` menghasilkan `"<ctrl>+<shift>+1"` sesuai format `pynput.keyboard.GlobalHotKeys`.
  - `find_hotkey_conflict(sounds, candidate, exclude_sound_id, stop_all_hotkey)` menolak bentrok dengan item sound lain maupun `Stop All`.
- **Thread-Safety (`pynput` -> `PySide6`):**
  - `GlobalHotkeyService` membungkus `pynput.keyboard.GlobalHotKeys` (di-inject lewat parameter `listener_factory` agar dapat di-mock di `pytest`).
  - Saat `disabled=True` (`Disable Hotkeys`), seluruh callback pemicu diabaikan.
  - `MainWindow` menggunakan `HotkeyBridge(QObject)` ber-`Signal` untuk meneruskan pemicu dari thread `pynput` ke Qt main thread secara aman.

## 2. 🎨 Kontrak Antarmuka (Mode Tanpa Timeout — `DESIGN.md` Dark Studio)
1. **EditSoundDialog (`Rekam Hotkey`):**
   - Input `Custom Hotkey` dilengkapi tombol `Rekam Hotkey` (menangkap kombinasi keyboard via `QKeySequenceEdit` / tombol rekam) dan tombol `Hapus Hotkey`.
   - Error banner inline `#EF4444`: *"Hotkey '...' sudah dipakai oleh '...'. Pilih kombinasi lain."*
2. **Header Bar (`Stop All` & `Disable Hotkeys`):**
   - Tombol `Disable Hotkeys` tetap sinkron dengan `GlobalHotkeyService.set_disabled(checked)`.
   - `Stop All (ctrl+shift+s)` memicu `AudioEngine.stop_all()` baik via klik maupun global hotkey.
3. **Status Kontrak Visual:** `✅ VISUAL CONTRACT: PASS`.

## 3. Blast Radius & Rencana Bottom-Up
- **Berkas Baru:**
  1. `src/soundboard/hotkey_manager.py`
  2. `tests/test_hotkey_manager.py`
- **Berkas Dimodifikasi:**
  1. `src/soundboard/ui/edit_sound_dialog.py`
  2. `src/soundboard/ui/main_window.py`
  3. `src/soundboard/main.py`
  4. `tests/test_ui_shell.py`
  5. `ROADMAP.md`
