# Facial Absenta — Sistem Absensi Face Recognition Berbasis CLI

> **Kelompok 7 | Program Studi Rekayasa Perangkat Lunak (RPL) — Universitas Pendidikan Indonesia, Kampus Cibiru**

**Facial Absenta** adalah aplikasi presensi biometrik pengenalan wajah (*face recognition*) berbasis terminal (**CLI — Command Line Interface**) menggunakan Python, OpenCV, `face_recognition` (dlib), dan **penyimpanan berbasis file CSV dengan library `pandas`**.

Repository ini merupakan **versi implementasi lengkap & referensi akhir** yang disusun sederhana dan mudah dipahami (tanpa SQL, langsung memakai operasi `pandas` DataFrame) agar seluruh anggota tim dapat mempelajari arsitektur, alur kerja, struktur data CSV, serta pembagian modul dengan jelas.

---

## Daftar Isi

1. [Fitur Utama](#1-fitur-utama)
2. [Arsitektur Perangkat Lunak (Layered Architecture)](#2-arsitektur-perangkat-lunak-layered-architecture)
3. [Struktur Folder & Penjelasan File](#3-struktur-folder--penjelasan-file)
4. [Skema Penyimpanan CSV (Sesuai ERD) & Log](#4-skema-penyimpanan-csv-sesuai-erd--log)
5. [Cara Instalasi & Menjalankan](#5-cara-instalasi--menjalankan)
6. [Alur Penggunaan Aplikasi](#6-alur-penggunaan-aplikasi)
7. [Penjelasan Fungsi di Setiap Modul](#7-penjelasan-fungsi-di-setiap-modul)
8. [Pengujian Otomatis (Pytest)](#8-pengujian-otomatis-pytest)
9. [Pembagian Peran Tim (Sesuai SKPL)](#9-pembagian-peran-tim-sesuai-skpl)

---

## 1. Fitur Utama

Aplikasi dibangun mengikuti spesifikasi **SKPL-F01 s.d. SKPL-F20** dan **ERD.md**:

- **Presensi Real-Time (`Menu 1`):** Membuka kamera webcam, mendeteksi wajah (*bounding box*), mengekstrak vektor 128-dimensi (*facial embedding*), lalu mencocokkan dengan jarak Euclidean di bawah `threshold` toleransi.
- **Anti-Duplikasi Presensi:** Mencegah absensi berulang oleh pengguna yang sama sebelum melewati batas jeda waktu (`ANTI_DUPLICATE_DELAY` menit).
- **Penanganan Wajah Tak Dikenal (*Unknown Face*):** Wajah yang tidak cocok ditandai `Unknown` dan otomatis dicatat beserta timestamp ke file log terpisah (`logs/unknown_attempts.log`).
- **Autentikasi Administrator (`Menu 2, 3, 4`):** Menu manajemen dilindungi login administrator dengan verifikasi password ter-hash (`PBKDF2-SHA256`) dari `pengguna.csv`.
- **Manajemen Pengguna & Biometrik (`Menu 2`):** Pendaftaran pengguna baru (`NIM/NIP`, `Nama`, `Role`) + perekaman wajah, validasi duplikasi NIM/NIP, lihat tabel pengguna, edit profil, serta hapus data (otomatis ikut menghapus data di `biometrik.csv` dan `absensi.csv`).
- **Rekap Absensi & Ekspor Laporan (`Menu 3`):** Filter riwayat kehadiran berdasarkan rentang tanggal (`YYYY-MM-DD`) dan/atau ID/NIM menggunakan `pandas`, tampilkan tabel di terminal, serta ekspor nyata ke **CSV (`.csv`)**, **Excel (`.xlsx`)**, dan **JSON (`.json`)** ke folder `exports/`.
- **Konfigurasi Dinamis (`.env`) (`Menu 4`):** Ubah indeks kamera, *threshold* sensitivitas (`0.0 - 1.0`), dan jeda anti-duplikasi langsung dari CLI dan otomatis tersimpan ke file `.env`.
- **Mode Simulasi (`--sim`) & Help (`--help`):** Bisa dijalankan tanpa webcam untuk uji coba cepat di laptop/PC mana saja.

---

## 2. Arsitektur Perangkat Lunak (Layered Architecture)

Project ini menggunakan **Layered Architecture (Arsitektur Berlapis)** agar kode tetap rapi, mudah di-debug, dan memudahkan pembagian kerja tim:

```mermaid
flowchart TB
    Main["main.py (Entry Point & CLI Flags)"]
    CLI["Presentation Layer\ncli/menu.py & cli/utils.py"]
    Services["Business Logic / Service Layer\nservices/auth_service.py, user_service.py,\nattendance_service.py, report_service.py"]
    Engine["Core Engine Layer\nengine/face_engine.py"]
    Storage["Data Access Layer\nstorage/db_handler.py (Pandas + CSV)"]
    Config["Configuration\nconfig/settings.py (.env)"]

    Main --> CLI
    Main --> Storage
    CLI --> Services
    CLI --> Config
    Services --> Engine
    Services --> Storage
    Services --> Config
    Engine --> Config
    Storage --> Config
```

### Aturan Singkat Tiap Layer
1. **`cli/` (Tampilan Terminal):** Hanya mengurus `input()` dan `print()` berwarna. Tidak boleh membaca/menulis CSV atau menghitung logika bisnis secara langsung.
2. **`services/` (Logika Bisnis):** Mengatur alur proses (validasi login, cek NIM duplikat, hitung jeda anti-duplikasi, filter & ekspor laporan).
3. **`engine/` (Face Recognition):** Khusus berinteraksi dengan webcam OpenCV dan pustaka `face_recognition` (atau mode simulasi `--sim`).
4. **`storage/` (Database CSV via Pandas & Log):** Satu-satunya tempat yang membaca/menulis `pengguna.csv`, `biometrik.csv`, dan `absensi.csv` memakai `pandas` (`read_csv`, `to_csv`, `merge`, `concat`) serta menulis log `unknown`.
5. **`config/` (Pengaturan):** Memuat dan menyimpan konfigurasi dari berkas `.env`.

---

## 3. Struktur Folder & Penjelasan File

```text
prototype_tubes/
├── main.py                      # Entry point aplikasi (--help / --sim)
├── requirements.txt             # Daftar library Python yang dibutuhkan
├── .env.example                 # Contoh template file konfigurasi .env
├── pytest.ini                   # Konfigurasi path pengujian pytest
├── .gitignore                   # Aturan file/folder yang diabaikan Git
├── ERD.md                       # Spesifikasi rancangan Entity Relationship Diagram
├── flow.txt                     # Ringkasan alur menu aplikasi
├── README.md                    # Dokumentasi utama repository
│
├── config/
│   ├── __init__.py
│   └── settings.py              # Membaca & menyimpan variabel .env ke dictionary config
│
├── cli/
│   ├── __init__.py
│   ├── utils.py                 # Helper tampilan warna (colorama), header(), garis(), tekan_enter()
│   └── menu.py                  # Seluruh menu utama, sub-menu, tabel, dan validasi input CLI
│
├── services/
│   ├── __init__.py
│   ├── auth_service.py          # Validasi login administrator
│   ├── user_service.py          # Logika CRUD pengguna + cek duplikasi NIM/NIP
│   ├── attendance_service.py    # Logika scan presensi, anti-duplikasi menit, & log unknown
│   └── report_service.py        # Filter riwayat & ekspor ke CSV (pandas), Excel (.xlsx), dan JSON
│
├── engine/
│   ├── __init__.py
│   └── face_engine.py           # Deteksi wajah, ekstraksi embedding 128-d, & pencocokan
│
├── storage/
│   ├── __init__.py
│   └── db_handler.py            # Manajemen data CSV berbasis pandas (sesuai ERD) & unknown log
│
└── tests/
    └── test_facial_absenta.py   # Pengujian otomatis (unit & integrasi) dengan pytest
```

*(Folder `storage/data/`, `logs/`, dan `exports/` akan dibuat otomatis saat aplikasi dijalankan dan diabaikan oleh `.gitignore`.)*

---

## 4. Skema Penyimpanan CSV (Sesuai ERD) & Log

Mengacu pada [ERD.md](ERD.md), setiap entitas disimpan sebagai file CSV terpisah di folder `storage/data/` (dapat dibuka langsung dengan Excel / `pandas.read_csv()`):

1. **`storage/data/pengguna.csv`**
   - Kolom: `id_pengguna`, `nim_nip`, `nama`, `role`, `username`, `password`, `tanggal_daftar`
   - Contoh `id_pengguna`: `ADM001`, `USR001`, `USR002`
   - `role`: `Administrator`, `Mahasiswa`, `Dosen`, atau `Staf`
   - `password`: Hash password (`salt$pbkdf2_sha256`) untuk administrator (kosong untuk pengguna absensi biasa)

2. **`storage/data/biometrik.csv`** *(Relasi 1-to-1 dengan `pengguna.csv`)*
   - Kolom: `id_biometrik`, `id_pengguna`, `vector_embedding`
   - `id_pengguna` terhubung dengan `pengguna.csv`
   - `vector_embedding`: Vektor 128 angka *float* dalam format JSON string

3. **`storage/data/absensi.csv`** *(Relasi 1-to-N dengan `pengguna.csv`)*
   - Kolom: `id_absensi`, `id_pengguna`, `tanggal_hadir`, `waktu_hadir`, `timestamp_hadir`, `status`
   - `tanggal_hadir`: `YYYY-MM-DD`
   - `waktu_hadir`: `HH:MM:SS`
   - `timestamp_hadir`: `YYYY-MM-DD HH:MM:SS`
   - `status`: default `Hadir`

4. **Log Wajah Tak Dikenal (`logs/unknown_attempts.log`)**
   - Setiap wajah yang tidak cocok dengan data di `biometrik.csv` dicatat otomatis ke file teks log dengan format:
     `[YYYY-MM-DD HH:MM:SS] UNKNOWN - Wajah tidak dikenal terdeteksi`

> **Catatan Teknis Pandas:** Semua pembacaan CSV di `db_handler.py` menggunakan `pd.read_csv(..., dtype=str, keep_default_na=False)` agar data seperti `NIM/NIP` berawalan nol (`"00123"`) tidak berubah menjadi angka/desimal dan sel kosong tetap terbaca sebagai `""` (bukan `NaN`).

---

## 5. Cara Instalasi & Menjalankan

### A. Persiapan Environment
Pastikan **Python 3.8+** sudah terpasang, lalu jalankan di folder project:

```bash
# 1. Install seluruh library yang dibutuhkan
pip install -r requirements.txt

# 2. (Opsional) Salin file contoh konfigurasi menjadi .env
#    Jika dilewati, aplikasi tetap berjalan dengan nilai default.
copy .env.example .env
```

### B. Menjalankan Aplikasi

1. **Mode Normal (Kamera Webcam Real-Time):**
   ```bash
   python main.py
   ```
   - Saat mendaftarkan wajah baru: hadapkan wajah ke webcam, tekan **SPASI** untuk memotret, atau **Q** untuk batal.
   - Saat scan kehadiran: hadapkan wajah ke webcam; sistem otomatis mencocokkan wajah, atau tekan **Q** untuk batal.

2. **Mode Simulasi (Tanpa Kamera — untuk Testing / Demo Cepat):**
   ```bash
   python main.py --sim
   ```
   - Perekaman wajah diganti vektor dummy otomatis dan pemindaian wajah diganti input ID pengguna (`USR001`, `unknown`, atau `batal`).

3. **Melihat Petunjuk Argumen CLI:**
   ```bash
   python main.py --help
   ```

### C. Kredensial Login Administrator Default
Untuk masuk ke **Menu 2, 3, dan 4**:
- **Username:** `admin`
- **Password:** `admin123`
*(Dapat diubah melalui file `.env` sebelum inisialisasi data pertama kali.)*

---

## 6. Alur Penggunaan Aplikasi

```mermaid
flowchart TD
    Start(["python main.py / python main.py --sim"]) --> Init["init_db(): Buat file CSV sesuai ERD & seed Admin"]
    Init --> Menu["Menu Utama (0-4)"]

    Menu -- "1" --> Scan["Catat Kehadiran\n(Tanpa Login Admin)"]
    Scan --> HasilScan{"Hasil Scan"}
    HasilScan -- "Cocok & Lolos Delay" --> SimpanAbsen["Simpan ke absensi.csv"]
    HasilScan -- "Dalam Jeda Delay" --> TolakDup["Tolak sebagai Duplikat"]
    HasilScan -- "Tidak Dikenal" --> LogUnknown["Catat ke unknown_attempts.log"]
    SimpanAbsen & TolakDup & LogUnknown --> Menu

    Menu -- "2, 3, atau 4" --> Login{"Login Admin\n(pengguna.csv)"}
    Login -- "Gagal" --> Menu
    Login -- "Berhasil" --> SubMenu{"Pilih Tujuan"}

    SubMenu -- "2" --> Kelola["Kelola Data Pengguna\n(Daftar + Foto, Tampil, Edit, Hapus)"]
    SubMenu -- "3" --> Rekap["Rekap Absensi\n(Filter Tanggal/ID & Ekspor CSV/XLSX/JSON)"]
    SubMenu -- "4" --> Config["Konfigurasi Sistem\n(Simpan perubahan ke .env)"]

    Kelola & Rekap & Config --> Menu
    Menu -- "0" --> Stop(["Keluar"])
```

---

## 7. Penjelasan Fungsi di Setiap Modul

| Modul | Fungsi / Variabel Utama | Kegunaan |
| :--- | :--- | :--- |
| `main.py` | `parse_args()` | Membaca flag `--help` dan `--sim`, lalu memanggil `init_db()` dan `menu_utama()`. |
| `config/settings.py` | `config`, `DATA_DIR`, `simpan_config()` | Memuat variabel `.env` (`CAMERA_INDEX`, `TOLERANCE_THRESHOLD`, `ANTI_DUPLICATE_DELAY`, `DATA_DIR`, kredensial, path) dan menyimpannya kembali saat diubah. |
| `storage/db_handler.py` | `init_db()`, `hash_password()`, `verifikasi_password()` | Membuat file `pengguna.csv`, `biometrik.csv`, `absensi.csv` sesuai ERD, membuat admin default, dan mengamankan password. |
| `storage/db_handler.py` | `get_semua_pengguna()`, `get_pengguna()`, `get_pengguna_by_nim()`, `tambah_pengguna()`, `update_pengguna()`, `hapus_pengguna()` | Operasi CRUD pada `pengguna.csv` dan `biometrik.csv` menggunakan `pandas` DataFrame (`read_csv`, `concat`, filter, `to_csv`). |
| `storage/db_handler.py` | `get_semua_biometrik()`, `get_riwayat_absensi()`, `get_absensi_terakhir()`, `tambah_absensi()`, `catat_log_unknown()` | Menggabungkan data dengan `pd.merge()`, membaca/menambah `absensi.csv`, dan menulis log wajah tak dikenal. |
| `engine/face_engine.py` | `rekam_wajah(sim_mode)` | Membuka webcam, mendeteksi 1 wajah, dan mengekstrak vektor 128-d (atau dummy vektor di mode `--sim`). |
| `engine/face_engine.py` | `scan_wajah(daftar_biometrik, sim_mode)` | Memindai webcam, menggambar kotak deteksi, membandingkan jarak Euclidean terhadap `threshold`, dan mengembalikan status hasil. |
| `services/auth_service.py` | `validasi_login(username, password)` | Memverifikasi login admin terhadap hash password di `pengguna.csv`. |
| `services/user_service.py` | `daftar_pengguna_baru()`, `lihat_semua_pengguna()`, `lihat_pengguna()`, `edit_data_pengguna()`, `hapus_data_pengguna()` | Validasi input kosong, pencegahan NIM/NIP ganda, serta koordinasi CRUD dengan perekaman wajah. |
| `services/attendance_service.py` | `proses_kehadiran(sim_mode)` | Menjalankan alur scan -> validasi ID -> cek cooldown anti-duplikasi dalam menit -> simpan absen atau catat log unknown. |
| `services/report_service.py` | `validasi_tanggal()`, `filter_absensi()`, `ekspor_csv()`, `ekspor_excel()`, `ekspor_json()` | Validasi filter tanggal, memanggil filter DataFrame, dan menghasilkan file laporan nyata ke folder `exports/`. |
| `cli/utils.py` | `garis()`, `header()`, `sukses()`, `gagal()`, `peringatan()`, `info()`, `tekan_enter()` | Utility tampilan terminal berwarna menggunakan `colorama`. |
| `cli/menu.py` | `menu_utama()`, `menu_login_admin()`, `menu_catat_kehadiran()`, `menu_kelola_pengguna()`, `menu_rekap_absensi()`, `menu_konfigurasi_sistem()` | Mengatur seluruh interaksi menu dan tampilan tabel di terminal. |

---

## 8. Pengujian Otomatis (Pytest)

Seluruh skenario inti (skema file CSV sesuai ERD, autentikasi, CRUD + validasi NIM duplikat, absensi + anti-duplikasi menit + log unknown, filter & ekspor CSV/XLSX/JSON, persistensi `.env`, penanganan error kamera, dan simulasi end-to-end CLI) sudah memiliki test otomatis di [tests/test_facial_absenta.py](tests/test_facial_absenta.py).

Jalankan seluruh pengujian dengan perintah:

```bash
pytest -v
```

---

## 9. Pembagian Peran Tim (Sesuai SKPL)

Berdasarkan Bab 6 dokumen SKPL, pembagian tugas tim terpetakan langsung ke folder modul berikut:

| Peran Tim | Fokus Modul | Tanggung Jawab |
| :--- | :--- | :--- |
| **Project Manager & System Analyst** | `ERD.md`, `SKPL`, `README.md`, `config/` | Mengoordinasikan tim, memastikan fitur sesuai SKPL & ERD, serta mengelola konfigurasi `.env`. |
| **Developer Face Recognition Engine** | `engine/face_engine.py` | Mengembangkan dan menyetel akurasi deteksi kamera OpenCV, ekstraksi embedding, serta pencocokan *threshold*. |
| **Developer CLI & Data (Pandas)** | `cli/`, `storage/`, `services/` | Mengembangkan antarmuka terminal, manajemen data CSV memakai `pandas`, alur presensi, anti-duplikasi, dan ekspor laporan. |
| **QA Tester & Technical Writer** | `tests/`, Test Case CSV, Dokumentasi | Menjalankan pengujian otomatis (`pytest`) & manual (Skenario TC01–TC70), mencatat bug, dan merapikan dokumentasi. |
