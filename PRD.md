---
title: "Local Desktop Soundboard with Virtual Mic & Custom Hotkeys"
template: prd-light
version: 1.1.0
status: final
rigor_tier: academic
created: "2026-12-28"
updated: "2026-12-28"
---

# PRD — Local Desktop Soundboard

> **Delegasi Dokumen FORGE (Zero Duplication):**
> - **Arsitektur Teknis & Batasan Sistem:** [`.agents/rules/ARCHITECTURE.md`](./.agents/rules/ARCHITECTURE.md)
> - **Peta Jalan Eksekusi & Urutan Epik:** [`ROADMAP.md`](./ROADMAP.md)
> - **Panduan Visual (*Dark Studio*):** [`.agents/rules/DESIGN.md`](./.agents/rules/DESIGN.md)

---

## 1. Vision

Aplikasi **Local Desktop Soundboard** ini adalah utilitas desktop Windows berantarmuka sederhana (*Dark Studio*) yang memungkinkan satu operator lokal mengimpor file audio dari komputer sendiri, mengikatnya ke *custom global hotkey*, dan memutarnya secara *real-time* agar terdengar bersamaan dengan suara mikrofon asli di aplikasi komunikasi seperti **Discord, OBS, Google Meet, dan Zoom**.

Proyek ini dibangun dengan profil **`academic`** menggunakan **Python (`PySide6`, `sounddevice`, `numpy`, `soundfile`, `pynput`)** sehingga struktur kodenya bersih, mudah dibaca baris demi baris, namun tetap andal mencampur audio berlatensi rendah melalui perangkat **Virtual Audio Cable**.

---

## 2. Users and Journeys (`UJ-N`)

### Daftar Aktor
| Aktor | Jenis | Wewenang & Tanggung Jawab Utama |
| :--- | :--- | :--- |
| **Operator Lokal** | Manusia (Tunggal) | Mengimpor file audio lokal, merekam/mengedit custom hotkey, mengatur volume per-sound dan master mixer, memilih perangkat audio, serta memicu/menghentikan pemutaran suara. |
| **Sistem Latar (*Audio & Hotkey Engine*)** | Sistem Internal | Menangkap sinyal Mic Fisik, mendekode audio lokal, mencampur sinyal ke Virtual Audio Cable & Monitor Headset secara bersamaan, memantau *global hotkey*, dan menyimpan konfigurasi JSON. |
| **Penerima Eksternal (*External Audio Consumer*)** | Sistem Eksternal | Aplikasi komunikasi (Discord, OBS, Google Meet, Zoom) yang memilih perangkat Virtual Audio Cable sebagai sumber mikrofon. |

### Alur Bisnis End-to-End

```mermaid
flowchart LR
    A["File Audio Lokal (.mp3/.wav/.ogg)"] --> B["Aplikasi Soundboard (Python)"]
    C["Klik UI / Custom Global Hotkey"] --> B
    D["Mic Fisik Pengguna"] --> B
    B --> E["Virtual Audio Cable (Mic + Soundboard)"]
    B --> F["Headset / Speaker Monitor Lokal"]
    E --> G["Discord / OBS / Meet / Zoom"]
```

### User Journeys
- **`UJ-1` — Setup Perangkat Audio Pertama Kali:** Operator Lokal membuka dialog pengaturan perangkat audio, memilih **Mic Fisik**, **Virtual Audio Cable Output**, dan **Headset Monitor**, lalu menguji suara agar terdengar di Discord/OBS/Meet/Zoom sekaligus di headset sendiri.
- **`UJ-2` — Impor & Konfigurasi Sound:** Operator Lokal mengimpor file `.mp3`/`.wav`/`.ogg` dari komputer, memberi nama tampilan, merekam kombinasi *custom hotkey* unik (ditolak jika kembar), dan menyesuaikan volume item tersebut; seluruh perubahan tersimpan otomatis.
- **`UJ-3` — Pemutaran & Kontrol Harian Saat Berkomunikasi:** Saat sedang membuka aplikasi komunikasi atau game (*soundboard* di-*minimize*), Operator Lokal menekan *global hotkey* (atau mengklik kartu di UI) untuk memutar satu atau beberapa sound secara bertumpuk (*polyphonic*), mengatur keseimbangan slider mixer, menonaktifkan hotkey sementara lewat `Disable Hotkeys`, atau membungkam seluruh suara lewat `Stop All`.
- **`UJ-4` — Pemulihan File Hilang & Perangkat Terputus:** Jika file audio lokal dipindah/dihapus atau perangkat audio dicabut, aplikasi tidak mengalami *crash*, menampilkan penanda visual jelas pada kartu terkait (atau banner peringatan perangkat), dan mengizinkan relokasi file secara langsung.

