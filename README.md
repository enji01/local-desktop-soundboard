# Local Desktop Soundboard

Aplikasi desktop Windows sederhana bertema **Dark Studio** untuk mengimpor file audio lokal (`.mp3`, `.wav`, `.ogg`), mengikatnya ke **custom global hotkey** anti-bentrok, memutar suara secara bertumpuk (*polyphonic*), dan mencampurnya secara *real-time* bersama mikrofon fisik menuju **Virtual Audio Cable** (Discord, OBS, Google Meet, Zoom) sekaligus **Monitor Headset** lokal.

## Fitur Utama (`v0.1.0`)
- **Real-Time Mic Mixing & Dual Output:** Menggabungkan sinyal Mic Fisik + soundboard menuju Virtual Audio Cable dan mengirimkan audio soundboard ke Monitor Headset lokal (`sounddevice` + `numpy`).
- **Koleksi Audio Lokal Non-Duplikatif:** Impor `.mp3`, `.wav`, dan `.ogg` berbasis path asli dengan deteksi otomatis file hilang + opsi relokasi/edit/hapus.
- **Custom Global Hotkey Anti-Bentrok:** Perekam tombol pintas per item, penolakan duplikasi hotkey antar sound maupun `Stop All`, sakelar cepat `Disable Hotkeys`, dan tetap aktif saat aplikasi di-*minimize* (`pynput`).
- **Mixer Bertingkat & Auto-Save:** Kontrol volume per-sound dan 3 *master slider* (`Mic Asli`, `Virtual Mic`, `Monitor`) dengan penyimpanan atomik otomatis di `%APPDATA%/Soundboard/config.json`.
- **Umpan Balik Visual Dark Studio:** Indikator kartu yang sedang berbunyi (`#22C55E`), *audio level meter* di bar bawah, dan penanganan perangkat terputus tanpa *crash*.

## Cara Menjalankan
1. Pastikan Python 3.8+ dan driver **VB-Audio Virtual Cable (VB-Cable)** terpasang di Windows.
2. Aktifkan `.venv` dan jalankan aplikasi:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   $env:PYTHONPATH = "src"
   python -m soundboard.main
   ```
   *(Atau jalankan `.\.venv\Scripts\python.exe -c "import sys; sys.path.insert(0, 'src'); from soundboard.main import main; raise SystemExit(main())"`).*
3. Buka **Audio Setup**, pilih **Mic Fisik**, **`CABLE Input (VB-Audio Virtual Cable)`**, dan **Monitor Headset**, lalu di Discord/OBS/Meet/Zoom pilih **`CABLE Output (VB-Audio Virtual Cable)`** sebagai mikrofon.

## Menjalankan Tes & Linter
```powershell
.\.venv\Scripts\ruff.exe check .
.\.venv\Scripts\python.exe -m pytest -v
```
