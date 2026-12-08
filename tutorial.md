# Tutorial Langkah demi Langkah: Cara Membangun Project Modular CLI (Studi Kasus: Facial Absenta)

> **Panduan ini disusun agar kamu dan tim memiliki alur kerja yang terstruktur dari nol hingga selesai** saat membangun aplikasi Python CLI berskala tugas besar (seperti Facial Absenta atau project serupa lainnya).

Banyak tim pemula kebingungan bukan karena tidak bisa *coding*, tetapi karena **bingung harus membuat file yang mana dulu** dan **bagaimana cara agar kerja tim tidak saling tabrakan**. Panduan ini menjawab hal tersebut secara berurutan.

---

## Daftar Isi

1. [Prinsip Dasar: Bangun dari Bawah ke Atas (*Bottom-Up*)](#1-prinsip-dasar-bangun-dari-bawah-ke-atas-bottom-up)
2. [Ringkasan Peta Urutan Pengerjaan (Fase 0 – Fase 7)](#2-ringkasan-peta-urutan-pengerjaan-fase-0--fase-7)
3. [Fase 0 — Perencanaan & Setup Struktur Folder](#fase-0--perencanaan--setup-struktur-folder)
4. [Fase 1 — Layer Config (`config/settings.py`)](#fase-1--layer-config-configsettingspy)
5. [Fase 2 — Layer Penyimpanan Data (`storage/db_handler.py`)](#fase-2--layer-penyimpanan-data-storagedb_handlerpy)
6. [Fase 3 — Layer Engine / Hardware (`engine/face_engine.py`)](#fase-3--layer-engine--hardware-engineface_enginepy)
7. [Fase 4 — Layer Logika Bisnis (`services/`)](#fase-4--layer-logika-bisnis-services)
8. [Fase 5 — Layer Tampilan Terminal (`cli/utils.py` & `cli/menu.py`)](#fase-5--layer-tampilan-terminal-cliutilspy--climenupy)
9. [Fase 6 — Entry Point (`main.py`)](#fase-6--entry-point-mainpy)
10. [Fase 7 — Pengujian Otomatis (`tests/`) & Dokumentasi (`README.md`)](#fase-7--pengujian-otomatis-tests--dokumentasi-readmemd)
11. [Tips Kerja Tim Paralel Agar Tidak Saling Menunggu & Tidak Bentrok](#11-tips-kerja-tim-paralel-agar-tidak-saling-menunggu--tidak-bentrok)

---

## 1. Prinsip Dasar: Bangun dari Bawah ke Atas (*Bottom-Up*)

Kesalahan paling umum saat memulai project adalah langsung menulis `main.py` dan menu CLI terlebih dahulu, padahal fungsi-fungsi yang mau dipanggil belum ada. Akibatnya, program terus error `ImportError` dan sulit ditest.

Urutan yang benar pada **Layered Architecture** adalah **dari lapisan paling bawah (pondasi) ke lapisan paling atas (tampilan)**:

1. **Rancangan & Struktur Folder** -> tahu apa yang mau dibuat.
2. **Config (`config/`)** -> tempat aturan dan path global (tidak bergantung pada file mana pun).
3. **Storage & Engine (`storage/`, `engine/`)** -> hanya bergantung pada `config/`.
4. **Services (`services/`)** -> menyambungkan `storage/`, `engine/`, dan `config/`.
5. **CLI (`cli/`)** -> hanya memanggil `services/` dan menampilkan hasilnya ke user.
6. **Entry Point (`main.py`)** -> menyalakan sistem (`init_db` + `menu_utama`).
7. **Tests & Dokumentasi (`tests/`, `README.md`)** -> memastikan semua fitur aman tanpa bug.

Dengan urutan ini, **setiap kali selesai menulis 1 file, kamu bisa langsung mengetesnya tanpa menunggu file di atasnya selesai.**

---

## 2. Ringkasan Peta Urutan Pengerjaan (Fase 0 – Fase 7)

```mermaid
flowchart LR
    F0["Fase 0\nRancangan & Folder\nflow.txt, ERD.md,\nrequirements.txt"] --> F1["Fase 1\nConfig\nconfig/settings.py,\n.env.example"]
    F1 --> F2["Fase 2\nStorage (Data)\nstorage/db_handler.py"]
    F1 --> F3["Fase 3\nEngine (Kamera/AI)\nengine/face_engine.py"]
    F2 --> F4["Fase 4\nServices (Logika)\nauth, user, attendance,\nreport service"]
    F3 --> F4
    F4 --> F5["Fase 5\nCLI (Tampilan)\ncli/utils.py,\ncli/menu.py"]
    F5 --> F6["Fase 6\nEntry Point\nmain.py"]
    F6 --> F7["Fase 7\nTesting & Docs\ntests/, pytest.ini,\nREADME.md"]
```

---

## Fase 0 — Perencanaan & Setup Struktur Folder

**Tujuan:** Menyamakan pemahaman seluruh tim sebelum ada satu baris kode Python pun yang ditulis.

### Urutan Langkah:
1. **Tulis Alur Menu ([flow.txt](flow.txt))**
   - Catat semua menu yang wajib ada: Autentikasi Admin, Pendaftaran Pengguna, Manajemen Pengguna (CRUD), Rekap & Ekspor, Konfigurasi Sistem, dan Presensi Real-Time.
2. **Rancang Struktur Data ([ERD.md](ERD.md))**
   - Tentukan entitas dan relasinya sebelum menulis kode simpan/baca data:
     - `pengguna` (1) — memiliki — (1) `biometrik`
     - `pengguna` (1) — melakukan — (N) `absensi`
   - Tentukan kolom setiap tabel/file CSV dari awal agar tidak bongkar-pasang di tengah jalan.
3. **Buat Struktur Folder & File Penanda Package (`__init__.py`)**
   Buat folder berikut beserta file kosong `__init__.py` di masing-masing folder Python:
   - `config/__init__.py`
   - `storage/__init__.py`
   - `engine/__init__.py`
   - `services/__init__.py`
   - `cli/__init__.py`
   - `tests/` (folder untuk pengujian)
4. **Siapkan File Pendukung Project**
   - [`.gitignore`](.gitignore): pastikan `__pycache__/`, `.env`, `.venv/`, `storage/data/`, `logs/`, dan `exports/` diabaikan agar file data/rahasia tidak ikut masuk Git.
   - [`requirements.txt`](requirements.txt): daftarkan seluruh library eksternal (`opencv-python`, `face-recognition`, `dlib`, `numpy`, `pandas`, `openpyxl`, `colorama`, `python-dotenv`, `pytest`).
   - [`.env.example`](.env.example): buat template konfigurasi untuk dibagikan ke anggota tim.
5. **Install Library:**
   ```bash
   pip install -r requirements.txt
   ```

---

## Fase 1 — Layer Config (`config/settings.py`)

**Kenapa urutan ke-1?** Karena file ini tidak mengimpor modul buatan kita yang lain, tetapi dibutuhkan oleh hampir semua layer lain.

### File yang Dibuat:
- [`config/settings.py`](config/settings.py)

### Urutan Penulisan di Dalam File:
1. Tentukan `BASE_DIR` (lokasi root project) dan `ENV_PATH` (lokasi `.env`).
2. Panggil `load_dotenv(dotenv_path=ENV_PATH)` agar konfigurasi dari `.env` terbaca otomatis.
3. Siapkan helper `_resolve_path()` supaya path relatif seperti `"storage/data"` tetap aman meski program dijalankan dari folder berbeda.
4. Definisikan variabel konstan: `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `DATA_DIR`, `UNKNOWN_LOG_PATH`, `EXPORT_DIR`.
5. Buat dictionary `config` untuk nilai yang bisa diubah lewat Menu 4 (`camera_index`, `threshold`, `anti_duplicate_delay_menit`) memakai helper aman `_baca_int()` dan `_baca_float()`.
6. Buat fungsi `simpan_config()` memakai `set_key()` agar perubahan di CLI tersimpan permanen ke `.env`.

### Cek Cepat Fase 1:
```bash
python -c "from config.settings import config, DATA_DIR; print(config, DATA_DIR)"
```

---

## Fase 2 — Layer Penyimpanan Data (`storage/db_handler.py`)

**Kenapa urutan ke-2?** Agar seluruh aturan baca/tulis data (`pengguna.csv`, `biometrik.csv`, `absensi.csv`) selesai lebih dulu sebelum `services/` dibuat.

### File yang Dibuat:
- [`storage/db_handler.py`](storage/db_handler.py)

### Urutan Penulisan di Dalam File:
1. **Definisikan Nama Kolom Sesuai ERD:**
   - `KOLOM_PENGGUNA`, `KOLOM_BIOMETRIK`, `KOLOM_ABSENSI`.
2. **Buat Helper CSV Berbasis `pandas`:**
   - `_path_tabel()`, `_baca_csv()` (wajib pakai `dtype=str, keep_default_na=False` supaya nol di depan NIM/NIP tidak hilang dan sel kosong tetap `""`), serta `_simpan_csv()`.
3. **Buat Keamanan Password & Inisialisasi Awal:**
   - `hash_password()` dan `verifikasi_password()` (PBKDF2-SHA256 + salt).
   - `init_db()`: membuat 3 file CSV kosong jika belum ada, dan membuat akun admin default (`ADM001`) dari `settings.ADMIN_USERNAME` & `settings.ADMIN_PASSWORD`.
4. **Buat Generator ID:**
   - `_generate_id_pengguna()` (`USR001`, `USR002`, ...) dan `_next_int_id()` (auto-increment angka untuk `biometrik.csv` dan `absensi.csv`).
5. **Tulis Fungsi Operasi Data (API untuk Layer Services):**
   - **Pengguna:** `get_admin_by_username()`, `get_semua_pengguna()`, `get_pengguna()`, `get_pengguna_by_nim()`, `tambah_pengguna()`, `update_pengguna()`, `hapus_pengguna()` (hapus berantai ke `biometrik.csv` dan `absensi.csv`).
   - **Biometrik:** `get_semua_biometrik()` (pakai `pd.merge` dengan `pengguna.csv`).
   - **Absensi & Log:** `get_riwayat_absensi()` (pakai `pd.merge` + filter tanggal/ID/NIM), `get_absensi_terakhir()`, `tambah_absensi()`, dan `catat_log_unknown()`.

### Cek Cepat Fase 2:
```bash
python -c "from storage.db_handler import init_db, get_admin_by_username; init_db(); print(get_admin_by_username('admin')['role'])"
```

---

## Fase 3 — Layer Engine / Hardware (`engine/face_engine.py`)

**Tips Penting Saat Membangun:** Pada aplikasi berbasis perangkat keras (webcam) atau AI, **selalu buat Mode Simulasi (`sim_mode`) terlebih dahulu** sebelum menulis kode OpenCV/AI yang asli. Tujuannya agar pengembangan menu CLI dan testing tidak terhambat kendala kamera/pencahayaan.

### File yang Dibuat:
- [`engine/face_engine.py`](engine/face_engine.py)

### Urutan Penulisan di Dalam File:
1. **Sepakati Format *Return* Fungsi Terlebih Dahulu:**
   - `rekam_wajah(sim_mode=False)` -> mengembalikan `(True, list_128_float)` atau `(False, pesan_error)`.
   - `scan_wajah(daftar_biometrik, sim_mode=False)` -> mengembalikan `("terdeteksi", id)`, `("unknown", None)`, `("batal", None_atau_pesan)`, atau `("error_kamera", pesan)`.
2. **Tahap A — Isi Blok `if sim_mode:` Dulu:**
   - Di `rekam_wajah`: kembalikan `(True, [0.0] * 128)`.
   - Di `scan_wajah`: baca input teks ID/`unknown`/`batal` dari terminal.
3. **Tahap B — Isi Blok Kamera Asli (`OpenCV` + `face_recognition`):**
   - Buka kamera via `cv2.VideoCapture(config["camera_index"])` dengan pengecekan `if not cap.isOpened():`.
   - Bungkus loop frame kamera di dalam `try ... finally:` agar `cap.release()` dan `cv2.destroyAllWindows()` **selalu dipanggil** meski terjadi error.
   - Di `rekam_wajah`: pastikan tepat 1 wajah terlihat saat tombol `SPASI` ditekan, lalu ekstrak embedding 128-dimensi (`face_recognition.face_encodings`).
   - Di `scan_wajah`: hitung jarak Euclidean (`face_recognition.face_distance`) dan cocokkan terhadap `config["threshold"]`.

---

## Fase 4 — Layer Logika Bisnis (`services/`)

**Kenapa urutan ke-4?** Karena seluruh bahan bakunya (`config`, `storage`, `engine`) sudah siap. Di fase ini kita menyusun **aturan bisnis** aplikasi tanpa memikirkan warna/tampilan terminal.

> **Aturan Keras Fase 4:** File di dalam folder `services/` **tidak boleh** memanggil `input()` atau `print()` menu. Semua pesan atau hasil dikembalikan dalam bentuk nilai `return` (misalnya `bool` atau tuple `(status, detail)`).

### Urutan Pembuatan File (Bisa Dikerjakan Paralel oleh Anggota Tim):
1. **[`services/auth_service.py`](services/auth_service.py)** *(paling singkat — mulai dari sini)*
   - Buat `validasi_login(username, password)` yang mengambil admin dari `db_handler.get_admin_by_username()` lalu memeriksa password lewat `verifikasi_password()`.
2. **[`services/user_service.py`](services/user_service.py)**
   - Buat `daftar_pengguna_baru()` (validasi kosong -> validasi duplikat NIM/NIP -> `rekam_wajah()` -> `tambah_pengguna()`).
   - Buat `lihat_semua_pengguna()`, `lihat_pengguna()`, `edit_data_pengguna()` (termasuk cek NIM duplikat jika diubah), dan `hapus_data_pengguna()`.
3. **[`services/attendance_service.py`](services/attendance_service.py)**
   - Buat `proses_kehadiran(sim_mode=False)`:
     1) Ambil semua embedding dari `get_semua_biometrik()`.
     2) Panggil `scan_wajah()`.
     3) Jika `unknown`, catat ke log via `catat_log_unknown()`.
     4) Cek keberadaan pengguna via `get_pengguna()`.
     5) Cek selisih menit terhadap `get_absensi_terakhir()` dan `config["anti_duplicate_delay_menit"]`.
     6) Jika lolos, simpan via `tambah_absensi()`.
4. **[`services/report_service.py`](services/report_service.py)**
   - Buat `validasi_tanggal()`, `filter_absensi()`, dan fungsi ekspor nyata: `ekspor_csv()` (menggunakan `pandas`), `ekspor_json()`, serta `ekspor_excel()` (memakai `openpyxl` dengan fallback `_tulis_xlsx_sederhana()`).

---

## Fase 5 — Layer Tampilan Terminal (`cli/utils.py` & `cli/menu.py`)

Setelah seluruh fungsi logika di `services/` beres, barulah kita membuat "wajah" aplikasinya di terminal.

### Langkah 5.1: Buat Helper Tampilan ([`cli/utils.py`](cli/utils.py))
- Inisialisasi `colorama` (`init(autoreset=True)`).
- Buat fungsi bantu kecil yang akan dipakai berulang di semua menu: `garis()`, `header()`, `sukses()`, `gagal()`, `peringatan()`, `info()`, dan `tekan_enter()`.

### Langkah 5.2: Buat Menu CLI ([`cli/menu.py`](cli/menu.py))
Bangun menu secara bertahap dari menu induk ke sub-menu:
1. **Kerangka Utama:** `menu_utama(sim_mode=False)` (loop `while True` pilihan `0`–`4`, dibungkus `try...except (KeyboardInterrupt, EOFError)` agar `Ctrl+C` keluar dengan rapi).
2. **Gerbang Admin:** `menu_login_admin()` yang memanggil `validasi_login()`.
3. **Menu 1:** `menu_catat_kehadiran(sim_mode=False)` — memanggil `proses_kehadiran()` lalu menampilkan pesan sesuai status (`berhasil`, `duplikat`, `unknown`, `tidak_ditemukan`, `batal`, `error_kamera`).
4. **Menu 2:** `menu_kelola_pengguna(sim_mode=False)` beserta 4 fungsi privat tampilannya (`_ui_daftar_pengguna()`, `_ui_tampilkan_pengguna()`, `_ui_edit_pengguna()`, `_ui_hapus_pengguna()`).
5. **Menu 3:** `menu_rekap_absensi()` — menerima filter dinamis (Tanggal Mulai, Tanggal Akhir, ID/NIM), menampilkan tabel hasil, lalu menawarkan ekspor CSV/Excel/JSON.
6. **Menu 4:** `menu_konfigurasi_sistem()` — validasi angka/desimal/rentang `0.0–1.0` lalu memanggil `simpan_config()`.

---

## Fase 6 — Entry Point (`main.py`)

**Kenapa dibuat belakangan?** Karena `main.py` hanya menyatukan `init_db()` dan `menu_utama()`.

### File yang Dibuat:
- [`main.py`](main.py)

### Urutan Penulisan:
1. Buat `parse_args()` memakai `argparse` untuk mendukung `--help` dan `--sim`.
2. Di dalam blok `if __name__ == "__main__":`:
   - Baca argumen (`args = parse_args()`).
   - Panggil `init_db()` agar file CSV & akun admin siap sebelum menu tampil.
   - Jalankan `menu_utama(sim_mode=args.sim)`.

### Uji Aplikasi Secara Langsung:
```bash
python main.py --help
python main.py --sim
```

---

## Fase 7 — Pengujian Otomatis (`tests/`) & Dokumentasi (`README.md`)

Aplikasi belum dianggap selesai sebelum seluruh fiturnya teruji dan terdokumentasi dengan jelas.

### Urutan Pengerjaan:
1. **Buat [`pytest.ini`](pytest.ini)**
   - Isi dengan `pythonpath = .` agar perintah `pytest` mengenali folder `cli`, `config`, `services`, `storage`, dan `engine`.
2. **Buat [`tests/test_facial_absenta.py`](tests/test_facial_absenta.py)**
   - Gunakan fixture `isolated_env(tmp_path, monkeypatch)` agar setiap pengujian memakai folder CSV, log, export, dan `.env` sementara (data asli tidak terganggu).
   - Tulis test berurutan untuk:
     1. Pembuatan 3 file CSV sesuai ERD & seed admin.
     2. Kasus login valid, salah password/username, kosong, dan spasi.
     3. CRUD pengguna + penolakan NIM/NIP duplikat + cascade hapus.
     4. Presensi, pencegahan absen ganda dalam jeda menit, log `unknown`, dan ID tidak ditemukan.
     5. Filter tanggal/NIM dan isi file ekspor CSV, Excel (`.xlsx`), serta JSON.
     6. End-to-end CLI (`builtins.input` dimock) & penyimpanan perubahan ke `.env`.
     7. Penanganan error kamera & simulasi pencocokan vektor wajah.
3. **Jalankan Semua Test:**
   ```bash
   pytest -v
   ```
4. **Perbarui [`README.md`](README.md)**
   - Dokumentasikan fitur, arsitektur, struktur folder, skema data CSV, cara instalasi & menjalankan, serta pembagian peran tim.

---

## 11. Tips Kerja Tim Paralel Agar Tidak Saling Menunggu & Tidak Bentrok

Jika kamu dan tim ingin membangun aplikasi baru dengan pola serupa secara bersama-sama, gunakan alur kerja berikut:

### Hari 1 — Sepakati "Kontrak" Bersama (Jangan Langsung Ngoding!)
1. Kerjakan **Fase 0** (`flow.txt` & `ERD.md`) dan **Fase 1** (`config/settings.py`) bersama-sama.
2. Sepakati nama fungsi, parameter, dan format *return* di `storage/db_handler.py`, `engine/face_engine.py`, dan `services/`. *(Contoh: `rekam_wajah()` pasti mengembalikan `(bool, list_atau_pesan)`.)*

### Hari 2 dan Seterusnya — Bagi Tugas Secara Paralel
Setelah kontrak fungsi disepakati, tim bisa bekerja **bersamaan tanpa saling menunggu**:
- **Anggota A (Storage):** Mengerjakan `storage/db_handler.py`.
- **Anggota B (Engine):** Mengerjakan `engine/face_engine.py` (buat `sim_mode` dulu dalam 10 menit, baru fokus ke OpenCV/AI).
- **Anggota C (Services):** Mengerjakan `services/*.py` sambil mengetes logika bisnisnya dengan data dummy / `sim_mode`.
- **Anggota D (CLI & QA):** Mengerjakan `cli/utils.py`, `cli/menu.py`, `main.py`, dan menyusun test di `tests/`.

### Checklist Wajib Sebelum Menggabungkan Kode (`git push` / Merge)
- [ ] Jalankan `pytest -v` — pastikan seluruh test **PASSED**.
- [ ] Jalankan `python main.py --sim` — coba minimal alur Daftar -> Absen -> Rekap -> Config -> Keluar.
- [ ] Pastikan `git status` tidak membawa file `.env`, `storage/data/*.csv`, `logs/`, atau `exports/`.
- [ ] Perbarui `README.md` jika ada penambahan menu, konfigurasi, atau library baru di `requirements.txt`.
