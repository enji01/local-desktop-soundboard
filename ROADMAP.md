# DEVELOPMENT ROADMAP — Local Desktop Soundboard

> **Kompas Eksekusi & Urutan Kerja Proyek**  
> **Sumber Kebenaran Bisnis, Aktor, Aturan (`RULE-N`), & Fitur Ditunda (`Non-Goals`):** [PRD.md](./PRD.md)  
> **Sumber Kebenaran Arsitektur Teknis:** [.agents/rules/ARCHITECTURE.md](./.agents/rules/ARCHITECTURE.md)

---

## ⚡ Epik 0: Pra-Sprint & Bootstrap Lingkungan
> ⚡ Mode Bootstrap: Item di Epik 0 tidak perlu melalui SOP `/feature-spec`–`/review`. Cukup minta AI mengeksekusinya langsung lalu commit ke `main` sebelum memulai Epik 1.

- [x] **E0-01** `[Manual/Setup]` Eksekusi `ONBOARDING.md` (verifikasi Python 3.8+, instalasi pustaka `PySide6`, `sounddevice`, `numpy`, `soundfile`, `pynput`, `pytest`, `ruff`, setup MCP lokal, serta pemasangan driver Virtual Audio Cable seperti VB-Cable di Windows).
- [x] **E0-02** Kalibrasi final `.agents/rules/DESIGN.md` untuk panduan tampilan sederhana bertema *Dark Studio*.

---

## 🧱 Epik 1: Fondasi Aplikasi & Mesin Audio Inti (*Foundational — Riskiest Path First*)
> 🛡️ Mulai Epik 1–3, setiap item WAJIB masuk lewat `/feature-spec` (tautkan `(Issue #X)`) dan hanya dicentang `- [x]` setelah lulus `/review`.

- [x] **E1-S1** *(Blocking Prerequisite)* **[Covers: FR-01, RULE-01, RULE-06]** — Inisialisasi struktur proyek Python (`PySide6`) beserta sistem baca-tulis konfigurasi persisten di `%APPDATA%/Soundboard/config.json` (Issue #1).
- [x] **E1-S2** *(Depends: E1-S1)* **[Covers: FR-02, RULE-07]** — Pembangunan kerangka Jendela Utama (*Header Bar*, *Sound Pad Grid*, *Master Audio Bar*) dan Dialog Pengaturan Perangkat Audio (pemilihan Mic Fisik, Virtual Cable Output, Monitor Headset, serta panduan singkat jika Virtual Cable belum terdeteksi) (Issue #3).
- [x] **E1-S3** *(Depends: E1-S2)* **[Covers: FR-03, RULE-02, RULE-03]** — Mesin Audio Dual-Output inti (*real-time Audio Mixer* menggabungkan sinyal Mic Fisik + pemutaran 1 file audio uji menuju Virtual Audio Cable dan Monitor Headset sekaligus) (Issue #5).
- **🏁 Checkpoint Demo Epik 1:** Perangkat Mic Fisik, Virtual Cable, dan Headset dapat dipilih di aplikasi, lalu suara bicara + 1 klip audio uji terbukti keluar bersamaan di Discord / Google Meet / Zoom dan di headset lokal.

---

## 🛠️ Epik 2: Pembangunan "Dapur" (Koleksi Audio Lokal & Global Hotkey)
- [x] **E2-S1** `[P]` *(Depends: E1-S3)* **[Covers: FR-04, RULE-04]** — Manajemen koleksi audio lokal: tombol `+ Import Sound` (`.mp3`, `.wav`, `.ogg`), penyimpanan path asli, deteksi visual file hilang tanpa *crash*, serta Dialog Edit Sound (ubah nama, relokasi path, hapus item) (Issue #7).
- [x] **E2-S2** `[P]` *(Depends: E1-S3)* **[Covers: FR-05, RULE-05]** — Sistem Custom Global Hotkey: perekam kombinasi tombol unik anti-bentrok, *global listener* aktif saat aplikasi di-*minimize*, sakelar `Disable Hotkeys`, serta tombol & hotkey `Stop All` (Issue #9).
- **🏁 Checkpoint Demo Epik 2:** Pengguna dapat mengimpor koleksi audio lokal sendiri, menetapkan custom hotkey bebas bentrok, memicu suara saat fokus di aplikasi lain, menonaktifkan hotkey sementara, dan membungkam audio via `Stop All`.

---

## 🚀 Epik 3: Penyempurnaan "Etalase" (Polyphonic, Mixer Bertingkat, & Rilis)
- [x] **E3-S1** `[P]` *(Depends: E2-S1, E2-S2)* **[Covers: FR-06, RULE-03, RULE-06]** — Dukungan pemutaran bertumpuk (*polyphonic*) dan kontrol volume bertingkat (*slider* volume per-sound di kartu + 3 *slider* master mixer: Mic Asli, Output Virtual Mic, Monitor Headset) dengan *auto-save* (Issue #11).
- [x] **E3-S2** *(Depends: E3-S1)* **[Covers: FR-07, RULE-07]** — Umpan balik visual & tema *Dark Studio*: indikator visual kartu yang sedang berbunyi, *audio level meter* sederhana di bar bawah, penanganan perangkat audio terputus secara aman, serta pembungkusan rilis (`/ship`) (Issue #13).
- **🏁 Checkpoint Demo Epik 3:** Aplikasi Local Desktop Soundboard berantarmuka sederhana siap dipakai harian pada Discord, OBS, Google Meet, dan Zoom.

---

## 🤝 Execution Order & Parallel Team Strategy
1. **Fase Blocking (Fondasi & Jalur Paling Berisiko):** Selesaikan **Epik 0 & Epik 1** terlebih dahulu agar struktur konfigurasi `%APPDATA%/Soundboard/config.json`, kerangka UI utama, dan mesin campuran audio ke Virtual Cable terbukti berjalan mulus sebelum membangun fitur CRUD maupun hotkey.
2. **Fase Paralel (Setelah Epik 1 Hijau):** Item bertanda `[P]` di Epik 2 (`E2-S1` Manajemen File Lokal & `E2-S2` Global Hotkey Listener) menyentuh modul yang terpisah sehingga aman dikerjakan secara paralel pada cabang Git terisolasi (`feature/issue-XX-...`) tanpa konflik.
