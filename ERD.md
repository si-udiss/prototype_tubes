### Spesifikasi Database & ERD (Sistem Absensi Biometrik)

#### 1. Diagram Struktur Tabel / Class Diagram (Format DBML)
Kode DBML berikut disinkronkan dengan [`dbdiagram.txt`](dbdiagram.txt) serta kolom aktual pada [`storage/db_handler.py`](storage/db_handler.py), dan dapat langsung ditempel ke [dbdiagram.io](https://dbdiagram.io) untuk menampilkan diagram visualnya:

```dbml
// Use DBML to define your database structure
// Docs: https://dbml.dbdiagram.io/docs
// Skema Database Facial Absenta (CSV / Pandas — sinkron dengan ERD.md & storage/db_handler.py)

Table pengguna {
  id_pengguna varchar [primary key, note: 'ID unik pengguna (ADM001, USR001, dst.)']
  nim_nip varchar [unique, not null, note: 'NIM mahasiswa atau NIP dosen/staf']
  nama varchar [not null, note: 'Nama lengkap pengguna']
  role varchar [not null, note: 'Administrator | Mahasiswa | Dosen | Staf']
  username varchar [note: 'Username login (khusus Administrator)']
  password varchar [note: 'Hash password PBKDF2-SHA256 (khusus Administrator)']
  tanggal_daftar timestamp [not null, note: 'Waktu pendaftaran (YYYY-MM-DD HH:MM:SS)']
}

Table biometrik {
  id_biometrik integer [primary key, increment, note: 'ID unik auto-increment biometrik']
  id_pengguna varchar [unique, not null, note: 'Foreign Key ke pengguna.id_pengguna (One-to-One)']
  vector_embedding text [not null, note: 'Vektor fitur wajah 128 dimensi (JSON string)']
}

Table absensi {
  id_absensi integer [primary key, increment, note: 'ID unik auto-increment kehadiran']
  id_pengguna varchar [not null, note: 'Foreign Key ke pengguna.id_pengguna (One-to-Many)']
  tanggal_hadir date [not null, note: 'Tanggal kehadiran (YYYY-MM-DD)']
  waktu_hadir time [not null, note: 'Jam kehadiran (HH:MM:SS)']
  timestamp_hadir timestamp [not null, note: 'Atribut komposit waktu hadir (YYYY-MM-DD HH:MM:SS)']
  status varchar [not null, default: 'Hadir', note: 'Status kehadiran (default: Hadir)']
}

Ref pengguna_biometrik: biometrik.id_pengguna - pengguna.id_pengguna // one-to-one

Ref pengguna_absensi: absensi.id_pengguna > pengguna.id_pengguna // many-to-one (1 pengguna melakukan N absensi)

Records pengguna(id_pengguna, nim_nip, nama, role, username, password, tanggal_daftar) {
  'ADM001', 'ADMIN001', 'Administrator', 'Administrator', 'admin', '[hash_pbkdf2_sha256]', '2026-12-03 10:43:46'
  'USR001', '2201001', 'Budi Santoso', 'Mahasiswa', '', '', '2026-12-03 10:44:29'
  'USR002', '2201002', 'Siti Aminah', 'Dosen', '', '', '2026-12-03 10:45:10'
}

Records biometrik(id_biometrik, id_pengguna, vector_embedding) {
  1, 'USR001', '[0.012, -0.045, ...]'
  2, 'USR002', '[0.031, 0.088, ...]'
}

Records absensi(id_absensi, id_pengguna, tanggal_hadir, waktu_hadir, timestamp_hadir, status) {
  1, 'USR001', '2026-12-03', '08:00:15', '2026-12-03 08:00:15', 'Hadir'
  2, 'USR002', '2026-12-03', '08:05:42', '2026-12-03 08:05:42', 'Hadir'
  3, 'USR001', '2026-12-04', '07:58:10', '2026-12-04 07:58:10', 'Hadir'
}
```

---

#### 2. Daftar Entitas & Atribut
* **Entitas: `pengguna`** (`storage/data/pengguna.csv`)
  * `id_pengguna` (Primary Key) — Identitas unik pengguna (`ADM001`, `USR001`, dst.).
  * `nim_nip` (Unique) — Nomor induk mahasiswa/pegawai (`NIM`/`NIP`).
  * `nama` — Nama lengkap pengguna.
  * `role` — Peran atau hak akses pengguna (`Administrator`, `Mahasiswa`, `Dosen`, `Staf`).
  * `username` — Nama akun untuk autentikasi administrator.
  * `password` — Hash kata sandi akun administrator (`salt$pbkdf2_sha256`).
  * `tanggal_daftar` — Timestamp waktu pendaftaran pengguna.

* **Entitas: `biometrik`** (`storage/data/biometrik.csv`)
  * `id_biometrik` (Primary Key) — Identitas unik data biometrik.
  * `id_pengguna` (Foreign Key, Unique) — Penghubung ke `pengguna.id_pengguna`.
  * `vector_embedding` — Matriks/vektor fitur biometrik wajah 128 dimensi (JSON string).

* **Entitas: `absensi`** (`storage/data/absensi.csv`)
  * `id_absensi` (Primary Key) — Identitas unik log kehadiran.
  * `id_pengguna` (Foreign Key) — Penghubung ke `pengguna.id_pengguna`.
  * `timestamp_hadir` (Composite Attribute) — Waktu pencatatan kehadiran yang terdiri dari sub-atribut:
    * `tanggal_hadir` — Tanggal spesifik kehadiran (`YYYY-MM-DD`).
    * `waktu_hadir` — Jam/waktu spesifik kehadiran (`HH:MM:SS`).
  * `status` — Status kehadiran pengguna (default: `Hadir`).

---

#### 3. Relasi & Kardinalitas
1. **`pengguna` [1] — `memiliki` — [1] `biometrik` (One-to-One)**
   * Setiap satu `pengguna` hanya memiliki tepat satu data `biometrik` (kecuali akun `Administrator` yang hanya login menggunakan username & password).
   * Atribut pada relasi: `id_pengguna` (bertindak sebagai penghubung/Foreign Key unik ke tabel `biometrik`).

2. **`pengguna` [1] — `melakukan` — [N] `absensi` (One-to-Many)**
   * Satu `pengguna` dapat melakukan banyak pencatatan `absensi`, sedangkan setiap catatan `absensi` hanya dimiliki oleh satu `pengguna`.
   * Atribut pada relasi: `id_pengguna` (bertindak sebagai penghubung/Foreign Key ke tabel `absensi`).
