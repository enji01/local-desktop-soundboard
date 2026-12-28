# [TECH SPEC] [FEAT] Issue #5: Mesin Audio Dual-Output & Real-Time Mic Mixing
- **Target GitHub Issue:** #5
- **Branch Terkait:** `feature/issue-5-dual-output-audio-engine`
- **Traceability (`PRD.md`):** `[Covers: FR-03, RULE-02, RULE-03]`
- **Arsip Permanen:** `docs/specs/issue-05-feat-dual-output-audio-engine.md`

## 1. Konsensus Arsitektur (Saran Mentor)
- **Pemisahan Matematika Audio vs Hardware Stream:**
  - `mixer.py` berisi fungsi murni berbasis `numpy` & `soundfile`: `decode_audio_file`, `resample_linear`, dan `mix_audio_buffers`. Dapat diuji 100% deterministik tanpa hardware audio.
  - `audio_engine.py` menggunakan 1 *mixer pump thread* deterministik yang menarik blok mic dari `deque(maxlen=4)` non-blocking (`InputStream` callback), mencampur suara aktif (`PlaybackVoice`), dan menulis blok identik ke `virtual_stream` dan `monitor_stream`.
- **Anti-Clip & Keselamatan (`RULE-02`, `RULE-03`):**
  - Penjumlahan sinyal mic + suara soundboard di-clip aman ke `[-1.0, 1.0]` (`float32`).
  - Monitor Headset hanya memutar audio soundboard (tidak menggemakan mic sendiri).
  - Error driver/device (`PortAudioError`) ditangkap aman dan dicatat ke `last_error` tanpa menjatuhkan UI.

## 2. Blast Radius & Rencana Bottom-Up
- **Berkas Baru:**
  1. `src/soundboard/mixer.py`
  2. `src/soundboard/audio_engine.py`
  3. `tests/test_mixer.py`
  4. `tests/test_audio_engine.py`
- **Berkas Dimodifikasi:**
  1. `src/soundboard/ui/main_window.py` (integrasi `AudioEngine`, `Stop All`, `AudioSetupDialog`, `closeEvent`)
  2. `src/soundboard/main.py`
  3. `ROADMAP.md`
