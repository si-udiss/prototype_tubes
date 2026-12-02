# Dokumentasi Lengkap & Alur Kerja Project — Facial Absenta

> **Dokumen ini dibuat sebagai panduan utama bagi seluruh anggota tim** agar memahami struktur folder, kegunaan setiap file, cara kerja setiap fungsi, alur aplikasi dari awal hingga akhir, arsitektur yang dipakai, serta pembagian tugas (*jobdesk*) pengembangan dari tahap **prototype** menuju **aplikasi final**.

---

## Daftar Isi

1. [Gambaran Umum Project](#1-gambaran-umum-project)
2. [Cara Menjalankan Aplikasi](#2-cara-menjalankan-aplikasi)
3. [Konsep Dasar Python yang Perlu Dipahami Tim](#3-konsep-dasar-python-yang-perlu-dipahami-tim)
4. [Arsitektur Perangkat Lunak: Layered Architecture](#4-arsitektur-perangkat-lunak-layered-architecture)
5. [Struktur Folder & Hubungan Antar File](#5-struktur-folder--hubungan-antar-file)
6. [Penjelasan Detail Setiap File & Fungsi](#6-penjelasan-detail-setiap-file--fungsi)
   - [6.1 Entry Point (`main.py`)](#61-entry-point-mainpy)
   - [6.2 Layer Config (`config/settings.py`)](#62-layer-config-configsettingspy)
   - [6.3 Layer Presentation / CLI (`cli/utils.py` & `cli/menu.py`)](#63-layer-presentation--cli-cliutilspy--climenupy)
   - [6.4 Layer Business Logic / Services (`services/`)](#64-layer-business-logic--services-services)
   - [6.5 Layer Core Engine (`engine/face_engine.py`)](#65-layer-core-engine-engineface_enginepy)
   - [6.6 Layer Data Access / Storage (`storage/db_handler.py`)](#66-layer-data-access--storage-storagedb_handlerpy)
   - [6.7 File Pendukung & Package (`__init__.py`, `flow.txt`, `README.md`, `.gitignore`)](#67-file-pendukung--package-__init__py-flowtxt-readmemd-gitignore)
7. [Alur Keseluruhan Aplikasi (End-to-End Flow)](#7-alur-keseluruhan-aplikasi-end-to-end-flow)
8. [Status Prototype vs Target Aplikasi Final](#8-status-prototype-vs-target-aplikasi-final)
9. [Panduan Pembagian Jobdesk Tim & Aturan Kolaborasi](#9-panduan-pembagian-jobdesk-tim--aturan-kolaborasi)

---

## 1. Gambaran Umum Project

**Facial Absenta** (Kelompok 7) adalah aplikasi absensi berbasis pengenalan wajah (*face recognition*) yang berjalan di terminal/command prompt (**CLI — Command Line Interface**).

Saat ini, kode di workspace berada pada tahap **Prototype Terstruktur**:
- Seluruh alur utama sesuai kebutuhan aplikasi (lihat [`flow.txt`](flow.txt)) sudah berjalan dari awal sampai akhir.
- **Belum memakai database asli** (data pengguna dan absensi sementara disimpan di memori RAM menggunakan `dict` dan `list` Python).
- **Belum memakai kamera/AI pengenalan wajah asli** (proses pemindaian wajah disimulasikan dengan mengetik ID pengguna di terminal).
- **Sudah dipecah menjadi modul-modul terpisah** menggunakan pola *Layered Architecture* agar anggota tim bisa langsung membagi pekerjaan tanpa saling menimpa kode satu sama lain.

---

## 2. Cara Menjalankan Aplikasi

1. Buka terminal (Command Prompt / PowerShell / Terminal VS Code).
2. Pastikan direktori aktif berada di root folder project ini (`_FacialAbsenta`).
3. Jalankan perintah:
   ```bash
   python main.py
   ```
4. **Kredensial Login Admin (Statis)** untuk masuk ke Menu 2, 3, dan 4:
   - **Username:** `admin`
   - **Password:** `admin123`
5. **Data Pengguna Bawaan (Dummy)** untuk simulasi absensi di Menu 1:
   - Ketik `USR001` (Budi Santoso) atau `USR002` (Siti Aminah)
   - Ketik `unknown` untuk mensimulasikan wajah tidak dikenali.

---

## 3. Konsep Dasar Python yang Perlu Dipahami Tim

Bagi anggota tim yang masih baru dengan Python atau project multi-file, berikut 6 istilah yang sering muncul di kode ini:

| Istilah | Penjelasan Sederhana | Contoh di Project Ini |
| :--- | :--- | :--- |
| **Entry Point** | File pertama yang dijalankan untuk menyalakan seluruh aplikasi. | `main.py` |
| **Module** | Satu file `.py` yang berisi kumpulan fungsi atau variabel. | `cli/utils.py`, `services/auth_service.py` |
| **Package & `__init__.py`** | Folder yang berisi modul-modul Python. File kosong `__init__.py` memberi tahu Python bahwa folder tersebut boleh di-`import`. | `cli/__init__.py`, `services/__init__.py` |
| **`import` / `from ... import ...`** | Cara meminjam fungsi atau variabel dari file lain agar bisa dipakai di file saat ini. | `from cli.menu import menu_utama` |
| **Dictionary (`dict`) & `list`** | Struktur data Python. `dict` menyimpan data berpasangan `{kunci: nilai}` (mirip JSON/tabel), sedangkan `list` menyimpan daftar berurutan `[item1, item2]`. | `_data_pengguna` (`dict`), `_riwayat_absensi` (`list`) |
| **Tuple Return `(a, b)`** | Satu fungsi bisa mengembalikan **lebih dari satu nilai** sekaligus, misalnya status berhasil/gagal beserta datanya. | `return "berhasil", {...}` di `proses_kehadiran()` |
| **Awalan Underscore `_`** | Tanda konvensi (kesepakatan) bahwa variabel atau fungsi tersebut bersifat **internal/privat** — hanya untuk dipakai di dalam file itu sendiri, bukan untuk di-`import` file lain. | `_data_pengguna`, `_ui_daftar_pengguna()` |

---

## 4. Arsitektur Perangkat Lunak: Layered Architecture

Project ini menggunakan pola **Layered Architecture (Arsitektur Berlapis)**.

### Analogi Sederhana: Restoran
Bayangkan aplikasi ini seperti sebuah **restoran**:
1. **Pelayan (`cli/`)** — Hanya berhadapan dengan pelanggan (user). Tugasnya mencatat pesanan (`input()`) dan menyajikan makanan ke meja (`print()`). Pelayan **tidak boleh** ikut memasak atau mengacak-acak gudang bahan.
2. **Koki / Manajer Dapur (`services/`)** — Otak dari aturan main (*business logic*). Koki menentukan urutan kerja: cek pesanan valid atau tidak, cek apakah orang ini sudah absen hari ini, baru catat kehadiran.
3. **Alat Khusus / Mesin (`engine/`)** — Mesin pemindai wajah (`face_engine.py`). Koki memanggil mesin ini saat butuh memotret atau mengenali wajah.
4. **Gudang Penyimpanan (`storage/`)** — Tempat menyimpan dan mengambil bahan/data (`db_handler.py`). Hanya koki (`services/`) yang boleh meminta atau menyimpan data ke gudang.
5. **Buku Aturan & Pengaturan (`config/`)** — Berisi pengaturan umum seperti username/password admin, indeks kamera, dan batas sensitivitas (`settings.py`).

### Pembagian 4 Layer + 1 Config pada Project

```mermaid
flowchart TB
    Main["main.py (Entry Point)"]
    CLI["Layer 1: Presentation / UI Layer\n(cli/menu.py, cli/utils.py)"]
    Services["Layer 2: Business Logic / Service Layer\n(services/auth_service.py, user_service.py,\nattendance_service.py, report_service.py)"]
    Engine["Layer 3a: Core Engine Layer\n(engine/face_engine.py)"]
    Storage["Layer 3b: Data Access / Storage Layer\n(storage/db_handler.py)"]
    Config["Cross-Cutting: Configuration\n(config/settings.py)"]

    Main --> CLI
    CLI --> Services
    CLI --> Config
    Services --> Engine
    Services --> Storage
    Services --> Config
    Engine --> Config
```

### Kenapa Memakai Arsitektur Ini?
1. **Mudah Membagi Jobdesk Tim:** Satu orang bisa fokus mengurus tampilan terminal (`cli/`), satu orang mengurus kamera & AI (`engine/`), satu orang mengurus database (`storage/`), tanpa takut kodenya tabrakan.
2. **Mudah Diganti / Di-upgrade:** Nanti saat mengganti penyimpanan sementara (`dict`) menjadi database asli (`SQLite`/`MySQL`), kita cukup mengubah isi file `storage/db_handler.py` **tanpa perlu membongkar `cli/menu.py`**.
3. **Mudah Mencari Bug (Error):** Jika tampilan menu berantakan, cek `cli/`. Jika aturan absen ganda salah, cek `services/attendance_service.py`. Jika data tidak tersimpan, cek `storage/db_handler.py`.

---

## 5. Struktur Folder & Hubungan Antar File

### Struktur Folder Workspace

```text
_FacialAbsenta/
├── main.py                        # Entry point (pintu masuk pertama aplikasi)
├── flow.txt                       # Dokumen rancangan alur menu berdasarkan SKPL
├── README.md                      # Judul repository
├── .gitignore                     # Daftar file/folder yang diabaikan Git (seperti __pycache__, .env)
├── FLOW_EXPLAINATION.md           # File dokumentasi yang sedang Anda baca ini
│
├── config/                        # [Layer Config] Pengaturan sistem & kredensial
│   ├── __init__.py                # Penanda package Python
│   └── settings.py                # Kredensial admin & dictionary konfigurasi runtime
│
├── cli/                           # [Layer UI] Tampilan terminal & input pengguna
│   ├── __init__.py                # Penanda package Python
│   ├── menu.py                    # Semua tampilan menu, sub-menu, tabel, dan input user
│   └── utils.py                   # Fungsi bantu tampilan: garis(), header(), tekan_enter()
│
├── services/                      # [Layer Logika Bisnis] Aturan & alur proses inti
│   ├── __init__.py                # Penanda package Python
│   ├── auth_service.py            # Logika validasi login admin
│   ├── user_service.py            # Logika pendaftaran & CRUD pengguna
│   ├── attendance_service.py      # Logika catat kehadiran & cek anti-duplikasi
│   └── report_service.py          # Logika filter rekap absensi & ekspor laporan
│
├── engine/                        # [Layer Engine] Pemrosesan biometrik wajah
│   ├── __init__.py                # Penanda package Python
│   └── face_engine.py             # Simulasi scan wajah & rekam wajah
│
└── storage/                       # [Layer Data] Akses penyimpanan data
    ├── __init__.py                # Penanda package Python
    └── db_handler.py              # Penyimpanan sementara (dict/list) & fungsi CRUD data
```

### Peta Ketergantungan (Siapa Memanggil Siapa)

Diagram di bawah ini menunjukkan arah `import` antar file Python di dalam project:

```mermaid
flowchart LR
    main["main.py"] --> menu["cli/menu.py"]

    menu --> utils["cli/utils.py"]
    menu --> settings["config/settings.py"]
    menu --> auth["services/auth_service.py"]
    menu --> att["services/attendance_service.py"]
    menu --> usr["services/user_service.py"]
    menu --> rep["services/report_service.py"]

    auth --> settings
    att --> settings
    att --> db["storage/db_handler.py"]
    att --> face["engine/face_engine.py"]
    usr --> db
    usr --> face
    rep --> db
    face --> settings
```

### Tabel Matriks Hubungan Antar File (`import`)

| File yang Mengimpor | Mengimpor dari File | Item yang Diimpor | Tujuan Pemakaian |
| :--- | :--- | :--- | :--- |
| `main.py` | `cli/menu.py` | `menu_utama` | Menjalankan loop menu utama saat aplikasi dibuka |
| `cli/menu.py` | `cli/utils.py` | `header`, `garis`, `tekan_enter` | Merapikan tampilan kotak judul, garis pemisah, dan jeda layar |
| `cli/menu.py` | `config/settings.py` | `config` | Menampilkan & mengubah parameter konfigurasi di Menu 4 |
| `cli/menu.py` | `services/auth_service.py` | `validasi_login` | Mengecek username & password admin sebelum masuk Menu 2, 3, 4 |
| `cli/menu.py` | `services/attendance_service.py` | `proses_kehadiran` | Menjalankan alur absensi di Menu 1 |
| `cli/menu.py` | `services/user_service.py` | `daftar_pengguna_baru`, `lihat_semua_pengguna`, `lihat_pengguna`, `edit_data_pengguna`, `hapus_data_pengguna` | Menjalankan operasi CRUD pengguna di Menu 2 |
| `cli/menu.py` | `services/report_service.py` | `filter_absensi`, `ekspor_csv`, `ekspor_json` | Mengambil data rekap terfilter dan memanggil ekspor di Menu 3 |
| `services/auth_service.py` | `config/settings.py` | `ADMIN_USERNAME`, `ADMIN_PASSWORD` | Membandingkan input login dengan kredensial admin |
| `services/user_service.py` | `storage/db_handler.py` | `get_semua_pengguna`, `get_pengguna`, `tambah_pengguna`, `update_pengguna`, `hapus_pengguna` | Membaca & memodifikasi data pengguna di storage |
| `services/user_service.py` | `engine/face_engine.py` | `rekam_wajah` | Memicu simulasi perekaman wajah saat mendaftarkan user baru |
| `services/attendance_service.py` | `config/settings.py` | `config` | Mengambil nilai `anti_duplicate_delay_menit` saat terjadi absen ganda |
| `services/attendance_service.py` | `storage/db_handler.py` | `get_pengguna`, `get_riwayat_absensi`, `tambah_absensi` | Mencari user, mengecek riwayat hari ini, dan menyimpan absen baru |
| `services/attendance_service.py` | `engine/face_engine.py` | `scan_wajah` | Memicu simulasi pemindaian wajah untuk mendapat ID yang terdeteksi |
| `services/report_service.py` | `storage/db_handler.py` | `get_riwayat_absensi` | Mengambil semua daftar absensi untuk difilter |
| `engine/face_engine.py` | `config/settings.py` | `config` | Menampilkan nilai `threshold` dan `anti_duplicate_delay_menit` saat scan |

> **Catatan:** `cli/utils.py`, `config/settings.py`, dan `storage/db_handler.py` adalah file "paling dasar" karena **tidak mengimpor modul lokal lain** di dalam project ini.

---

## 6. Penjelasan Detail Setiap File & Fungsi

### 6.1 Entry Point (`main.py`)

- **Kegunaan File:** Pintu gerbang utama untuk menyalakan aplikasi. File ini sengaja dibuat sangat singkat agar tidak ada logika yang menumpuk di root project.
- **Cara Kerja:**
  - Mengimpor fungsi `menu_utama` dari `cli/menu.py`.
  - Blok `if __name__ == "__main__":` memastikan `menu_utama()` hanya berjalan ketika file `main.py` dieksekusi langsung (bukan saat di-import file lain).

---

### 6.2 Layer Config (`config/settings.py`)

- **Kegunaan File:** Menyimpan seluruh konfigurasi teknis sistem dan kredensial login administrator di satu tempat terpusat. Di masa depan, file ini akan membaca variabel dari file `.env`.
- **Variabel yang Dideklarasikan:**
  1. `ADMIN_USERNAME = "admin"` (`str`) — Username statis untuk login admin.
  2. `ADMIN_PASSWORD = "admin123"` (`str`) — Password statis untuk login admin.
  3. `config` (`dict`) — Menyimpan 3 parameter teknis yang dapat diubah saat program berjalan (*runtime*):
     - `"camera_index": 0` (`int`) — Nomor indeks kamera (0 biasanya kamera utama/webcam bawaan laptop).
     - `"threshold": 0.6` (`float`) — Ambang batas kemiripan wajah (`0.0` sampai `1.0`).
     - `"anti_duplicate_delay_menit": 30` (`int`) — Batas jeda waktu dalam menit untuk mencegah absen ganda.
- **Fungsi yang Dideklarasikan:** Tidak ada fungsi di file ini (hanya variabel/konstanta konfigurasi).

---

### 6.3 Layer Presentation / CLI (`cli/utils.py` & `cli/menu.py`)

#### A. `cli/utils.py`
- **Kegunaan File:** Kumpulan fungsi pembantu (*helper*) agar tampilan teks di terminal rapi dan konsisten tanpa perlu menulis kode `print("=" * 50)` berulang kali.
- **Fungsi yang Dideklarasikan:**

| Nama Fungsi | Parameter | Return | Kegunaan & Cara Kerja |
| :--- | :--- | :--- | :--- |
| `garis(char="=", panjang=50)` | `char` (default `"="`), `panjang` (default `50`) | `None` | Mencetak satu baris karakter pemisah sebanyak `panjang` kali (misal `====...` atau `----...`). |
| `header(judul)` | `judul` (`str`) | `None` | Mencetak kotak judul menu dengan memanggil `garis()`, mencetak `judul`, lalu memanggil `garis()` lagi. |
| `tekan_enter()` | *(tidak ada)* | `None` | Menahan layar terminal dengan `input("\n[Tekan Enter untuk kembali ke menu...]")` agar user sempat membaca output sebelum layar kembali ke menu. |

#### B. `cli/menu.py`
- **Kegunaan File:** Mengatur seluruh interaksi antara pengguna/admin dan aplikasi di terminal. File ini **hanya bertugas menampilkan menu/hasil (`print`) dan menerima ketikan (`input`)**, sedangkan keputusan bisnis diserahkan ke layer `services/`.
- **Variabel Lokal Penting di Menu 3:**
  - `filter_tanggal = "2026-11-06"` dan `filter_id = None` di dalam `menu_rekap_absensi()` adalah **parameter filter statis** (sesuai kebutuhan prototype agar mudah dites sebelum dibuat input filter dinamis).
- **Fungsi yang Dideklarasikan (10 fungsi):**

| Nama Fungsi | Sifat | Return | Kegunaan & Cara Kerja |
| :--- | :--- | :--- | :--- |
| `menu_utama()` | Publik | `None` | Loop utama (`while True`) aplikasi. Menampilkan 5 opsi (`1` Catat Kehadiran, `2` Kelola Data Pengguna, `3` Rekap Absensi, `4` Konfigurasi Sistem, `0` Keluar). Pilihan `1` langsung dijalankan, sedangkan pilihan `2`, `3`, `4` wajib lolos `menu_login_admin()` terlebih dahulu. |
| `menu_login_admin()` | Publik | `bool` | Meminta input `Username` dan `Password`, memanggil `validasi_login(username, password)`. Menampilkan pesan sukses (`True`) atau error (`False`). |
| `menu_catat_kehadiran()` | Publik | `None` | Menampilkan header Menu 1, memanggil `proses_kehadiran()`, lalu mencetak pesan terminal berdasarkan 4 kemungkinan `status`: `"unknown"`, `"tidak_ditemukan"`, `"duplikat"`, atau `"berhasil"`. |
| `menu_kelola_pengguna()` | Publik | `None` | Loop sub-menu Menu 2 dengan pilihan `1` Daftar Baru, `2` Tampilkan, `3` Edit, `4` Hapus, `0` Kembali. |
| `_ui_daftar_pengguna()` | Internal (`_`) | `None` | Meminta input `NIM/NIP`, `Nama Lengkap`, `Jabatan`. Mengirimnya ke `daftar_pengguna_baru()`. Jika sukses, mengambil detailnya via `lihat_pengguna()` dan mencetak ringkasan pendaftaran. |
| `_ui_tampilkan_pengguna()` | Internal (`_`) | `None` | Memanggil `lihat_semua_pengguna()`. Jika ada data, mencetak tabel kolom `ID`, `Nama`, `NIM/NIP`, `Jabatan`, dan status `Wajah` (`✓` atau `✗`). |
| `_ui_edit_pengguna()` | Internal (`_`) | `None` | Meminta ID pengguna, mengecek keberadaannya via `lihat_pengguna(uid)`, menampilkan data lama, lalu meminta input baru (boleh dikosongkan jika tidak diubah) dan memanggil `edit_data_pengguna()`. |
| `_ui_hapus_pengguna()` | Internal (`_`) | `None` | Meminta ID pengguna, mengecek via `lihat_pengguna(uid)`, menampilkan ringkasan data, meminta konfirmasi `(y/n)`, dan jika `"y"` memanggil `hapus_data_pengguna(uid)`. |
| `menu_rekap_absensi()` | Publik | `None` | Menerapkan filter statis (`filter_tanggal = "2026-11-06"`, `filter_id = None`), memanggil `filter_absensi()`, mencetak tabel hasil, lalu menawarkan ekspor CSV (`1` -> `ekspor_csv`), JSON (`2` -> `ekspor_json`), atau batal (`0`). |
| `menu_konfigurasi_sistem()` | Publik | `None` | Loop sub-menu Menu 4 untuk melihat dan mengubah langsung isi `config["camera_index"]` (validasi `int`), `config["threshold"]` (validasi `float` antara `0.0`–`1.0`), dan `config["anti_duplicate_delay_menit"]` (validasi `int`). |

---

### 6.4 Layer Business Logic / Services (`services/`)

Layer ini berisi aturan bisnis murni. Semua fungsi di sini dipanggil oleh `cli/menu.py`.

#### A. `services/auth_service.py`
- **Kegunaan File:** Menangani logika autentikasi / validasi kredensial administrator.
- **Fungsi yang Dideklarasikan:**

| Nama Fungsi | Parameter | Return | Kegunaan & Cara Kerja |
| :--- | :--- | :--- | :--- |
| `validasi_login(username, password)` | `username` (`str`), `password` (`str`) | `bool` | Membandingkan `username == ADMIN_USERNAME` dan `password == ADMIN_PASSWORD` dari `config/settings.py`. Mengembalikan `True` jika keduanya cocok, `False` jika tidak. |

#### B. `services/user_service.py`
- **Kegunaan File:** Menangani alur logika CRUD (*Create, Read, Update, Delete*) data pengguna dengan menghubungkan `storage/db_handler.py` dan `engine/face_engine.py`.
- **Fungsi yang Dideklarasikan:**

| Nama Fungsi | Parameter | Return | Kegunaan & Cara Kerja |
| :--- | :--- | :--- | :--- |
| `daftar_pengguna_baru(nim_nip, nama, jabatan)` | `nim_nip`, `nama`, `jabatan` (`str`) | `tuple`: `(bool, str)` | 1) Validasi bahwa ketiga field tidak kosong; jika kosong, mengembalikan `(False, "Semua field harus diisi!")`.<br>2) Memanggil `rekam_wajah()` dari `face_engine`.<br>3) Memanggil `tambah_pengguna(nama, nim_nip, jabatan)` di `db_handler` dan mengembalikan `(True, id_baru)`. |
| `lihat_semua_pengguna()` | *(tidak ada)* | `dict` | Meneruskan seluruh dictionary pengguna dari `get_semua_pengguna()`. |
| `lihat_pengguna(uid)` | `uid` (`str`, mis. `"USR001"`) | `dict` atau `None` | Mencari data satu pengguna lewat `get_pengguna(uid)`. |
| `edit_data_pengguna(uid, nama=None, nim_nip=None, jabatan=None)` | `uid`, `nama`, `nim_nip`, `jabatan` | `bool` | Meneruskan field yang diubah ke `update_pengguna()` di `db_handler`. |
| `hapus_data_pengguna(uid)` | `uid` (`str`) | `bool` | Menghapus pengguna beserta data biometriknya lewat `hapus_pengguna(uid)`. |

#### C. `services/attendance_service.py`
- **Kegunaan File:** Menangani inti logika presensi: memicu pemindaian wajah, memeriksa apakah ID terdaftar, memeriksa absen ganda, dan mencatat kehadiran baru.
- **Fungsi yang Dideklarasikan:**

| Nama Fungsi | Parameter | Return | Kegunaan & Cara Kerja |
| :--- | :--- | :--- | :--- |
| `proses_kehadiran()` | *(tidak ada)* | `tuple`: `(status, detail)` | Menjalankan 5 langkah berurutan:<br>1. Memanggil `scan_wajah()` untuk memperoleh `id_terdeteksi` dan mengambil timestamp saat ini (`YYYY-MM-DD HH:MM:SS`).<br>2. **Cek Unknown:** Jika `id_terdeteksi.lower() == "unknown"`, langsung mengembalikan `("unknown", log_string)`.<br>3. **Cek Terdaftar:** Memanggil `get_pengguna(id_terdeteksi)`. Jika `None`, mengembalikan `("tidak_ditemukan", id_terdeteksi)`.<br>4. **Cek Duplikasi:** Mengambil `hari_ini` (`YYYY-MM-DD`) dan memeriksa seluruh `get_riwayat_absensi()`. Jika sudah ada record dengan `id_pengguna` yang sama pada tanggal `hari_ini`, mengembalikan `("duplikat", {"nama": ..., "delay": config["anti_duplicate_delay_menit"]})`.<br>5. **Catat Hadir:** Memanggil `tambah_absensi(...)` dan mengembalikan `("berhasil", {"nama": ..., "nim_nip": ..., "waktu": ...})`. |

#### D. `services/report_service.py`
- **Kegunaan File:** Menangani penyaringan data riwayat absensi serta persiapan ekspor laporan ke CSV dan JSON.
- **Fungsi yang Dideklarasikan:**

| Nama Fungsi | Parameter | Return | Kegunaan & Cara Kerja |
| :--- | :--- | :--- | :--- |
| `filter_absensi(tanggal=None, id_pengguna=None)` | `tanggal` (`str`/`None`), `id_pengguna` (`str`/`None`) | `list` of `dict` | Melakukan iterasi pada `get_riwayat_absensi()`. Jika `tanggal` diisi, mencocokkan awalan string `record["waktu"].startswith(tanggal)`. Jika `id_pengguna` diisi, mencocokkan `record["id_pengguna"] == id_pengguna`. Mengembalikan daftar record yang lolos kedua filter. |
| `ekspor_csv(data, tanggal)` | `data` (`list`), `tanggal` (`str`) | `str` (nama file) | **Masih simulasi (`# TODO`)**: Membentuk nama file `f"rekap_absensi_{tanggal}.csv"` dan mengembalikannya tanpa menulis file ke disk. |
| `ekspor_json(data, tanggal)` | `data` (`list`), `tanggal` (`str`) | `str` (nama file) | **Masih simulasi (`# TODO`)**: Membentuk nama file `f"rekap_absensi_{tanggal}.json"` dan mengembalikannya tanpa menulis file ke disk. |

---

### 6.5 Layer Core Engine (`engine/face_engine.py`)

- **Kegunaan File:** Bertanggung jawab atas seluruh proses *computer vision* dan pengenalan wajah (deteksi kamera, pengambilan foto, ekstraksi vektor biometrik/embedding, serta pencocokan wajah). Saat ini masih berupa **simulasi CLI** (masih memakai `print()` dan `input()` sementara) sehingga belum memerlukan library berat seperti OpenCV atau `face_recognition`.
- **Fungsi yang Dideklarasikan:**

| Nama Fungsi | Parameter | Return | Kegunaan & Cara Kerja |
| :--- | :--- | :--- | :--- |
| `scan_wajah()` | *(tidak ada)* | `str` (`id_terdeteksi`) | Menampilkan teks simulasi kamera aktif beserta nilai `config["threshold"]` dan `config["anti_duplicate_delay_menit"]`, lalu meminta input teks ID pengguna (atau `'unknown'`) dan mengembalikan input tersebut yang sudah di-`.strip()`. |
| `rekam_wajah()` | *(tidak ada)* | `bool` (`True`) | Menampilkan teks simulasi pemotretan wajah dan ekstraksi vektor biometrik, lalu mengembalikan `True`. |

---

### 6.6 Layer Data Access / Storage (`storage/db_handler.py`)

- **Kegunaan File:** Satu-satunya file yang boleh memegang dan mengubah data mentah pengguna maupun riwayat absensi. Di tahap prototype, file ini berperan sebagai "database mini" di dalam RAM.
- **Variabel Internal (Privat, berawalan `_`):**
  1. `_data_pengguna` (`dict`): Menyimpan profil pengguna dengan format:
     ```python
     {
         "USR001": {
             "nama": "Budi Santoso",
             "nim_nip": "2201001",
             "jabatan": "Mahasiswa",
             "wajah_terdaftar": True,
         },
         "USR002": { ... }
     }
     ```
  2. `_riwayat_absensi` (`list` of `dict`): Berisi 2 data contoh awal bertanggal `"2026-11-06"`, dengan format setiap item:
     `{"id_pengguna": "...", "nama": "...", "waktu": "YYYY-MM-DD HH:MM:SS", "status": "Hadir"}`.
  3. `_id_counter` (`int`): Bernilai awal `len(_data_pengguna) + 1` (yaitu `3`) untuk membuat ID otomatis `USR003`, `USR004`, dan seterusnya.
- **Fungsi yang Dideklarasikan (7 fungsi):**

| Nama Fungsi | Parameter | Return | Kegunaan & Cara Kerja |
| :--- | :--- | :--- | :--- |
| `get_semua_pengguna()` | *(tidak ada)* | `dict` | Mengembalikan seluruh isi `_data_pengguna`. |
| `get_pengguna(uid)` | `uid` (`str`) | `dict` atau `None` | Mengambil satu data pengguna menggunakan `_data_pengguna.get(uid)` (aman tanpa error jika ID tidak ada). |
| `tambah_pengguna(nama, nim_nip, jabatan)` | `nama`, `nim_nip`, `jabatan` (`str`) | `str` (`id_baru`) | Membuat ID berformat `f"USR{_id_counter:03d}"`, menaikkan `_id_counter += 1`, menyimpan dictionary user baru dengan `"wajah_terdaftar": True`, lalu mengembalikan `id_baru`. |
| `update_pengguna(uid, **fields)` | `uid` (`str`), `**fields` (keyword arguments bebas, mis. `nama=...`) | `bool` | Jika `uid` tidak ditemukan, mengembalikan `False`. Jika ada, hanya menimpa field yang nilainya tidak kosong (`if value:`), lalu mengembalikan `True`. |
| `hapus_pengguna(uid)` | `uid` (`str`) | `bool` | Menghapus key `uid` dari `_data_pengguna` (`del`) dan mengembalikan `True`; jika `uid` tidak ditemukan, mengembalikan `False`. |
| `get_riwayat_absensi()` | *(tidak ada)* | `list` | Mengembalikan seluruh list `_riwayat_absensi`. |
| `tambah_absensi(id_pengguna, nama, waktu, status="Hadir")` | `id_pengguna`, `nama`, `waktu`, `status` (default `"Hadir"`) | `dict` (`record`) | Membuat dictionary record absensi baru, menambahkannya ke `_riwayat_absensi` lewat `.append()`, dan mengembalikan record tersebut. |

> **Perhatian Penting untuk Tim:** Perhatikan urutan parameter `tambah_pengguna(nama, nim_nip, jabatan)` di `db_handler.py` vs `daftar_pengguna_baru(nim_nip, nama, jabatan)` di `user_service.py` — urutannya sedikit berbeda (`nama` dulu vs `nim_nip` dulu). Saat ini `user_service.py` sudah menyesuaikan pemanggilannya dengan benar (`tambah_pengguna(nama, nim_nip, jabatan)`).

---

### 6.7 File Pendukung & Package (`__init__.py`, `flow.txt`, `README.md`, `.gitignore`)

| File | Kegunaan |
| :--- | :--- |
| `cli/__init__.py`, `config/__init__.py`, `engine/__init__.py`, `services/__init__.py`, `storage/__init__.py` | File kosong penanda *Python Package* agar setiap folder bisa di-`import` (mis. `from services.user_service import ...`). Jangan dihapus. |
| `flow.txt` | Dokumen teks acuan kebutuhan fitur dan alur menu berdasarkan dokumen *"SKPL Kelompok 7 Facial Absenta.pdf"*. |
| `README.md` | File markdown berisi judul `# FacialAbsenta` sebagai halaman pengenalan repository. |
| `.gitignore` | Konfigurasi standar Python untuk Git agar file cache (`__pycache__/`, `*.pyc`), environment (`.venv/`, `.env`), file database lokal (`db.sqlite3`), dan pengaturan editor (`.vscode/`) tidak ikut ter-upload ke Git. |

---

## 7. Alur Keseluruhan Aplikasi (End-to-End Flow)

### Diagram Alur Utama Aplikasi

```mermaid
flowchart TD
    Start(["Jalankan: python main.py"]) --> MainMenu["cli/menu.py: menu_utama()"]
    MainMenu --> Pilih{"Pilih Menu (0-4)"}

    Pilih -- "1: Catat Kehadiran" --> M1["menu_catat_kehadiran()\n(Tanpa Login Admin)"]
    M1 --> MainMenu

    Pilih -- "2, 3, atau 4" --> Auth["menu_login_admin()\n-> auth_service.validasi_login()"]
    Auth -- "Salah" --> MainMenu
    Auth -- "Benar (admin / admin123)" --> CekMenu{"Menu mana?"}

    CekMenu -- "2" --> M2["menu_kelola_pengguna()\n(1.Daftar / 2.Tampil / 3.Edit / 4.Hapus)"]
    CekMenu -- "3" --> M3["menu_rekap_absensi()\n(Filter Statis + Ekspor CSV/JSON)"]
    CekMenu -- "4" --> M4["menu_konfigurasi_sistem()\n(Camera / Threshold / Delay)"]

    M2 --> MainMenu
    M3 --> MainMenu
    M4 --> MainMenu

    Pilih -- "0: Keluar" --> End(["Tutup Aplikasi"])
```

### Rincian Alur Tiap Fitur

#### A. Alur Menu 1 — Catat Kehadiran (Presensi Real-Time)

Menu ini **tidak membutuhkan login admin** karena dipakai langsung oleh mahasiswa/dosen/staf.

```mermaid
sequenceDiagram
    actor User as Pengguna (Mahasiswa/Staf)
    participant CLI as cli/menu.py
    participant Att as services/attendance_service.py
    participant Engine as engine/face_engine.py
    participant DB as storage/db_handler.py

    User->>CLI: Pilih Menu 1
    CLI->>Att: proses_kehadiran()
    Att->>Engine: scan_wajah()
    Engine-->>User: Tampilkan config & minta input ID / 'unknown'
    User-->>Engine: Ketik ID (misal USR001)
    Engine-->>Att: Kembalikan id_terdeteksi

    alt id_terdeteksi == "unknown"
        Att-->>CLI: ("unknown", log_string)
        CLI-->>User: Tampilkan [!] Wajah tidak dikenali & [LOG]
    else ID tidak ada di DB
        Att->>DB: get_pengguna(id_terdeteksi)
        DB-->>Att: None
        Att-->>CLI: ("tidak_ditemukan", id_terdeteksi)
        CLI-->>User: Tampilkan [✗] ID tidak ditemukan
    else Sudah absen di tanggal hari ini
        Att->>DB: get_riwayat_absensi()
        DB-->>Att: daftar riwayat
        Att-->>CLI: ("duplikat", {nama, delay})
        CLI-->>User: Tampilkan [!] Sudah absen hari ini
    else Lolos semua pengecekan
        Att->>DB: tambah_absensi(id, nama, waktu)
        DB-->>Att: record baru tersimpan
        Att-->>CLI: ("berhasil", {nama, nim_nip, waktu})
        CLI-->>User: Tampilkan [✓] Kehadiran berhasil dicatat
    end
```

#### B. Alur Menu 2 — Kelola Data Pengguna (Khusus Admin)
1. Admin lolos login (`admin` / `admin123`) -> masuk ke `menu_kelola_pengguna()`.
2. **Sub-menu 1 (Pendaftaran Baru):** Input `NIM/NIP`, `Nama Lengkap`, `Jabatan` -> `user_service.daftar_pengguna_baru()` mengecek tidak ada field kosong -> memanggil `face_engine.rekam_wajah()` -> menyimpan ke `_data_pengguna` lewat `db_handler.tambah_pengguna()` dengan ID otomatis (`USR003`, dst.).
3. **Sub-menu 2 (Tampilkan Data):** Mengambil seluruh pengguna lewat `lihat_semua_pengguna()` dan menampilkannya dalam bentuk tabel rapi.
4. **Sub-menu 3 (Edit Data):** Input ID -> cek apakah ID ada via `lihat_pengguna(uid)` -> input data baru (jika ditekan Enter/kosong, data lama dipertahankan) -> `edit_data_pengguna()` memperbarui data di `db_handler`.
5. **Sub-menu 4 (Hapus Data):** Input ID -> cek keberadaan ID -> tampilkan nama & NIM/NIP -> konfirmasi `(y/n)` -> jika `y`, `hapus_data_pengguna()` menghapus data dari `_data_pengguna`.

#### C. Alur Menu 3 — Rekap Absensi dan Pelaporan (Khusus Admin)
1. Admin lolos login -> masuk ke `menu_rekap_absensi()`.
2. Sistem menggunakan filter statis: `filter_tanggal = "2026-11-06"` dan `filter_id = None` (semua user).
3. `report_service.filter_absensi()` menyaring `_riwayat_absensi` di `db_handler.py`.
4. Hasil ditampilkan dalam bentuk tabel beserta jumlah total kehadiran.
5. Admin dapat memilih opsi ekspor: `1` CSV (`ekspor_csv`), `2` JSON (`ekspor_json`), atau `0` Tidak.

#### D. Alur Menu 4 — Konfigurasi Sistem (Khusus Admin)
1. Admin lolos login -> masuk ke `menu_konfigurasi_sistem()`.
2. Menampilkan nilai terkini dari dictionary `config` di `config/settings.py`.
3. Admin memilih nomor parameter yang ingin diubah:
   - `1` Indeks Kamera (`int`)
   - `2` Threshold Sensitivitas (`float`, divalidasi harus di antara `0.0` dan `1.0`)
   - `3` Anti-Duplikasi dalam menit (`int`)
4. Perubahan langsung tersimpan di dictionary `config` selama aplikasi belum ditutup.

---

## 8. Status Prototype vs Target Aplikasi Final

Agar tim tahu bagian mana yang sudah selesai dan bagian mana yang harus dikerjakan berikutnya sesuai [`flow.txt`](flow.txt), berikut perbandingannya:

| Fitur / Komponen | Kondisi Prototype Saat Ini | Target Aplikasi Final (Sesuai `flow.txt`) |
| :--- | :--- | :--- |
| **Penyimpanan Data (`storage/`)** | Disimpan di RAM (`_data_pengguna` & `_riwayat_absensi`). Data hilang saat program ditutup. | Menggunakan database permanen (mis. SQLite/MySQL) untuk tabel pengguna, vektor biometrik, dan log absensi. |
| **Face Recognition (`engine/`)** | Simulasi ketik ID di terminal (`scan_wajah`, `rekam_wajah`). | Membuka webcam via OpenCV (`camera_index`), deteksi wajah, ekstraksi vektor embedding biometrik, dan pencocokan jarak dengan `threshold`. |
| **Anti-Duplikasi (`attendance_service.py`)** | Mengecek apakah sudah ada record di **tanggal hari ini** (`waktu.startswith(hari_ini)`), belum menghitung selisih menit. | Menghitung selisih waktu absensi terakhir terhadap `config["anti_duplicate_delay_menit"]`. |
| **Log Wajah Unknown (`attendance_service.py`)** | Hanya dicetak di layar (`[LOG] ...`), belum disimpan permanen. | Disimpan ke file log atau tabel khusus unknown log di database. |
| **Filter & Ekspor Laporan (`report_service.py` & `cli/menu.py`)** | Filter masih statis (`2026-11-06`, `ID=None`). Ekspor CSV/JSON hanya mengembalikan string nama file (`# TODO`). Belum ada opsi Excel. | Admin bisa input filter rentang tanggal dan ID/NIM dinamis. Fungsi ekspor benar-benar membuat file `.csv`, `.xlsx` (Excel), dan `.json`. |
| **Konfigurasi & Kredensial (`config/settings.py`)** | Kredensial dan nilai config ditulis statis di kode (`settings.py`), perubahan hilang saat restart. | Membaca/menyimpan pengaturan dari file eksternal `.env` (menggunakan `python-dotenv`) atau file konfigurasi persisten. |

---

## 9. Panduan Pembagian Jobdesk Tim & Aturan Kolaborasi

Karena project sudah memakai *Layered Architecture*, pekerjaan bisa dibagi rata kepada **5–6 anggota tim** tanpa saling mengganggu file satu sama lain.

### Rekomendasi Pembagian Jobdesk

| Peran / Anggota | File Tanggung Jawab | Tugas Utama Menuju Aplikasi Final |
| :--- | :--- | :--- |
| **1. UI / CLI Developer** | `cli/menu.py`<br>`cli/utils.py`<br>`main.py` | - Mengubah filter statis di Menu 3 (`menu_rekap_absensi`) menjadi input dinamis (rentang tanggal & ID/NIM).<br>- Menambahkan pilihan ekspor Excel di Menu 3.<br>- Merapikan pesan error, validasi input terminal, dan UX menu. |
| **2. Face Engine Developer** | `engine/face_engine.py` | - Mengintegrasikan kamera (OpenCV) memakai `config["camera_index"]`.<br>- Implementasi deteksi wajah & ekstraksi embedding (mis. `face_recognition` / `InsightFace` / `dlib`) di `rekam_wajah()` dan `scan_wajah()`.<br>- Menghitung kecocokan wajah menggunakan batas `config["threshold"]`. |
| **3. Database / Storage Developer** | `storage/db_handler.py` | - Mengganti `_data_pengguna` dan `_riwayat_absensi` dengan database asli (mis. `sqlite3`).<br>- Menambah fungsi simpan/baca vektor embedding biometrik.<br>- Menambah fungsi simpan log wajah `Unknown`.<br>- **Penting:** Pertahankan nama-nama fungsi yang sudah ada agar `services/` tidak rusak. |
| **4. Business Logic — Absensi & User** | `services/attendance_service.py`<br>`services/user_service.py` | - Mengubah cek anti-duplikasi di `proses_kehadiran()` agar menghitung selisih menit berdasarkan `config["anti_duplicate_delay_menit"]` (bukan sekadar cek tanggal).<br>- Mengirim log wajah `Unknown` ke `db_handler` agar tersimpan.<br>- Menyesuaikan alur simpan & hapus embedding saat registrasi/hapus user. |
| **5. Business Logic — Laporan & Config/Auth** | `services/report_service.py`<br>`services/auth_service.py`<br>`config/settings.py` | - Implementasi penulisan file nyata di `ekspor_csv()`, `ekspor_json()`, dan tambah `ekspor_excel()`.<br>- Upgrade `filter_absensi()` agar mendukung rentang tanggal (`tanggal_mulai` s.d. `tanggal_selesai`).<br>- Menghubungkan `settings.py` dengan file `.env` (dan penyimpanan perubahan konfigurasi dari Menu 4), serta hashing password admin jika diperlukan. |

> *Catatan: Jika jumlah anggota tim lebih sedikit (misal 3–4 orang), Peran 4 & 5 bisa digabung menjadi satu **Backend Services Developer**, atau Peran 1 merangkap `config/settings.py`.*

---

### Aturan Main Kerja Tim (Wajib Dipatuhi Agar Tidak Konflik)

1. **Hormati Batas Layer (*Separation of Concerns*):**
   - Jangan menaruh `input()` atau `print()` tampilan menu di dalam `services/` atau `storage/`.
   - Jangan menaruh query database atau logika bisnis (seperti cek duplikasi absen) di dalam `cli/menu.py`.
2. **Jaga "Kontrak" Nama Fungsi & Return Value:**
   - Fungsi yang sudah ada di `services/` dan `storage/` (misalnya `proses_kehadiran()` yang mengembalikan `(status, detail)` atau `get_pengguna(uid)` yang mengembalikan `dict`/`None`) adalah **jembatan penghubung antar anggota tim**.
   - Jika Anda terpaksa mengubah nama fungsi, parameter, atau bentuk *return*-nya, **wajib kabari rekan tim** yang memanggil fungsi tersebut.
3. **Jangan Ubah `cli/menu.py` Bersama-sama di Waktu yang Sama:**
   - Karena sebagian besar kode UI ada di `cli/menu.py`, pastikan hanya 1 orang yang mengeditnya dalam satu waktu (atau gunakan branch Git masing-masing sebelum digabung).
4. **Setelah Mengedit, Selalu Tes dari `main.py`:**
   - Jangan hanya mengetes file Anda sendirian — jalankan `python main.py` untuk memastikan `import` dan alur antar layer tetap tersambung tanpa error.
5. **Lindungi Data Rahasia di `.env`:**
   - File `.gitignore` sudah mengatur agar `.env` dan `db.sqlite3` tidak ikut masuk ke Git. Jadi saat nanti memakai `.env` asli untuk password admin, jangan pernah menyebarkan kredensial sensitif di kode Python secara langsung.
