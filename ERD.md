### Spesifikasi Database & ERD (Sistem Absensi Biometrik)

#### 1. Daftar Entitas & Atribut
* **Entitas: `pengguna`**
  * `id_pengguna` (Primary Key) — Identitas unik pengguna[cite: 1].
  * `nama` — Nama lengkap pengguna[cite: 1].
  * `role` — Peran atau hak akses pengguna[cite: 1].
  * `username` — Nama akun untuk autentikasi[cite: 1].
  * `password` — Kata sandi akun pengguna[cite: 1].

* **Entitas: `biometrik`**
  * `id_biometrik` (Primary Key) — Identitas unik data biometrik[cite: 1].
  * `vector_embedding` — Matriks/vektor fitur biometrik wajah[cite: 1].
  * *(Catatan Relasi)*: Terhubung dengan `id_pengguna` sebagai Foreign Key[cite: 1].

* **Entitas: `absensi`**
  * `id_absensi` (Primary Key) — Identitas unik log kehadiran[cite: 1].
  * `timestamp_hadir` (Composite Attribute) — Waktu pencatatan kehadiran yang terdiri dari sub-atribut[cite: 1]:
    * `waktu_hadir` — Jam/waktu spesifik kehadiran[cite: 1].
    * `Tanggal hadir` — Tanggal spesifik kehadiran[cite: 1].
  * *(Catatan Relasi)*: Terhubung dengan `id_pengguna` sebagai Foreign Key[cite: 1].

---

#### 2. Relasi & Kardinalitas
1. **`pengguna` [1] — `memiliki` — [1] `biometrik` (One-to-One)**
   * Setiap satu `pengguna` hanya memiliki tepat satu data `biometrik` (dan sebaliknya)[cite: 1].
   * Atribut pada relasi: `id_pengguna` (bertindak sebagai penghubung/Foreign Key ke tabel `biometrik`)[cite: 1].

2. **`pengguna` [1] — `melakukan` — [N] `absensi` (One-to-Many)**
   * Satu `pengguna` dapat melakukan banyak pencatatan `absensi`, sedangkan setiap catatan `absensi` hanya dimiliki oleh satu `pengguna`[cite: 1].
   * Atribut pada relasi: `id_pengguna` (bertindak sebagai penghubung/Foreign Key ke tabel `absensi`)[cite: 1].