---

## 3. Glossary

| Istilah | Definisi Resmi Proyek |
| :--- | :--- |
| **Virtual Audio Cable** | Driver perangkat audio virtual di Windows (contoh: VB-Cable) yang menerima campuran sinyal dari aplikasi agar terbaca sebagai mikrofon oleh Discord, OBS, Google Meet, dan Zoom. |
| **Audio Mixing (Passthrough)** | Penggabungan sinyal mikrofon fisik pengguna dan audio soundboard secara *real-time* menjadi satu keluaran menuju Virtual Audio Cable. |
| **Local Monitoring** | Pemutaran salinan suara soundboard ke headset/speaker lokal pengguna dengan pengatur volume terpisah. |
| **Polyphonic Playback** | Kemampuan memutar lebih dari satu file audio soundboard secara bersamaan (*overlap*). |
| **Global Hotkey** | Kombinasi tombol keyboard yang tetap memicu pemutaran atau *Stop All* meskipun jendela soundboard sedang tidak fokus atau di-*minimize*. |
| **Path Reference** | Penyimpanan alamat lokasi file audio asli di sistem berkas lokal tanpa menyalin file audio ke folder aplikasi. |

---

## 4. Rules (`RULE-N`)

- **`RULE-01` (Profil `academic`):** Kode dibangun secara konkret, modular secukupnya, dan mudah dipahami tanpa abstraksi enterprise yang berlebihan.
- **`RULE-02` (Mixing Otomatis di Dalam Aplikasi — `1A`):** Aplikasi wajib menangkap sinyal dari Mic Fisik pengguna, mencampurnya secara *real-time* dengan suara soundboard yang sedang diputar, dan mengirimkannya ke 1 perangkat Virtual Audio Cable agar kompatibel dengan aplikasi bermikrofon tunggal (Google Meet, Zoom, Discord).
- **`RULE-03` (Dual Output, Polyphonic, & Stop All — `2B`):** Suara soundboard wajib dikirim secara bersamaan ke Virtual Audio Cable dan Monitor Headset lokal. Pemutaran mendukung banyak suara bertumpuk (*polyphonic*) dan wajib memiliki aksi `Stop All` untuk menghentikan seluruh pemutaran aktif seketika.
- **`RULE-04` (Referensi Path Asli & Format Audio — `3A`):** Aplikasi hanya menyimpan path asli file audio tanpa menduplikasi file. Format audio yang didukung pada MVP minimal `.mp3`, `.wav`, dan `.ogg`. Jika file path tidak ditemukan, aplikasi wajib menjaga stabilitas (tanpa *crash*) dan menampilkan penanda status *"File hilang"* beserta aksi relokasi path.
- **`RULE-05` (Perilaku Global Hotkey — `4A`):** Hotkey aktif secara global saat aplikasi berjalan di latar belakang, wajib menolak penugasan kombinasi tombol yang sudah dipakai item lain atau `Stop All`, dan wajib tunduk pada status sakelar `Disable Hotkeys`.
- **`RULE-06` (Volume Bertingkat & Auto-Save Lokal — `5A`, `D1`):** Tersedia 4 titik kontrol volume: per-item sound, Mic Fisik, Output Virtual Mic, dan Monitor Headset. Seluruh data koleksi sound, hotkey, volume, dan pilihan perangkat otomatis disimpan ke `%APPDATA%/Soundboard/config.json`.
- **`RULE-07` (Struktur UI Sederhana — `L1`, `V1`):** Seluruh interaksi pemakaian harian berada di 1 jendela utama bernuansa *Dark Studio*, sedangkan konfigurasi perangkat audio dan edit item sound diletakkan pada 2 dialog ringkas (*pop-up modal*).

