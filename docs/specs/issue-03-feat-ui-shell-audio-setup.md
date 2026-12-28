# [TECH SPEC] [FEAT] Issue #3: Kerangka UI Utama Dark Studio & Dialog Setup Perangkat Audio
- **Target GitHub Issue:** #3
- **Branch Terkait:** `feature/issue-3-ui-shell-audio-setup`
- **Traceability (`PRD.md`):** `[Covers: FR-02, RULE-07]`
- **Arsip Permanen:** `docs/specs/issue-03-feat-ui-shell-audio-setup.md`

## 1. Konsensus Arsitektur (Saran Mentor)
- **Enumerasi Perangkat Audio (`audio_devices.py`):** Query perangkat via `sounddevice.query_devices()`, filter perangkat duplikat lintas host API dengan memprioritaskan `Windows WASAPI` (lalu fallback ke `DirectSound`/`MME`), dan sediakan helper `has_virtual_cable(devices)` untuk mendeteksi nama perangkat Virtual Audio Cable (`"cable"`, `"vb-audio"`, `"virtual"`).
- **Pemisahan UI vs Logic:** Modul `audio_devices.py` murni Python + `sounddevice` (di-mock di `pytest`), sedangkan `PySide6` widget terisolasi di `src/soundboard/ui/`.

## 2. 🎨 Kontrak Antarmuka (Mode Tanpa Timeout — `DESIGN.md` Dark Studio)
1. **Field Data yang Sah Tampil:**
   - *Header Bar* (`52px`): Judul aplikasi ringkas (`Soundboard`), status badge hotkey (`Active` / `Hotkeys Disabled`).
   - *Sound Pad Grid*: Empty State awal (*"Belum ada sound lokal"*) + kartu sound (pada tiket ini menyiapkan kontainer grid & empty state).
   - *Master Audio Bar* (`68px`): Label + nilai persentase `Mic`, `Virtual Mic`, `Monitor` serta meter level horizontal sederhana.
   - *Audio Device Setup Dialog* (`440px` lebar): Dropdown `Mic Fisik (Input)`, `Virtual Audio Cable (Output)`, `Monitor Headset / Speaker (Output)`, dan banner panduan instalasi VB-Cable jika Virtual Cable tidak terdeteksi.
2. **Tombol Aksi & Handler:**
   - `+ Import Sound` (Header & Empty State CTA — terhubung slot placeholder siap dipakai di `E2-S1`).
   - `Disable Hotkeys` (Checkable toggle button — langsung memperbarui `config.hotkeys_disabled` & `save_config`).
   - `Stop All` (Tombol aksen merah `#EF4444` dengan badge shortcut — siap memicu `AudioEngine.stop_all()`).
   - `Audio Setup` (Membuka `AudioSetupDialog` dan menyimpan pilihan `AudioDeviceConfig` ke `config.json`).
   - `Simpan` / `Batal` pada `AudioSetupDialog`.
3. **5 State Wajib (0 Copy Leak Teknis):**
   - *Default:* Tema *Dark Studio* (`#121417` latar, `#1C1F26` panel, `#F3F4F6` teks).
   - *Empty:* Tampilan tengah rapi dengan ajakan mengimpor file audio pertama (`+ Import Sound`).
   - *Device Warning:* Banner peringatan ramah di `AudioSetupDialog` jika driver Virtual Audio Cable belum ditemukan, disertai link/petunjuk singkat `vb-audio.com/Cable`.
   - *Hotkeys Disabled:* Tombol `Disable Hotkeys` menyala aksen kuning `#F59E0B` sebagai tanda pengingat.
   - *Focus:* Focus ring `#3B82F6` saat navigasi keyboard.
4. **Visual Scope Lock:** Tidak menambah tab kategori, search bar, atau editor trim audio (sesuai `Non-Goals` di `PRD.md`).
5. **Status Kontrak Visual:** `✅ VISUAL CONTRACT: PASS` (terkalibrasi langsung terhadap `.agents/rules/DESIGN.md`).

## 3. Blast Radius & Rencana Bottom-Up
- **Berkas Baru:**
  1. `src/soundboard/audio_devices.py`
  2. `src/soundboard/ui/__init__.py`
  3. `src/soundboard/ui/theme.py`
  4. `src/soundboard/ui/audio_setup_dialog.py`
  5. `src/soundboard/ui/main_window.py`
  6. `tests/test_audio_devices.py`
- **Berkas Dimodifikasi:**
  1. `src/soundboard/main.py` (luncurkan `QApplication` + `MainWindow`)
  2. `ROADMAP.md`
