# [TECH SPEC] [ARCH] Issue #1: Inisialisasi Struktur Proyek Python & Config Persisten %APPDATA%
- **Target GitHub Issue:** #1
- **Branch Terkait:** `feature/issue-1-project-skeleton-config`
- **Traceability (`PRD.md`):** `[Covers: FR-01, RULE-01, RULE-06]`
- **Arsip Permanen:** `docs/specs/issue-01-arch-project-skeleton-config.md`

## 1. Konsensus Arsitektur (Saran Mentor)
- **Struktur Paket:** Gunakan layout `src/soundboard/` dengan `pyproject.toml` (`pythonpath = ["src"]`) agar impor antar-modul rapi dan terpisah dari `tests/`.
- **Model Data Konkret (`academic`):** Gunakan `@dataclass` Python standar (`SoundItem`, `AudioDeviceConfig`, `MasterVolumes`, `AppConfig`) tanpa ORM atau lapisan repository abstrak berlebih.
- **Persistensi Aman (`RULE-06`):**
  - Default lokasi `%APPDATA%/Soundboard/config.json` via `os.environ.get("APPDATA")` dengan fallback `Path.home() / "AppData" / "Roaming"`.
  - Buat folder induk otomatis (`mkdir(parents=True, exist_ok=True)`).
  - Tulis secara atomik (tulis ke file sementara di folder yang sama lalu `os.replace`) agar aplikasi tetap aman bila mati mendadak saat menyimpan.
  - Jika `config.json` belum ada atau korup (`json.JSONDecodeError` / struktur bukan dict), kembalikan `AppConfig()` default tanpa *crash*.
  - Nilai volume di-clamp aman ke rentang `[0.0, 2.0]` (0% hingga 200%).

## 2. Blast Radius & Rencana Bottom-Up
- **Berkas Baru:**
  1. `pyproject.toml` — Konfigurasi `pytest` (`pythonpath = ["src"]`) & `ruff` (`line-length = 100`).
  2. `src/soundboard/__init__.py` — Metadata paket.
  3. `src/soundboard/models.py` — Dataclass `SoundItem`, `AudioDeviceConfig`, `MasterVolumes`, `AppConfig` + fungsi normalisasi volume.
  4. `src/soundboard/config_store.py` — `get_default_config_path()`, `load_config(path=None)`, `save_config(config, path=None)`.
  5. `src/soundboard/main.py` — Entry point minimal yang memuat config awal.
  6. `tests/test_config_store.py` — Unit test dengan `tmp_path` & `monkeypatch`.

## 3. Pedagogy Check (CS50 3-Sumbu)
- **Correctness:** Menangani file hilang, JSON rusak, field bertipe salah, dan nilai volume di luar batas.
- **Simplicity:** Fungsi murni `load_config` / `save_config` berurutan tanpa kelas wrapper berlebihan.
- **Readability:** Setiap dataclass dan fungsi memiliki docstring ringkas dan penamaan jelas.
