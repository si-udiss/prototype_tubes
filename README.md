# Facial Absenta

**Sistem Absensi *Face Recognition* Berbasis CLI (*Command Line Interface*)**

Facial Absenta adalah aplikasi presensi biometrik berbasis terminal yang dikembangkan dengan bahasa Python menggunakan pustaka **OpenCV**, **face_recognition / dlib**, **pandas**, dan **colorama**. Aplikasi ini dirancang sebagai perangkat lunak mandiri (*standalone*) dengan pola **Layered Architecture (Modular Monolith)** untuk memisahkan lapisan antarmuka terminal, logika bisnis, mesin pengenalan wajah, konfigurasi, dan penyimpanan data lokal.

---

## Daftar Isi

- [Tim Pengembang](#tim-pengembang)
- [Latar Belakang & Ruang Lingkup](#latar-belakang--ruang-lingkup)
- [Fitur Utama (Mengacu pada SKPL)](#fitur-utama-mengacu-pada-skpl)
- [Arsitektur & Struktur Proyek](#arsitektur--struktur-proyek)
- [Alur Kerja Sistem](#alur-kerja-sistem)
- [Desain Basis Data & ERD](#desain-basis-data--erd)
- [Prasyarat Sistem](#prasyarat-sistem)
- [Instalasi & Konfigurasi](#instalasi--konfigurasi)
- [Cara Menjalankan & Menggunakan Aplikasi](#cara-menjalankan--menggunakan-aplikasi)

---

## Tim Pengembang

**Kelompok 7 — Program Studi Rekayasa Perangkat Lunak (RPL)**  
Universitas Pendidikan Indonesia (UPI) Kampus Cibiru

| Nama | NIM |
| :--- | :--- |
| Jehan Shaima | 2607795 |
| Kaysan Qinthara | 2611225 |
| Muhammad Rizki Mujahidin | 2606375 |
| Yudhistira | 2603120 |

---

## Latar Belakang & Ruang Lingkup

Sistem presensi konvensional rentan terhadap manipulasi (*titip absen*), kesalahan pencatatan manual, dan kesulitan rekapitulasi data. Facial Absenta mengatasi permasalahan tersebut melalui identifikasi wajah secara *real-time* yang cepat, ringan, dan terstruktur tanpa beban antarmuka grafis berbasis web/desktop yang berat.

### Dua Moda Operasi Utama
1. **Moda Presensi *Real-Time* (Tanpa Login)** — Digunakan langsung oleh Mahasiswa, Dosen, atau Staf dengan menghadapkan wajah ke kamera webcam.
2. **Moda Administrasi (Autentikasi Administrator)** — Dilindungi validasi *username* dan *password* administrator untuk mengelola pengguna, memantau/mengekspor laporan absensi, serta mengatur konfigurasi sistem.

### Batasan Sistem (*Out of Scope*)
- Seluruh interaksi menu, masukan, dan pelaporan berbasis teks pada terminal CLI (jendela OpenCV hanya muncul untuk pratinjau kamera saat registrasi dan pemindaian wajah).
- Akurasi deteksi dan pengenalan bergantung pada resolusi webcam serta kondisi pencahayaan ruangan.
- Tidak mencakup pengadaan perangkat keras maupun integrasi langsung ke Sistem Informasi Akademik Kampus (SIMAK).

---

## Fitur Utama (Mengacu pada SKPL)

### Kebutuhan Fungsional (`SKPL-F01` – `SKPL-F20`)

| Kode SKPL | Fitur | Deskripsi Implementasi |
| :--- | :--- | :--- |
| `SKPL-F01` – `SKPL-F04` | **Registrasi & Ekstraksi Biometrik** | Input NIM/NIP (unik), Nama Lengkap, dan Role (`Mahasiswa`/`Dosen`/`Staf`), perekaman wajah via webcam (`SPASI`), serta ekstraksi *facial embedding* 128 dimensi ke `biometrik.csv`. |
| `SKPL-F05` – `SKPL-F06` | **Manajemen Data Pengguna** | Menampilkan daftar atau mencari pengguna (via ID Pengguna atau NIM/NIP), memperbarui data profil (penuh atau parsial), serta menghapus pengguna beserta data biometrik & riwayat absensinya (*cascade*). |
| `SKPL-F07` – `SKPL-F12` | **Presensi *Real-Time* Otomatis** | Membuka *stream* kamera, mendeteksi posisi wajah (*bounding box*), menghitung jarak vektor *Euclidean distance* terhadap `TOLERANCE_THRESHOLD`, dan mencatat kehadiran (ID, NIM/NIP, Nama, Tanggal, Waktu, Status) ke `absensi.csv`. |
| `SKPL-F13` | **Pencegahan Presensi Ganda** | Menerapkan jeda waktu (*anti-duplication delay* dalam satuan menit) agar pengguna yang sama tidak tercatat berulang kali dalam rentang waktu yang dikonfigurasi. |
| `SKPL-F14` – `SKPL-F15` | **Penanganan Wajah Tak Dikenal** | Menandai wajah yang jarak kemiripannya melebihi *threshold* (atau saat belum ada data biometrik) sebagai `Unknown` dan mencatat percobaan akses beserta *timestamp* ke `logs/unknown_attempts.log`. |
| `SKPL-F16` – `SKPL-F18` | **Rekap & Ekspor Laporan** | Menampilkan tabel rekap di terminal dengan filter dinamis (rentang tanggal `YYYY-MM-DD` dan/atau ID/NIM-NIP) serta mengekspor laporan ke **CSV (`.csv`)**, **Excel (`.xlsx`)**, dan **JSON (`.json`)**. |
| `SKPL-F19` | **Autentikasi Administrator** | Memproteksi Menu 2, 3, dan 4 dengan *username* serta *password* administrator yang di-*hash* menggunakan **PBKDF2-SHA256** + *salt* acak. |
| `SKPL-F20` | **Konfigurasi Sistem Modular** | Membaca dan menyimpan parameter teknis (`CAMERA_INDEX`, `TOLERANCE_THRESHOLD`, `ANTI_DUPLICATE_DELAY`) secara persisten melalui berkas `.env`. |

### Kebutuhan Non-Fungsional Utama
- **Fault Tolerance (`SKPL-NF02`)**: Menangani kegagalan pembukaan kamera, kamera terputus di tengah pemindaian, *timeout* 30 detik, hingga berkas CSV kosong tanpa menyebabkan aplikasi *crash*.
- **Look & Feel (`SKPL-NF04`)**: Tampilan tabel terstruktur di terminal dan pewarnaan status via `colorama` (hijau untuk sukses, merah untuk galat, kuning untuk peringatan, cyan untuk informasi/header).
- **Maintainability (`SKPL-NF05`)**: Kode terstruktur secara modular dengan pemisahan lapisan yang jelas serta berkas `requirements.txt`.
- **Operability (`SKPL-NF06`)**: Mendukung argumen baris perintah `-h` / `--help`.
- **Portability (`SKPL-NF08`)**: Lintas platform pada Windows, Linux, dan macOS (termasuk penanganan *encoding* UTF-8 konsol terminal).

---

## Arsitektur & Struktur Proyek

Mengacu pada **Bab 9.1 SKPL**, aplikasi dibangun dengan pola **Layered Architecture (Modular Monolith)**:

1. **Presentation / CLI Layer** (`main.py`, `cli/menu.py`, `cli/utils.py`): Menangani argumen CLI, antarmuka menu terminal, validasi masukan awal, dan pemformatan output berwarna.
2. **Business Logic & Core Engine Layer** (`services/`, `engine/face_engine.py`): Menjalankan aturan bisnis presensi, autentikasi, CRUD pengguna, pelaporan/ekspor, serta pemrosesan citra OpenCV dan pencocokan vektor *face embedding*.
3. **Persistence / Data Access Layer** (`storage/db_handler.py`): Mengelola operasi baca-tulis berkas CSV menggunakan `pandas`, hashing kata sandi, dan penulisan *log* akses tidak dikenal.
4. **Configuration Layer** (`config/settings.py`): Mengelola pembacaan dan penyimpanan variabel lingkungan dari `.env`.

```text
FacialAbsenta/
├── main.py                                    # Entry point aplikasi & argumen CLI (--help)
├── requirements.txt                           # Daftar dependensi Python
├── .env.example                               # Template konfigurasi environment (.env)
├── cli/
│   ├── menu.py                                # Antarmuka menu utama & seluruh sub-menu CLI
│   └── utils.py                               # Utilitas tampilan terminal (colorama, header, garis)
├── config/
│   └── settings.py                            # Pengaturan aplikasi & persistensi ke .env
├── engine/
│   └── face_engine.py                         # Deteksi wajah, ekstraksi embedding 128-d, & scan kamera
├── services/
│   ├── attendance_service.py                  # Alur presensi real-time, anti-duplikasi, & log unknown
│   ├── auth_service.py                        # Validasi login administrator (PBKDF2-SHA256)
│   ├── report_service.py                      # Filter riwayat absensi & ekspor CSV / Excel / JSON
│   └── user_service.py                        # Logika CRUD pengguna & validasi NIM/NIP
├── storage/
│   └── db_handler.py                          # Handler database CSV (pandas) & log unknown
```

> Direktori *runtime* seperti `storage/data/`, `logs/`, dan `exports/` akan dibuat otomatis saat aplikasi dijalankan dan diabaikan oleh Git (`.gitignore`).

---

## Alur Kerja Sistem

Mengacu pada **Bab 4 SKPL**:

```text
[Menu Utama]
  ├── 1. Catat Kehadiran (Tanpa Login)
  │     └── Buka kamera -> Deteksi & cocokkan wajah (<= threshold)
  │           ├── Cocok & lolos jeda anti-duplikasi -> Simpan ke absensi.csv
  │           ├── Cocok tapi masih dalam masa jeda   -> Tolak sementara (tampil sisa menit)
  │           └── Tidak dikenal (Unknown)           -> Catat ke logs/unknown_attempts.log
  │
  ├── 2. Kelola Data Pengguna (Wajib Login Admin)
  │     ├── 1. Pendaftaran Pengguna Baru -> Input NIM/NIP, Nama, Role -> Rekam wajah (SPASI) -> Simpan
  │     ├── 2. Tampilkan Data Pengguna   -> Tampil semua atau cari via ID / NIM-NIP
  │     ├── 3. Edit Data Pengguna        -> Ubah Nama / NIM-NIP / Role berdasarkan ID atau NIM/NIP
  │     └── 4. Hapus Data Pengguna       -> Cari via ID / NIM-NIP -> Konfirmasi (y/n) -> Hapus profil, biometrik, & absensi
  │
  ├── 3. Rekap Absensi dan Pelaporan (Wajib Login Admin)
  │     └── Input filter (Tanggal Mulai, Tanggal Akhir, ID/NIM-NIP)
  │           └── Tampil tabel rekap -> Opsional ekspor (.csv / .xlsx / .json)
  │
  ├── 4. Konfigurasi Sistem (Wajib Login Admin)
  │     └── Ubah Indeks Kamera, Threshold (0.0–1.0), atau Delay Anti-Duplikasi -> Simpan ke .env
  │
  └── 0. Keluar
```

---

## Desain Basis Data & ERD

Mengacu pada **Bab 9.3 SKPL**, penyimpanan data menggunakan tiga berkas CSV terstruktur di folder `storage/data/` (dikelola menggunakan `pandas`):

| Entitas / Berkas | Kolom | Keterangan |
| :--- | :--- | :--- |
| **`pengguna.csv`** | `id_pengguna` *(PK)*, `nim_nip` *(Unique)*, `nama`, `role`, `username`, `password`, `tanggal_daftar` | Menyimpan profil pengguna (`USR001`, dst.) dan akun `Administrator` (`ADM001`) dengan password ter-hash `PBKDF2-SHA256`. |
| **`biometrik.csv`** | `id_biometrik` *(PK)*, `id_pengguna` *(FK, Unique)*, `vector_embedding` | Menyimpan vektor fitur wajah 128 dimensi (JSON string). Relasi **One-to-Zero-or-One (`1 : 0..1`)** dengan `pengguna`. |
| **`absensi.csv`** | `id_absensi` *(PK)*, `id_pengguna` *(FK)*, `tanggal_hadir`, `waktu_hadir`, `timestamp_hadir`, `status` | Menyimpan riwayat kehadiran pengguna. Relasi **One-to-Zero-or-Many (`1 : 0..N`)** dengan `pengguna`. |

Selain ketiga tabel di atas, percobaan akses oleh wajah yang tidak terdaftar disimpan pada `logs/unknown_attempts.log`.

---

## Prasyarat Sistem

- **Python** versi **3.8 atau lebih baru**
- **Kamera / Webcam** yang terhubung dan terdeteksi sistem operasi
- **Build Tools untuk `dlib`** *(jika belum tersedia binary wheel pada sistem Anda)*:
  - **Windows**: CMake + Visual Studio Build Tools (*Desktop development with C++*)
  - **Linux (Ubuntu/Debian)**: `sudo apt-get install build-essential cmake libopenblas-dev liblapack-dev`
  - **macOS**: Xcode Command Line Tools (`xcode-select --install`) dan `cmake` (`brew install cmake`)

---

## Instalasi & Konfigurasi

1. **Clone repositori**
   ```bash
   git clone https://github.com/CallMeYudhistira/FacialAbsenta.git
   cd FacialAbsenta
   ```

2. **Buat dan aktifkan *virtual environment* (disarankan)**
   ```bash
   # Windows (PowerShell)
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1

   # Linux / macOS
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Pasang seluruh dependensi**
   ```bash
   pip install -r requirements.txt
   ```

4. **Siapkan berkas `.env`**
   Salin `.env.example` menjadi `.env`:
   ```bash
   # Windows (PowerShell)
   Copy-Item .env.example .env

   # Linux / macOS
   cp .env.example .env
   ```

   Sesuaikan nilai pada berkas `.env` bila diperlukan:

   | Variabel | Default | Keterangan |
   | :--- | :--- | :--- |
   | `ADMIN_USERNAME` | `admin` | Username akun administrator bawaan saat inisialisasi DB |
   | `ADMIN_PASSWORD` | `admin123` | Password akun administrator bawaan saat inisialisasi DB |
   | `CAMERA_INDEX` | `0` | Indeks perangkat kamera OpenCV (`0` untuk kamera utama) |
   | `TOLERANCE_THRESHOLD` | `0.6` | Batas jarak *Euclidean* kemiripan wajah (`0.0` – `1.0`, makin kecil makin ketat) |
   | `ANTI_DUPLICATE_DELAY` | `30` | Jeda waktu minimum (menit) sebelum pengguna yang sama dapat absen kembali |
   | `DATA_DIR` *(opsional)* | `storage/data` | Direktori penyimpanan berkas CSV |
   | `UNKNOWN_LOG_PATH` *(opsional)* | `logs/unknown_attempts.log` | Lokasi log percobaan wajah tidak dikenal |
   | `EXPORT_DIR` *(opsional)* | `exports` | Lokasi penyimpanan hasil ekspor laporan |

---

## Cara Menjalankan & Menggunakan Aplikasi

Jalankan program utama dari direktori root proyek:

```bash
python main.py
```

Untuk melihat panduan argumen baris perintah:

```bash
python main.py --help
```

### Kontrol Kamera OpenCV
- **Pendaftaran Pengguna Baru (Menu 2 → 1)**:
  - Pastikan hanya **1 wajah** berada di depan kamera dengan pencahayaan cukup.
  - Tekan **`SPASI`** untuk mengambil potret dan mengekstrak *embedding* wajah.
  - Tekan **`Q`** atau **`ESC`** untuk membatalkan perekaman.
- **Presensi *Real-Time* (Menu 1)**:
  - Kamera memindai wajah secara otomatis (batas waktu *timeout* 30 detik).
  - Tekan **`Q`** atau **`ESC`** untuk membatalkan pemindaian.
