# [TECH SPEC] [FEAT] Issue #7: Manajemen Koleksi Audio Lokal, Deteksi File Hilang, & Edit Dialog
- **Target GitHub Issue:** #7
- **Branch Terkait:** `feature/issue-7-sound-library-crud`
- **Traceability (`PRD.md`):** `[Covers: FR-04, RULE-04]`
- **Arsip Permanen:** `docs/specs/issue-07-feat-sound-library-crud.md`

## 1. Konsensus Arsitektur (Saran Mentor)
- **Modul Murni `sound_library.py`:** Pisahkan validasi ekstensi (`.mp3`, `.wav`, `.ogg`), deteksi file hilang (`Path(item.file_path).is_file()`), pembuatan `SoundItem` dengan ID unik, pembaruan nama/path, dan penghapusan dari daftar ke modul Python murni.
- **Tanpa Duplikasi File (`RULE-04`):** Simpan `str(Path(file_path).resolve())` tanpa menyalin file ke folder internal aplikasi.

## 2. 🎨 Kontrak Antarmuka (Mode Tanpa Timeout — `DESIGN.md` Dark Studio)
1. **Field Data Sah:**
   - `SoundCard` (`195–220px` lebar target, `8px` radius): Nama tampilan, badge hotkey (`Tanpa Hotkey` bila kosong), badge merah `File hilang` bila path tidak ditemukan, indikator persentase volume, tombol `Putar` / klik kartu, tombol `Edit`, tombol `Hapus`.
   - `EditSoundDialog` (`440px` lebar): Input `Nama Tampilan`, teks `Lokasi File` + tombol `Pilih Ulang File...`, tombol `Hapus Sound`, dan tombol `Simpan` / `Batal`.
2. **5 State Wajib:**
   - *Default:* Kartu `#1C1F26`, border `#2E3440`, hover `#252A34`.
   - *Empty:* Tampil saat `config.sounds` kosong dengan CTA `+ Import Sound`.
   - *Missing File (`Error` state kartu):* Border `#EF4444` + label `File hilang`; klik Putar menampilkan pesan ramah di bar status tanpa *crash* dan membuka opsi relokasi lewat `EditSoundDialog`.
   - *Focus:* Focus ring `#3B82F6`.
3. **Visual Scope Lock:** Slider volume per-kartu aktif penuh & indikator *Playing* akan disempurnakan di `E3-S1`/`E3-S2` (di tiket ini tampilkan tombol klik Putar + Edit + Hapus yang bersih).
4. **Status Kontrak Visual:** `✅ VISUAL CONTRACT: PASS`.

## 3. Blast Radius & Rencana Bottom-Up
- **Berkas Baru:**
  1. `src/soundboard/sound_library.py`
  2. `src/soundboard/ui/sound_card.py`
  3. `src/soundboard/ui/edit_sound_dialog.py`
  4. `tests/test_sound_library.py`
- **Berkas Dimodifikasi:**
  1. `src/soundboard/ui/main_window.py`
  2. `tests/test_ui_shell.py`
  3. `ROADMAP.md`
