---
trigger: model_decision
description: "Load whenever designing features, modifying core/database/auth/API/state architecture, checking system actors or third-party integrations, or recording Architecture Decision Records (ADR) for Local Desktop Soundboard."
---
<!-- forge_meta: version="3.7.3" forged_at="2026-12-28" project="Local Desktop Soundboard" -->
# ARCHITECTURE BLUEPRINT: Local Desktop Soundboard

> Dokumen ini memetakan rancangan makro sistem. Seluruh tiket dan fitur yang digarap melalui `/feature-spec` wajib berkiblat pada fondasi arsitektur di dokumen ini.

## 1. Peta Aktor & Peran (Role-Based Access)
Operator Lokal Tunggal (pengguna di PC Windows yang mengimpor audio, mengatur hotkey & volume, memilih perangkat, serta memicu/menghentikan suara), Sistem Latar (Audio Mixer & Global Hotkey Listener yang menangkap mic fisik, memutar audio lokal, dan menulis config.json), serta Penerima Eksternal (Discord, OBS, Google Meet, Zoom yang membaca Virtual Audio Cable sebagai mikrofon). Tanpa login atau akun.

## 2. Desain Sistem & Infrastruktur
- **Pendekatan Arsitektur:** Arsitektur Desktop Monolith ringan & linear (academic ZPD): pemisahan jelas namun sederhana antara lapisan Audio Engine (thread callback sounddevice + numpy mixer), Hotkey Listener (pynput daemon thread yang mengirim sinyal aman ke Qt UI), Config Storage (%APPDATA%/Soundboard/config.json), dan GUI PySide6 (1 Jendela Utama + 2 Dialog Ringkas).
- **Pola Komunikasi (FE/BE):** Aplikasi desktop tunggal berbasis Python (tanpa pemisahan client-server web atau REST API). Lapisan UI PySide6 hanya mengurus tampilan dan interaksi tombol/slider, sedangkan logika pemrosesan audio, validasi hotkey, dan persistensi JSON dipisah ke modul Python murni agar dapat diuji langsung dengan pytest.

## 3. Lapisan Keamanan & Autentikasi
Tidak membutuhkan login/autentikasi pengguna karena beroperasi 100% lokal untuk operator tunggal. Fokus keamanan dasar: validasi ekstensi & keberadaan file audio lokal sebelum dibaca, penanganan aman path Windows tanpa crash saat file hilang/dipindah, penolakan duplikasi hotkey, serta perlindungan agar tidak ada token sensitif (seperti GitHub PAT MCP) yang masuk ke repositori Git.

## 4. Penanganan Celah Bisnis & Edge Cases
1) Jalur Mic (1A): Mixing otomatis Mic Fisik + Soundboard di dalam app ke 1 Virtual Audio Cable (kompatibel Discord/Meet/Zoom). 2) Monitoring & Playback (2B): Dual Output (Virtual Mic + Monitor Headset lokal), polyphonic overlap, & tombol/hotkey Stop All. 3) Koleksi Audio (3A): Referensi path asli tanpa duplikasi file + penanda file hilang + format minimal .mp3/.wav/.ogg. 4) Global Hotkey (4A): Aktif di background, anti-bentrok antar item & Stop All, sakelar Disable Hotkeys. 5) Volume & Persistensi (5A + D1): Volume per-sound, 3 master mixer (Mic Asli, Virtual Output, Monitor), & auto-save ke %APPDATA%/Soundboard/config.json. 6) Layout (L1 + V1): 1 Jendela Utama + 2 Dialog (Edit Sound & Audio Setup) bertema Dark Studio.

*(Catatan Sumber Kebenaran Bisnis: Rincian lengkap aturan bisnis `RULE-N`, kamus istilah `Glossary`, `User Journeys (UJ-N)`, batas `Non-Goals`, dan log revisi bisnis `BDR` hidup di berkas **`PRD.md`** di root proyek—dokumen ini fokus pada arsitektur teknis & ADR.)*

## 5. Integrasi Eksternal & Layanan Pihak Ketiga
Ketergantungan sistem eksternal: Driver Virtual Audio Cable di Windows (contoh: VB-Cable) sebagai perangkat jembatan output aplikasi menuju input mic Discord/OBS/Meet/Zoom. Pustaka Python lokal: PySide6, sounddevice (PortAudio), numpy, soundfile (libsndfile), pynput, dan pytest. Alat AI aktif: Agent-LSP (Python/Pyright) & MCP GitHub (opsional bila di-push ke GitHub).

## 6. Protokol Perubahan Arsitektur (Architecture Decision Records / ADR)
Dokumen ini bukan artefak statis mati. Jika dalam perjalanan pengembangan terjadi perubahan arsitektur fundamental (misal penggantian library/framework, perubahan pola state management, migrasi autentikasi, atau penambahan integrasi infrastruktur baru), tim dan AI **WAJIB** mencatatnya dalam bentuk ADR di bagian bawah dokumen ini.

AI dan Developer **DILARANG KERAS** merombak arsitektur sistem secara diam-diam tanpa mencatat riwayat keputusan ADR!

### Format Entri ADR:
Setiap keputusan arsitektur baru dicatat secara berurutan kronologis menggunakan format baku:

```markdown
### [ADR-YYYY-MM-DD]: <Judul Keputusan Singkat>
- **Status:** [Disahkan / Digantikan]
- **Konteks & Masalah:** <Mengapa perubahan ini diperlukan?>
- **Pilihan yang Dipertimbangkan:** <Daftar opsi yang dievaluasi beserta trade-off-nya>
- **Keputusan:** <Solusi yang dipilih dan disahkan oleh Tech Lead>
- **Konsekuensi & Dampak:** <Dampak positif, harga teknis/trade-off, dan area berkas yang terdampak>
```

<!-- ADR_LOG_START -->
<!-- Catatan: Entri ADR baru ditambahkan tepat di bawah baris ini oleh tim saat evolusi sistem berlangsung. -->
<!-- ADR_LOG_END -->

