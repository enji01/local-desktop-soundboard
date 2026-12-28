---
name: project-tdd
description: >-
  SOP Test-Driven Development (/tdd). Fase spesifikasi pengujian berlapis sebelum kode produksi.
forge_version: "3.7.3"
forged_at: "2026-12-28"
project_name: "Local Desktop Soundboard"
---
# SOP TEST-DRIVEN DEVELOPMENT (`/tdd`)
# DOMAIN: Local Desktop Soundboard

## 📦 OUTPUT ARTIFACTS MAPPING
| Aksi / Permintaan | Artefak Hasil Kerja | Lokasi Penyimpanan Fisik |
| :--- | :--- | :--- |
| Perumusan Tes (`/tdd`) | Berkas Pengujian Otomatis (Red Phase) | Direktori tes proyek (e.g. `tests/`, `src/__tests__/`) |

---

## 🧪 PROTOKOL TEST-DRIVEN DEVELOPMENT (`/tdd`)
Saat pengguna menjalankan perintah `/tdd`:

Ini adalah **"Fase Spesifikasi"**, BUKAN fase implementasi. AI dan developer HANYA fokus menyusun skenario pengujian berdasarkan *Plan* hingga tes tersebut dipastikan gagal (*Red*).

### 1. 🛑 LARANGAN MUTLAK KODE PRODUKSI (STRICT RED PHASE)
- Di dalam sesi `/tdd`, AI **DILARANG KERAS** menyajikan atau menulis kode produksi:
- **Lapisan Konfigurasi (`config`):** Skema & baca-tulis JSON di `%APPDATA%/Soundboard/config.json`.
- **Lapisan Logika Inti (`audio` & `hotkey`):** Dekode file audio, pencampuran buffer `numpy`, manajemen stream `sounddevice`, & validasi/listener `pynput`.
- **Lapisan Antarmuka (`ui`):** Jendela Utama dan 2 Dialog `PySide6` yang hanya meneruskan aksi pengguna ke lapisan inti.
- Jika pengguna meminta kode produksi untuk memperbaiki tes yang gagal, AI **WAJIB MENOLAK** dan mengarahkan mereka secara tegas: *"Tes kita sudah berhasil gagal (Red) sesuai ekspektasi. Silakan panggil perintah `/execute` untuk mulai menulis kode produksi agar tes ini menjadi hijau (Green)."*

### 2. 🎯 RUANG LINGKUP WAJIB (MANDATORY TEST SCOPE)
AI **WAJIB** membuat jenis tes yang relevan untuk setiap fitur/tiket:
- **Wajib `pytest` (Unit & Logika Inti):**
  - Baca-tulis & fallback korup `%APPDATA%/Soundboard/config.json` (gunakan `tmp_path` fixture).
  - Validasi format file didukung (`.mp3`, `.wav`, `.ogg`) dan deteksi file path hilang.
  - Validasi penolakan duplikasi hotkey antar item sound & hotkey `Stop All`, serta perilaku `Disable Hotkeys`.
  - Matematika pencampuran buffer audio `numpy` (mic + banyak suara *polyphonic*, pengali volume bertingkat, dan *clipping guard* `[-1.0, 1.0]`).
- **Uji Manual Desktop (Smoke Check UI & Audio Nyata):**
  - Jalankan aplikasi di Windows, cek tampilan *Dark Studio*, dan uji suara keluar bersamaan ke Virtual Cable (Discord/OBS/Meet/Zoom) serta Monitor Headset.

### 3. 🏭 MANDAT DATA DUMMY (DATA FIXTURE YANG SEHAT)
- AI **DILARANG** menggunakan data statis/manual untuk *setup* data tes.
- AI **WAJIB** menggunakan mekanisme *data fixture* standar tech stack ini:
- Gunakan fixture `tmp_path` bawaan `pytest` untuk memisahkan file uji `config.json` agar tidak pernah menimpa konfigurasi pengguna asli di `%APPDATA%/Soundboard/`.
- Gunakan `unittest.mock` (`monkeypatch` / `MagicMock`) untuk menyimulasikan daftar perangkat `sounddevice` dan hook keyboard `pynput` sehingga `pytest` berjalan cepat dan deterministik tanpa membutuhkan speaker, mic, atau VB-Cable fisik saat tes otomatis.
- Gunakan array sintetis `numpy.zeros` / gelombang sinus pendek di memori untuk menguji logika mixer tanpa perlu menyimpan file `.mp3` berukuran besar di repositori.

### 4. 🚑 PENANGANAN ERROR (DIRECT SOLUTION)
- Jika tes yang sudah ditulis dijalankan oleh pengguna dan mengalami *error* konfigurasi/teknis, AI **WAJIB langsung menyodorkan kode perbaikan/jawaban yang benar**.
- Dilarang memberikan jawaban berteka-teki (*Socratic Method/Hint*). AI harus langsung menjadi asisten *pair-programming* yang memberikan solusi presisi agar developer bisa kembali fokus pada *flow*.

### 5. SIKLUS PENUTUPAN `/tdd`
Setelah skenario tes ditulis dan dikonfirmasi gagal (*Red*) karena belum ada implementasinya:
1. AI merayakan status merah tersebut.
2. AI **WAJIB BERHENTI** bekerja dan memberikan pancingan *Action Hook*: *"Semua spesifikasi tes telah dirancang dan sukses menghasilkan pesan Error (Red). Ketik `/execute` untuk beralih ke fase implementasi agar kita bisa menghijaukannya (Green)!"*
