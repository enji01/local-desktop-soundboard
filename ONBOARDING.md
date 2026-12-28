# ONBOARDING & SETUP LINGKUNGAN — Local Desktop Soundboard

> ⚡ **Panduan Eksekusi Epik 0 (Pra-Sprint Bootstrap)**  
> Jalankan seluruh langkah *copy-paste* di bawah ini satu kali di laptop kerjamu sebelum memulai Epik 1. Setelah lingkungan siap, cukup commit berkas konstitusi dan mulai tiket pertama (`E1-S1`) lewat `/feature-spec`.

---

## 1. Verifikasi Runtime Python 3.8+ (0 `pip install` untuk Skrip FORGE)

Seluruh skrip bantu internal FORGE (seperti `classify_blast_radius.py`, `finish_lint.py`, `changelog_generator.py`, dan `validate_constitution.py`) menggunakan **Python Standard Library murni** tanpa membutuhkan `pip install` tambahan.

Cek versi Python di terminal (PowerShell / Command Prompt):

```powershell
python --version
```

- **Jika sudah terpasang Python 3.8+:** Langsung lanjut ke Langkah 2.
- **Jika belum terpasang (Windows):**
  ```powershell
  winget install Python.Python.3.12
  ```
  *(Pastikan opsi **"Add Python to PATH"** aktif, lalu tutup dan buka ulang terminal).*
- **Jika menggunakan macOS:**
  ```bash
  brew install python3
  ```

---

## 2. Setup Environment & Driver Aplikasi Soundboard (Windows)

Buat *virtual environment* lokal untuk mengisolasi paket aplikasi Soundboard agar tetap rapi:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> 💡 *Paket di dalam `requirements.txt`: `PySide6`, `sounddevice`, `numpy`, `soundfile`, `pynput`, `pytest`, dan `ruff`.*  
> 💡 *Catatan:* Jika PowerShell memblokir aktivasi script `.venv`, jalankan satu kali:  
> `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`

### Pasang Driver Virtual Audio Cable (Wajib untuk Routing ke Mic)
Agar suara soundboard + suara mic aslimu terbaca sebagai mikrofon di **Discord, OBS, Google Meet, dan Zoom**:
1. Unduh dan instal driver **VB-Audio Virtual Cable (VB-Cable)** gratis dari situs resmi `vb-audio.com/Cable` (jalankan installer sebagai Administrator, lalu *restart* Windows jika diminta).
2. Setelah *restart*, buka **Windows Settings → System → Sound** dan pastikan perangkat **`CABLE Input`** (Playback) serta **`CABLE Output`** (Recording) muncul di daftar.
3. Nantinya di **Discord / Google Meet / Zoom**, pilih **`CABLE Output (VB-Audio Virtual Cable)`** sebagai **Microphone**, sedangkan di aplikasi Soundboard pilih **`CABLE Input`** sebagai **Virtual Mic Output**.

---

## 3. Aktivasi Panca Indera AI (`Agent-LSP` & `MCP GitHub`)

> 🚨 **Penting (Aturan Global Antigravity):**  
> Google Antigravity **HANYA** memuat konfigurasi server MCP dari berkas global **`~/.gemini/config/mcp_config.json`** (atau config MCP profil aktif bila menggunakan wrapper terisolasi seperti T3 Code) — **TIDAK** memuat langsung dari folder repositori proyek.  
> **DILARANG KERAS** menaruh token/PAT GitHub asli di dalam folder proyek Git!

1. Siapkan `pyright` (untuk `Agent-LSP` Python) dan `Node.js` (untuk menjalankan server MCP `npx`) jika belum ada di sistem:
   ```powershell
   npm install -g pyright
   ```
2. Buka templat aman proyek di [`.agents/mcp_config.example.json`](./.agents/mcp_config.example.json).
3. Salin/gabungkan entri `"agent-lsp"` dan `"github"` ke berkas konfigurasi global Antigravity di komputer lokalmu:
   - Windows: `C:\Users\<NAMA_USER>\.gemini\config\mcp_config.json`
4. Ganti `<YOUR_WORKSPACE_ABSOLUTE_PATH>` dengan path absolut folder proyekmu (misal `c:\\Users\\enzi3\\Documents\\soundboard`) dan `<YOUR_GITHUB_PAT>` dengan GitHub Personal Access Token milikmu *(jika memakai fitur GitHub MCP)*.
5. Pastikan `.agents/mcp_config.json` tidak pernah dibuat atau di-commit (sudah terlindungi otomatis oleh `.gitignore`).

---

## 4. Kalibrasi Awal Tampilan *Dark Studio* (`DESIGN.md` — Epik 0)

- Pastikan panduan warna dan struktur tata letak `L1` (*Header Bar*, *Sound Pad Grid*, *Master Audio Bar*) di [`.agents/rules/DESIGN.md`](./.agents/rules/DESIGN.md) sudah sesuai selera matamu.
- *(Opsional — 1x saja saat Epik 0)* Jika ingin referensi tambahan saat menyempurnakan token warna *Dark Studio*, Ketua/UI Lead dapat menggunakan bantuan `ui-ux-pro-max` satu kali lalu commit `DESIGN.md` ke `main`.
- Uji antarmuka `PySide6` pada proyek ini dilakukan langsung secara manual di desktop Windows (*Smoke Check Visual*), sedangkan logika inti audio, hotkey, dan konfigurasi diuji otomatis dengan `pytest`.

---

## 5. Catatan *Pedagogy Review Sub-Agent* (0 Instalasi)

Proyek ini berjalan pada profil **`academic`**. Saat kamu menjalankan `/plan` dan `/review` pada tiket yang memiliki logika inti (seperti *audio mixing*, validasi hotkey, atau baca-tulis `%APPDATA%`) atau menyentuh ≥ 4 berkas sekaligus, AI secara otomatis menjalankan peninjauan terstruktur **3-Sumbu CS50 (*Correctness, Simplicity, Readability*)** dengan gaya mentoring yang ramah. Fitur ini berjalan 100% bawaan di dalam sesi AI tanpa memerlukan instalasi alat tambahan apa pun di laptopmu.

---

## Ceklis Verifikasi Epik 0 (`E0-01` & `E0-02`)
- [x] `python --version` menampilkan Python 3.8+ (`Python 3.13.7`).
- [x] `.venv` aktif dan `PySide6`, `sounddevice`, `numpy`, `soundfile`, `pynput`, `pytest`, `ruff` terpasang (tercatat di `requirements.txt`).
- [x] Driver **VB-Cable** (`CABLE Input` / `CABLE Output`) terdeteksi di Windows (`sounddevice`).
- [x] `MCP GitHub` aktif (pastikan `Agent-LSP` juga terpasang di `~/.gemini/config/mcp_config.json` bila ingin diagnostik Python via LSP; 0 token asli di folder Git).
- [x] `.agents/rules/DESIGN.md` dikalibrasi dan siap untuk commit awal ke `main`.