---

## 5. Features and Requirements (`FR-N`)

### Inventaris Layar Terkunci (Fase 2.2)
1. **Jendela Utama (`Main Soundboard Window`):**
   - *Header Bar*: tombol `+ Import Sound`, sakelar `Disable Hotkeys`, tombol + badge hotkey `Stop All`, dan tombol ikon Pengaturan Perangkat Audio.
   - *Sound Pad Grid*: kumpulan kartu sound (nama tampilan, badge hotkey, slider volume item, tombol edit/hapus, indikator status sedang berbunyi atau file hilang).
   - *Master Audio Bar (Footer)*: 3 slider master (*Volume Mic Asli*, *Volume Soundboard ke Mic*, *Volume Monitor Headset*) + indikator *audio level meter* sederhana.
2. **Dialog Tambah / Edit Sound & Rekam Hotkey (`Edit Sound Dialog`):** Ubah nama, rekam kombinasi hotkey anti-bentrok, pilih ulang path file jika hilang, hapus sound.
3. **Dialog Pengaturan Perangkat Audio (`Audio Device Setup Dialog`):** Dropdown pemilihan Mic Fisik, Output Virtual Audio Cable, dan Monitor Headset, plus panduan singkat jika driver Virtual Audio Cable belum terdeteksi.

### Functional Requirements (`FR-N`)
- **`FR-01` (Konfigurasi Persisten Lokal):** Operator Lokal dan Sistem Latar dapat memuat dan menyimpan otomatis seluruh daftar sound, path file, custom hotkey, nilai volume, status *Disable Hotkeys*, dan pilihan perangkat audio ke `%APPDATA%/Soundboard/config.json`.
- **`FR-02` (Kerangka UI Utama & Setup Perangkat Audio):** Operator Lokal dapat mengakses seluruh komponen Jendela Utama (*Header Bar*, *Sound Pad Grid*, *Master Audio Bar*) serta memilih Input Mic Fisik, Virtual Cable Output, dan Monitor Headset lewat Dialog Pengaturan Perangkat Audio (termasuk melihat petunjuk singkat apabila perangkat Virtual Audio Cable belum terdeteksi).
- **`FR-03` (Mesin Audio Dual-Output & Mic Mixing Real-Time):** Sistem Latar dapat membaca sinyal Mic Fisik secara kontinu, mencampurnya secara *real-time* dengan aliran pemutaran audio soundboard, lalu mengirim hasil campuran ke Virtual Audio Cable dan mengirimkan audio soundboard ke Monitor Headset secara bersamaan tanpa memblokir UI.
- **`FR-04` (Impor & Manajemen Koleksi Audio Lokal):** Operator Lokal dapat mengimpor file lokal berformat `.mp3`, `.wav`, dan `.ogg` melalui `+ Import Sound`, melihat penanda visual jelas ketika path file tidak ditemukan, serta mengubah nama tampilan, merelokasi file path, atau menghapus item sound melalui Dialog Edit Sound.
- **`FR-05` (Custom Global Hotkey, Anti-Bentrok, & Kontrol Darurat):** Operator Lokal dapat merekam kombinasi tombol keyboard sebagai *custom hotkey* per sound (dan untuk `Stop All`) dengan validasi penolakan bentrok, memicu suara meskipun aplikasi sedang di-*minimize*, mengabaikan seluruh hotkey sementara via sakelar `Disable Hotkeys`, dan membungkam seluruh audio aktif via `Stop All`.
- **`FR-06` (Pemutaran Polyphonic & Kontrol Volume Bertingkat):** Operator Lokal dapat memutar beberapa item audio secara bersamaan (*polyphonic*) serta mengatur volume per-sound di kartu maupun 3 *slider* master mixer (*Mic Asli*, *Output Virtual Mic*, *Monitor Headset*) yang langsung berpengaruh secara *real-time* dan tersimpan otomatis.
- **`FR-07` (Umpan Balik Visual & Penanganan Error Perangkat):** Operator Lokal dapat melihat indikator visual aktif pada kartu sound yang sedang diputar, memantau indikator *audio level meter* sederhana di bar bawah dengan tampilan tema *Dark Studio*, serta menerima pemberitahuan aman (tanpa *crash*) jika perangkat audio terputus saat aplikasi berjalan.

