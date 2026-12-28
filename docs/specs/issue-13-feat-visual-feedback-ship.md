# [TECH SPEC] [FEAT] Issue #13: Indikator Playing, Level Meter, Disconnect Guard, & Rilis v0.1.0
- **Target GitHub Issue:** #13
- **Branch Terkait:** `feature/issue-13-visual-feedback-ship`
- **Traceability (`PRD.md`):** `[Covers: FR-07, RULE-07]`
- **Arsip Permanen:** `docs/specs/issue-13-feat-visual-feedback-ship.md`

## 1. Konsensus Arsitektur (Saran Mentor)
- **Thread-Safe UI Feedback (`EngineSignalBridge`):**
  - `AudioEngine` berjalan di background thread (`AudioMixerLoop`), sehingga callback `on_level`, `on_error`, dan `on_active_changed` WAJIB dikirim melalui Qt `Signal` (`EngineSignalBridge`) ke slot di Qt main thread.
  - `SoundCard` menampilkan border `#22C55E` + badge `"Sedang berbunyi"` saat `is_playing=True`.
  - `level_meter` di *Master Audio Bar* menampilkan nilai integer `0–100` dari level peak `AudioEngine`.
  - Saat perangkat audio terputus (`on_error`), `MainWindow.show_status_message(...)` menampilkan banner peringatan aman tanpa crash.
- **Rilis `/ship` (`v0.1.0`):**
  - Cek hygiene rahasia (`git ls-files .env .agents/mcp_config.json`), cetak `CHANGELOG.md` dan `README.md` (termasuk panduan singkat menjalankan `python -m soundboard.main` dan routing VB-Cable ke Discord/OBS/Meet/Zoom).

## 2. 🎨 Kontrak Antarmuka (Mode Tanpa Timeout — `DESIGN.md` Dark Studio)
- *Playing State* pada `SoundCard`: border `#22C55E` + label `"Sedang berbunyi"` berwarna `#22C55E`.
- *Level Meter* di *Master Audio Bar*: progress bar hijau `#22C55E` `0–100%`.
- *Device Disconnect Error Banner*: banner `#2B1518` border `#EF4444` di bawah *Header Bar* dengan tombol `Tutup`.
- **Status Kontrak Visual:** `✅ VISUAL CONTRACT: PASS`.

## 3. Blast Radius & Rencana Bottom-Up
- `src/soundboard/ui/sound_card.py`
- `src/soundboard/ui/main_window.py`
- `tests/test_ui_shell.py`
- `README.md`, `CHANGELOG.md`, `ROADMAP.md`
