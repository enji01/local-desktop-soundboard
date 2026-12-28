# Changelog

Seluruh perubahan penting pada **Local Desktop Soundboard** dicatat pada berkas ini mengikuti standar Semantic Versioning.

## [v0.1.0] — 2026-12-28

### ✨ Fitur Baru (`feat`)
- **Indikator Visual & Rilis Awal (`E3-S2`):** Indikator kartu sedang berbunyi (`#22C55E`), *audio level meter* sinyal output real-time di bar bawah, penanganan perangkat terputus aman via Qt Signal bridge, serta panduan penggunaan di `README.md`.
- **Polyphonic & Kontrol Volume Bertingkat (`E3-S1`, #12):** Pemutaran beberapa suara secara bersamaan, *slider* volume per-sound yang mengubah gain aktif secara *real-time*, 3 *slider* master mixer (`Mic Asli`, `Virtual Mic`, `Monitor`), dan *auto-save* ke `%APPDATA%/Soundboard/config.json`.
- **Custom Global Hotkey Anti-Bentrok (`E2-S2`, #10):** Perekam kombinasi tombol keyboard di `EditSoundDialog`, validasi tolak duplikasi antar item maupun `Stop All`, listener latar belakang `pynput` lintas jendela, dan sakelar cepat `Disable Hotkeys`.
- **Manajemen Koleksi Audio Lokal (`E2-S1`, #8):** Impor `.mp3`, `.wav`, dan `.ogg` berbasis path asli tanpa duplikasi file, penanda visual *"File hilang"*, serta dialog edit/relokasi/hapus sound.
- **Mesin Audio Dual-Output (`E1-S3`, #6):** Dekode & resample otomatis ke 48kHz stereo, pencampuran real-time Mic Fisik + soundboard (`[-1.0, 1.0]` clipping guard) menuju Virtual Audio Cable dan Monitor Headset sekaligus.
- **Antarmuka Dark Studio & Setup Perangkat (`E1-S2`, #4):** Jendela utama 1 layar (*Header Bar*, *Sound Pad Grid*, *Master Audio Bar*) dan `AudioSetupDialog` dengan deteksi VB-Cable.
- **Fondasi Proyek & Persistensi Config (`E1-S1`, #2):** Struktur paket `src/soundboard/` dan baca-tulis atomik `%APPDATA%/Soundboard/config.json` dengan fallback aman.

### 🔧 Pemeliharaan & Fondasi (`chore`)
- Bootstrap konstitusi FORGE (`PRD.md`, `ROADMAP.md`, `ONBOARDING.md`, `.agents/`), lingkungan `.venv`, `requirements.txt`, dan repositori GitHub `main`.