---

## 6. Non-Goals & MVP Scope

- **In-Scope MVP:** `FR-01` hingga `FR-07` beserta seluruh aturan `RULE-01` hingga `RULE-07`.
- **Out-of-Scope / Explicitly Deferred (Post-MVP):**
  - **Pemotong Durasi Audio (*Trim Start/End*) & *Auto-Loudness Normalization*:** Ditunda agar UI tetap sederhana dan pengembangan MVP berfokus pada keandalan routing audio & hotkey.
  - **Multi-Tab Kategori, Pencarian (*Search*), & *Minimize ke System Tray*:** Ditunda hingga kebutuhan koleksi sound melebihi kapasitas nyaman satu layar grid.
  - **Mode Pemicu *Hold-to-Play* / *Toggle Stop* Per-Tombol:** Ditunda untuk menyederhanakan UX hotkey awal dengan pola *One-Shot* + *Stop All*.
  - **Autentikasi Akun, Multi-Profil Pengguna, & *Remote Control* HP via Wi-Fi:** Tidak diperlukan untuk penggunaan desktop lokal tunggal.

---

## 7. Decisions

| Keputusan | Pilihan Terkunci | Alasan & Alternatif yang Ditinggalkan |
| :--- | :--- | :--- |
| Profil Proyek | `academic` | Menjaga kode tetap konkret, mudah dipahami, dan fokus pada keandalan inti dibanding arsitektur enterprise (`production`). |
| Strategi Mic | `1A` — Mixing di dalam app ke Virtual Cable | Mendukung aplikasi 1-input seperti Google Meet & Zoom tanpa mewajibkan mixer eksternal rumit seperti VoiceMeeter (`1B`). |
| Pemutaran & Monitor | `2B` — Dual Output + Polyphonic + Stop All | Pengguna mendengar sendiri suara yang keluar sambil bebas menumpuk efek, dibanding mode tunggal (`2A`) atau tanpa monitor (`2C`). |
| Pengelolaan File | `3A` — Path Asli + `.mp3/.wav/.ogg` | Menghindari duplikasi penyimpanan disk untuk file audio panjang (`3B`). |
| Perilaku Hotkey | `4A` — Global + Anti-Bentrok + Toggle + Stop All | Sederhana namun aman di tengah aktivitas lain, menunda mode Hold/Toggle per tombol (`4B`). |
| Volume & Simpan | `5A` + `D1` (`%APPDATA%/Soundboard/config.json`) | Mengatasi perbedaan loudness file internet sekaligus menjaga kebersihan repositori Git dibanding mode portable (`D2`). |
| Aktor & Layout | `1A` (Operator Tunggal) + `L1` (1 Jendela + 2 Dialog) + `V1` (*Dark Studio*) | Menghindari perpindahan tab (`L2`) saat kontrol darurat dibutuhkan cepat di tengah panggilan. |
| Tech Stack | `1A` — Python (`PySide6`, `sounddevice`, `numpy`, `soundfile`, `pynput`) | Sintaks paling mudah dipelajari untuk `academic` dibanding C#/WPF (`1B`) atau Rust/Tauri (`1C`), dengan engine C di balik `sounddevice`. |

---

## 8. Open Questions (`OQ-N`)

Tidak ada pertanyaan terbuka yang memblokir MVP saat ini.

---

## Business Decision & Revision Log (BDR)
<!-- PRD_REVISION_LOG_START -->
- **[2026-12-28] [BDR-001 — Baseline PRD]:** Pengesahan spesifikasi produk awal hasil `/forge-constitution` Tahap 1–2.
<!-- PRD_REVISION_LOG_END -->
