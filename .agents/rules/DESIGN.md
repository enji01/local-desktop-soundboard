---
trigger: model_decision
description: "Load whenever designing UI layouts, styling CSS/Tailwind/Flutter themes, selecting color tokens, typography, spacing, running /prototype, auditing visual UI quality, or recording Design Decision Records (DDR) for Local Desktop Soundboard."
---
<!-- forge_meta: version="3.7.3" forged_at="2026-12-28" project="Local Desktop Soundboard" -->
# DESIGN CONSTITUTION: Local Desktop Soundboard

> 🎨 **KONSTITUSI VISUAL TUNGGAL PROYEK (KHUSUS FRONTEND / FULLSTACK)**
> Dokumen ini adalah kembaran `.agents/rules/ARCHITECTURE.md` khusus ranah visual & interaksi. Seluruh perancangan di `/prototype`, penulisan komponen di `/execute`, dan verifikasi di `/review` **WAJIB** selaras dengan 7 pilar di dokumen ini agar seluruh halaman aplikasi memiliki satu jiwa visual yang utuh (*Zero Frankenstein UI & Zero AI Slop*). Meski demikian, dokumen ini bukan dogma mati: jika saat `/design-review` ditemukan cacat UX/kontras/domain berbasis bukti, AI wajib mengkritisinya dan mencatat revisi resmi melalui **DDR Log** di bawah.

---

## 1. Creative North Star & Brand Tone
- **Arah Rasa & Karakter Visual Awal:** Dark Studio Minimalis & Tegas (V1): Antarmuka gelap nyaman di mata (#121417 hingga #1E2229) agar serasi di samping Discord/OBS saat malam hari, kontras teks jernih, grid kartu tombol sound rapi dengan indikator aktif berwarna aksen terang yang jelas, serta nol elemen dekoratif berlebihan.

- **Palet Warna *Dark Studio* (`V1`):**
  - Latar Utama (*Window Background*): `#121417`
  - Permukaan Kartu & Panel (*Card Surface*): `#1C1F26`
  - Permukaan Hover / Interaktif: `#252A34`
  - Garis Batas Halus (*Border*): `#2E3440`
  - Teks Utama & Sekunder: `#F3F4F6` (utama) dan `#9CA3AF` (label hotkey/sekunder)
  - Warna Aksen & Status: `#3B82F6` (aksi utama/fokus), `#22C55E` (indikator kartu sedang aktif berbunyi & level sinyal aman), `#EF4444` (tombol `Stop All` & penanda error/file hilang), `#F59E0B` (status `Disable Hotkeys` aktif)
- **Tipografi & Hierarki Sederhana:** Gunakan font bawaan OS Windows yang bersih (`Segoe UI`, ukuran 13px–14px untuk judul sound, 11px–12px *monospace* atau *badge* untuk kombinasi hotkey, serta *tabular numbers* pada indikator persentase volume).
- **Tata Letak `L1` (1 Jendela Utama + 2 Dialog):**
  - *Header Bar* (tinggi ringkas `52px` di atas): `+ Import Sound`, sakelar `Disable Hotkeys`, tombol `Stop All` (+ badge hotkey), dan ikon `Audio Setup`.
  - *Sound Pad Grid* (area utama dapat di-scroll): kartu grid seragam berisi nama sound, badge hotkey, status aktif/hilang, slider volume item, dan tombol Edit.
  - *Master Audio Bar* (footer tetap `68px` di bawah): 3 slider sejajar (*Mic Asli*, *Virtual Output*, *Monitor Headset*) + *level meter* sederhana.

## 2. Token Ukuran, Spacing, & Radius (`PySide6` Dark Studio)
- **Window & Dialog Geometry:**
  - Ukuran default Jendela Utama: `920 × 620 px` (minimum `720 × 480 px` agar 3–4 kolom kartu sound tetap nyaman dibaca).
  - Ukuran Dialog Ringkas (`Edit Sound` & `Audio Device Setup`): lebar tetap `420–460 px`, tinggi adaptif konten.
- **Grid & Spacing Scale (`4px` base):**
  - Padding luar kontainer utama: `16px`; jarak antar seksi (*Header* / *Grid* / *Footer*): `12px`.
  - *Sound Pad Grid*: jarak antar kartu `12px`, lebar kartu target `195–220 px`, padding dalam kartu `12px`, jarak antar elemen di dalam kartu `8px`.
- **Border Radius & Elevation:**
  - Kartu sound & panel kontrol: `8px`; tombol aksi & input field: `6px`; badge hotkey & status pill: `4px`.
  - Hindari drop shadow berat; gunakan kontras permukaan (`#1C1F26` di atas `#121417`) dan border `1px solid #2E3440`.
- **State Interaktif & Aksesibilitas:**
  - *Hover kartu*: background `#252A34`, border `#3B82F6`.
  - *Sedang Berbunyi (`Playing`)*: border `2px solid #22C55E` + titik indikator `#22C55E`.
  - *File Hilang (`Missing`)*: border `1px solid #EF4444` + label peringatan `#EF4444` (kartu tetap bisa diklik untuk Edit/Relokasi, tanpa crash).
  - *Focus Ring Keyboard*: `2px solid #3B82F6` agar navigasi Tab tetap terlihat jelas.
- **Empty State Awal:** Jika belum ada sound yang diimpor, tampilkan area tengah sederhana dengan pesan singkat dan 1 tombol CTA `+ Import Sound`.

---

## 8. Protokol Perubahan Desain (Design Decision Records / DDR)
Dokumen ini dikalibrasi tuntas pada **Epik 0 (Pra-Sprint Bootstrap)**. Jika di tengah pengembangan tim menyepakati perubahan besar pada palet warna, pasangan font, atau anatomi komponen inti, AI dan UI Lead **WAJIB** mencatatnya sebagai entri DDR di bawah ini (dilarang mengubah gaya visual secara sepihak di satu halaman saja!):

```markdown
### [DDR-YYYY-MM-DD]: <Judul Perubahan Visual>
- **Status:** [Disahkan / Digantikan]
- **Alasan Perubahan:** <Mengapa penyesuaian visual ini dibutuhkan?>
- **Keputusan Token / Aturan Baru:** <Rincian perubahan palet/font/radius>
- **Komponen Terdampak:** <Daftar berkas/halaman yang diselaraskan>
```

<!-- DDR_LOG_START -->
<!-- Catatan: Entri DDR baru ditambahkan tepat di bawah baris ini dan dilindungi otomatis saat /forge-update. -->
<!-- DDR_LOG_END -->
