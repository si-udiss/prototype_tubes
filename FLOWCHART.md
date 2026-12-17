# Flowchart Aplikasi Facial Absenta (Format Mermaid — Siap Import ke draw.io)

Dokumen ini merupakan perbaikan lengkap dari `Flowchart program.pdf` agar:
1. Menggunakan **simbol flowchart standar (ISO 5807)** secara konsisten.
2. Menyelaraskan **100% alur logika dengan kode aktual** di repositori `FacialAbsenta` (termasuk `init_db()`, pencarian/edit/hapus via **ID Pengguna maupun NIM/NIP**, validasi tanggal ketat, penanganan `OSError`/`KeyboardInterrupt`, dan alur *engine* kamera OpenCV).
3. Melengkapi **2 diagram yang hilang** pada PDF sebelumnya (**7. Tampil/Cari Data Pengguna** yang sebelumnya salah ketik *"Pelanggan"* dan kosong, serta **9. Hapus Data Pengguna** yang kosong) plus **2 diagram *engine* kamera** (`rekam_wajah()` & `scan_wajah()`).

---

## Cara Import ke draw.io

1. Buka [app.diagrams.net](https://app.diagrams.net/) (draw.io).
2. Klik menu **Arrange → Insert → Advanced → Mermaid...** *(atau **+ → Advanced → Mermaid**)*.
3. Salin salah satu blok kode `mermaid` di bawah ini, tempelkan ke kotak dialog, lalu klik **Insert**.
4. Ulangi per bagian pada halaman (*tab*) yang berbeda di draw.io agar rapi.

---

## Legenda Simbol Flowchart (Sintaks Mermaid)

| Simbol Flowchart | Fungsi | Sintaks Mermaid |
| :--- | :--- | :--- |
| **Terminator** (Kapsul/Oval) | Awal (`Mulai`), akhir (`Selesai`), kembali, atau `Return` fungsi | `id(["Teks"])` |
| **Process** (Persegi Panjang) | Pemrosesan internal, perhitungan, atau operasi data | `id["Teks"]` |
| **Subroutine / Predefined Process** (Garis Ganda) | Pemanggilan fungsi/modul lain yang memiliki alur tersendiri | `id[["Teks"]]` |
| **Input / Output** (Jajaran Genjang) | Masukan keyboard (`input()`) atau tampilan layar (`print()`) | `id[/"Teks"/]` |
| **Decision** (Belah Ketupat) | Percabangan kondisi (`if`/`elif`/`else`) atau kondisi *loop* | `id{"Teks"}` |
| **Data / Database** (Silinder) | Pembacaan atau penyimpanan berkas lokal (`.csv`, `.env`, `.log`) | `id[("Teks")]` |

---

## Ringkasan Perbaikan dari `Flowchart program.pdf`

- **Simbol standar**: Memisahkan `Input/Output` (`[/.../]`), `Process` (`[...]`), `Subroutine` (`[[...]]`), `Decision` (`{...}`), dan `Terminator` (`([...])`) yang sebelumnya hampir seluruhnya memakai kotak tumpul seragam.
- **Bagian 1 (Menu Utama)**: Menambahkan `init_db()`, cabang `Pilihan tidak valid`, dan penanganan `KeyboardInterrupt / EOFError`.
- **Bagian 2 & 3 (Presensi)**: Menambahkan tampilan konfigurasi aktif, jalur `terakhir_str and delay_menit > 0`, serta penyatuan akhir ke `tekan_enter()`.
- **Bagian 4 (Autentikasi)**: Melengkapi validasi format hash `$` dan *hex salt* `PBKDF2-SHA256` di `verifikasi_password()`.
- **Bagian 5 & 6 (Kelola & Daftar Pengguna)**: Menambahkan cabang `Pilihan tidak valid`, penolakan `Role = Administrator`, serta urutan pengecekan duplikat NIM/NIP sebelum membuka kamera.
- **Bagian 7 (Tampil / Cari Pengguna)**: Memperbaiki judul dari *"Pelanggan"* menjadi *"Pengguna"* dan membuat diagram alur lengkap (pencarian opsional via **ID Pengguna atau NIM/NIP**).
- **Bagian 8 (Edit Pengguna)**: Mendukung input **ID Pengguna atau NIM/NIP**, menampilkan data lama, serta menambahkan pesan hasil pembaruan + `tekan_enter()`.
- **Bagian 9 (Hapus Pengguna)**: Membuat diagram alur lengkap yang sebelumnya kosong (pencarian via **ID Pengguna atau NIM/NIP**, konfirmasi `y/n`, dan *cascade delete* 3 CSV).
- **Bagian 10 (Rekap & Ekspor)**: Memisahkan validasi `Tanggal Mulai`, `Tanggal Akhir`, dan urutan tanggal, serta menambahkan cabang `OSError` dan fallback `openpyxl`/XML pada ekspor Excel.
- **Bagian 11 (Konfigurasi Sistem)**: Menambahkan cabang `Pilihan tidak valid` serta aturan validasi tipe & rentang untuk Kamera (`int >= 0`), Threshold (`0.0 - 1.0`), dan Delay (`int >= 0`).
- **Bagian 12 & 13 (Engine Kamera)**: Menambahkan flowchart `rekam_wajah()` dan `scan_wajah()` dari `engine/face_engine.py`.

---

## 1. Menu Utama (`main.py` & `cli/menu.py`)

```mermaid
flowchart TD
    Start(["Mulai"]) --> P1["Jalankan python main.py"]
    P1 --> P2[["parse_args() (Baca -h / --help)"]]
    P2 --> P3[["init_db() (Siapkan CSV & seed ADM001)"]]
    P3 --> L1(["Loop menu_utama()"])
    L1 --> O1[/"Tampilkan header & menu (1-4, 0)"/]
    O1 --> I1[/"Input pilihan menu (.strip())"/]
    I1 -->|"Ctrl+C / EOF"| O5[/"Tampilkan 'TERIMA KASIH' & dihentikan"/]
    O5 --> Exit(["Selesai"])
    I1 --> D1{"Pilihan menu?"}
    D1 -->|"1"| S1[["menu_catat_kehadiran()"]]
    S1 --> L1
    D1 -->|"2, 3, atau 4"| S2[["menu_login_admin()"]]
    S2 --> D2{"Login valid?"}
    D2 -->|"Tidak"| L1
    D2 -->|"Ya"| D3{"Pilihan sub-menu?"}
    D3 -->|"2"| S3[["menu_kelola_pengguna()"]]
    D3 -->|"3"| S4[["menu_rekap_absensi()"]]
    D3 -->|"4"| S5[["menu_konfigurasi_sistem()"]]
    S3 --> L1
    S4 --> L1
    S5 --> L1
    D1 -->|"Pilihan lain"| O2[/"Tampilkan '[!] Pilihan tidak valid' + tekan_enter()"/]
    O2 --> L1
    D1 -->|"0"| O3[/"Tampilkan 'TERIMA KASIH' & aplikasi ditutup"/]
    O3 --> Exit
```

---

## 2. Alur Catat Kehadiran (`menu_catat_kehadiran()`)

```mermaid
flowchart TD
    Start(["Mulai menu_catat_kehadiran()"]) --> O1[/"Tampilkan header & konfigurasi aktif (Kamera, Threshold, Delay)"/]
    O1 --> S1[["status, detail = proses_kehadiran()"]]
    S1 --> D1{"Nilai status hasil?"}
    D1 -->|"berhasil"| O2[/"Tampilkan '[v] Kehadiran berhasil' (ID, Nama, NIM/NIP, Role, Waktu)"/]
    D1 -->|"duplikat"| O3[/"Tampilkan '[!] Masih dalam jeda anti-duplikasi (sisa menit)'"/]
    D1 -->|"unknown"| O4[/"Tampilkan '[!] Wajah tidak dikenali' & lokasi file log"/]
    D1 -->|"tidak_ditemukan"| O5[/"Tampilkan '[x] ID tidak ditemukan dalam data'"/]
    D1 -->|"error_kamera"| O6[/"Tampilkan '[x] Error kamera' & tips periksa kamera"/]
    D1 -->|"batal"| O7[/"Tampilkan '[i] Pesan pembatalan / timeout'"/]
    O2 --> I1[/"tekan_enter()"/]
    O3 --> I1
    O4 --> I1
    O5 --> I1
    O6 --> I1
    O7 --> I1
    I1 --> Exit(["Kembali ke Menu Utama"])
```

---

## 3. Proses Kehadiran (`services/attendance_service.py`)

```mermaid
flowchart TD
    Start(["Mulai proses_kehadiran()"]) --> P1["Ambil data biometrik aktif via get_semua_biometrik()"]
    P1 --> S1[["status_scan, nilai = scan_wajah(daftar_biometrik)"]]
    S1 --> D1{"status_scan == 'batal'?"}
    D1 -->|"Ya"| R1(["Return 'batal', pesan pembatalan"])
    D1 -->|"Tidak"| D2{"status_scan == 'error_kamera'?"}
    D2 -->|"Ya"| R2(["Return 'error_kamera', pesan error"])
    D2 -->|"Tidak"| P2["Catat waktu_sekarang (YYYY-MM-DD HH:MM:SS)"]
    P2 --> D3{"status_scan == 'unknown'?"}
    D3 -->|"Ya"| P3["catat_log_unknown() ke logs/unknown_attempts.log"]
    P3 --> R3(["Return 'unknown', info log"])
    D3 -->|"Tidak"| P4["pengguna = get_pengguna(nilai) dari pengguna.csv"]
    P4 --> D4{"pengguna None atau role == Administrator?"}
    D4 -->|"Ya"| R4(["Return 'tidak_ditemukan', nilai"])
    D4 -->|"Tidak"| P5["Ambil delay_menit & terakhir_str = get_absensi_terakhir(nilai)"]
    P5 --> D5{"terakhir_str ada & delay_menit > 0?"}
    D5 -->|"Ya"| P6["Hitung selisih_menit = (sekarang - terakhir) / 60"]
    P6 --> D6{"selisih_menit < delay_menit?"}
    D6 -->|"Ya"| P7["Hitung sisa_menit yang harus ditunggu"]
    P7 --> R5(["Return 'duplikat', detail nama/delay/sisa"])
    D6 -->|"Tidak"| P8["tambah_absensi(nilai, waktu_sekarang, 'Hadir') ke absensi.csv"]
    D5 -->|"Tidak"| P8
    P8 --> R6(["Return 'berhasil', detail kehadiran"])
```

---

## 4. Autentikasi & Validasi Login (`menu_login_admin()` & `validasi_login()`)

```mermaid
flowchart TD
    Start(["Mulai menu_login_admin()"]) --> O1[/"Tampilkan header LOGIN ADMINISTRATOR"/]
    O1 --> I1[/"Input Username & Password"/]
    I1 --> D1{"Username atau password kosong?"}
    D1 -->|"Ya"| O2[/"Tampilkan '[x] Username atau password salah!' + tekan_enter()"/]
    O2 --> RF(["Return False"])
    D1 -->|"Tidak"| P1["admin = get_admin_by_username(username) dari pengguna.csv"]
    P1 --> D2{"Akun admin ditemukan?"}
    D2 -->|"Tidak"| O2
    D2 -->|"Ya"| P2["verifikasi_password(): cek pemisah '$' & decode hex salt"]
    P2 --> D3{"Format hash & hex salt valid?"}
    D3 -->|"Tidak"| O2
    D3 -->|"Ya"| P3["Hitung PBKDF2-SHA256 & bandingkan via hmac.compare_digest()"]
    P3 --> D4{"Hash password cocok?"}
    D4 -->|"Tidak"| O2
    D4 -->|"Ya"| O3[/"Tampilkan '[v] Login berhasil! Selamat datang, Admin.'"/]
    O3 --> RT(["Return True"])
```

---

## 5. Sub Menu Kelola Data Pengguna (`menu_kelola_pengguna()`)

```mermaid
flowchart TD
    Start(["Mulai menu_kelola_pengguna()"]) --> L1(["Loop Sub-Menu Kelola Data Pengguna"])
    L1 --> O1[/"Tampilkan opsi (1: Daftar, 2: Tampil, 3: Edit, 4: Hapus, 0: Kembali)"/]
    O1 --> I1[/"Input pilihan (.strip())"/]
    I1 --> D1{"Pilihan sub-menu?"}
    D1 -->|"1"| S1[["_ui_daftar_pengguna()"]]
    D1 -->|"2"| S2[["_ui_tampilkan_pengguna()"]]
    D1 -->|"3"| S3[["_ui_edit_pengguna()"]]
    D1 -->|"4"| S4[["_ui_hapus_pengguna()"]]
    D1 -->|"Pilihan lain"| O2[/"Tampilkan '[!] Pilihan tidak valid.' + tekan_enter()"/]
    S1 --> L1
    S2 --> L1
    S3 --> L1
    S4 --> L1
    O2 --> L1
    D1 -->|"0"| Exit(["Kembali ke Menu Utama"])
```

---

## 6. Pendaftaran Pengguna Baru (`_ui_daftar_pengguna()` & `daftar_pengguna_baru()`)

```mermaid
flowchart TD
    Start(["Mulai Pendaftaran Pengguna Baru"]) --> O1[/"Tampilkan header PENDAFTARAN PENGGUNA BARU"/]
    O1 --> I1[/"Input NIM/NIP, Nama Lengkap, Role (.strip())"/]
    I1 --> D1{"Semua field terisi?"}
    D1 -->|"Tidak"| O2[/"Tampilkan '[x] Semua field harus diisi!'"/]
    O2 --> I2[/"tekan_enter()"/]
    D1 -->|"Ya"| D2{"role.lower() == 'administrator'?"}
    D2 -->|"Ya"| O3[/"Tampilkan '[x] Role Administrator tidak dapat digunakan'"/]
    O3 --> I2
    D2 -->|"Tidak"| O4[/"Tampilkan 'Membuka kamera untuk merekam wajah...'"/]
    O4 --> P1["Cek get_pengguna_by_nim(nim_nip) di pengguna.csv"]
    P1 --> D3{"NIM/NIP sudah terdaftar?"}
    D3 -->|"Ya"| O5[/"Tampilkan '[x] NIM/NIP sudah terdaftar!'"/]
    O5 --> I2
    D3 -->|"Tidak"| S1[["ok, hasil_rekam = rekam_wajah()"]]
    S1 --> D4{"Rekam wajah berhasil?"}
    D4 -->|"Tidak"| O6[/"Tampilkan '[x] Pesan error / batal dari engine'"/]
    O6 --> I2
    D4 -->|"Ya"| P2["tambah_pengguna(): simpan ke pengguna.csv (USRxxx) & biometrik.csv"]
    P2 --> O7[/"Tampilkan '[v] Pengguna berhasil didaftarkan!' (ID, Nama, NIM/NIP, Role)"/]
    O7 --> I2
    I2 --> Exit(["Kembali ke Sub-Menu"])
```

---

## 7. Tampil / Cari Data Pengguna (`_ui_tampilkan_pengguna()` & `lihat_pengguna()`)

```mermaid
flowchart TD
    Start(["Mulai Tampil / Cari Data Pengguna"]) --> O1[/"Tampilkan header DATA PENGGUNA TERDAFTAR"/]
    O1 --> P1["semua = lihat_semua_pengguna() (non-admin)"]
    P1 --> D1{"Data pengguna tersedia?"}
    D1 -->|"Tidak"| O2[/"Tampilkan '[!] Belum ada data pengguna.'"/]
    O2 --> I2[/"tekan_enter()"/]
    D1 -->|"Ya"| I1[/"Input kata_kunci: ID Pengguna / NIM-NIP (kosong = semua)"/]
    I1 --> D2{"kata_kunci diisi?"}
    D2 -->|"Tidak"| P2["Siapkan seluruh pengguna (daftar_tampil = semua)"]
    P2 --> O4[/"Tampilkan tabel (ID, NIM/NIP, Nama, Role, Wajah v/x)"/]
    D2 -->|"Ya"| P3["pengguna = lihat_pengguna(kata_kunci) (cek ID lalu NIM/NIP, non-admin)"]
    P3 --> D3{"pengguna ditemukan?"}
    D3 -->|"Tidak"| O3[/"Tampilkan '[x] Pengguna dengan ID atau NIM/NIP tidak ditemukan.'"/]
    O3 --> I2
    D3 -->|"Ya"| P4["Siapkan 1 data pengguna (daftar_tampil)"]
    P4 --> O4
    O4 --> I2
    I2 --> Exit(["Kembali ke Sub-Menu"])
```

---

## 8. Edit Data Pengguna (`_ui_edit_pengguna()` & `edit_data_pengguna()`)

```mermaid
flowchart TD
    Start(["Mulai Edit Data Pengguna"]) --> O1[/"Tampilkan header EDIT DATA PENGGUNA"/]
    O1 --> I1[/"Input ID Pengguna / NIM-NIP"/]
    I1 --> P1["pengguna = lihat_pengguna(kunci) (cek ID lalu NIM/NIP)"]
    P1 --> D1{"pengguna ditemukan (non-admin)?"}
    D1 -->|"Tidak"| O2[/"Tampilkan '[x] Pengguna dengan ID atau NIM/NIP tidak ditemukan.'"/]
    O2 --> I3[/"tekan_enter()"/]
    D1 -->|"Ya"| O3[/"Tampilkan data saat ini (ID, Nama, NIM/NIP, Role)"/]
    O3 --> I2[/"Input Nama, NIM/NIP, Role baru (kosong = tidak diubah)"/]
    I2 --> D2{"role_baru == 'administrator'?"}
    D2 -->|"Ya"| O4[/"Tampilkan '[x] Role Administrator tidak dapat digunakan'"/]
    O4 --> I3
    D2 -->|"Tidak"| D3{"nim_baru diisi & berbeda dari NIM lama?"}
    D3 -->|"Ya"| P2["Cek duplikat = get_pengguna_by_nim(nim_baru)"]
    P2 --> D4{"NIM/NIP baru sudah dipakai?"}
    D4 -->|"Ya"| O5[/"Tampilkan '[x] NIM/NIP sudah digunakan pengguna lain'"/]
    O5 --> I3
    D4 -->|"Tidak"| P3["update_pengguna(uid, field terisi) ke pengguna.csv"]
    D3 -->|"Tidak"| P3
    P3 --> D5{"Update berhasil?"}
    D5 -->|"Tidak"| O6[/"Tampilkan '[x] Gagal memperbarui data'"/]
    O6 --> I3
    D5 -->|"Ya"| O7[/"Tampilkan '[v] Data pengguna berhasil diperbarui.'"/]
    O7 --> I3
    I3 --> Exit(["Kembali ke Sub-Menu"])
```

---

## 9. Hapus Data Pengguna (`_ui_hapus_pengguna()` & `hapus_data_pengguna()`)

```mermaid
flowchart TD
    Start(["Mulai Hapus Data Pengguna"]) --> O1[/"Tampilkan header HAPUS DATA PENGGUNA"/]
    O1 --> I1[/"Input ID Pengguna / NIM-NIP"/]
    I1 --> P1["pengguna = lihat_pengguna(kunci) (cek ID lalu NIM/NIP)"]
    P1 --> D1{"pengguna ditemukan (non-admin)?"}
    D1 -->|"Tidak"| O2[/"Tampilkan '[x] Pengguna dengan ID atau NIM/NIP tidak ditemukan.'"/]
    O2 --> I3[/"tekan_enter()"/]
    D1 -->|"Ya"| O3[/"Tampilkan data yang akan dihapus (ID, Nama, NIM/NIP, Role)"/]
    O3 --> I2[/"Input konfirmasi penghapusan (y/n)"/]
    I2 --> D2{"konfirmasi.lower() == 'y'?"}
    D2 -->|"Tidak"| O4[/"Tampilkan '[i] Penghapusan dibatalkan.'"/]
    O4 --> I3
    D2 -->|"Ya"| P2["hapus_data_pengguna(): hapus cascade di pengguna.csv, biometrik.csv, absensi.csv"]
    P2 --> O5[/"Tampilkan '[v] Pengguna & data biometriknya berhasil dihapus.'"/]
    O5 --> I3
    I3 --> Exit(["Kembali ke Sub-Menu"])
```

---

## 10. Rekap Absensi dan Ekspor (`menu_rekap_absensi()` & `services/report_service.py`)

```mermaid
flowchart TD
    Start(["Mulai menu_rekap_absensi()"]) --> O1[/"Tampilkan header REKAP ABSENSI DAN PELAPORAN"/]
    O1 --> I1[/"Input filter: Tanggal Mulai, Tanggal Akhir, ID / NIM-NIP"/]
    I1 --> D1{"Tanggal Mulai diisi & format YYYY-MM-DD tidak valid?"}
    D1 -->|"Ya"| O2[/"Tampilkan '[x] Format Tanggal Mulai tidak valid!'"/]
    O2 --> I3[/"tekan_enter()"/]
    D1 -->|"Tidak"| D2{"Tanggal Akhir diisi & format YYYY-MM-DD tidak valid?"}
    D2 -->|"Ya"| O3[/"Tampilkan '[x] Format Tanggal Akhir tidak valid!'"/]
    O3 --> I3
    D2 -->|"Tidak"| D3{"Tanggal Mulai > Tanggal Akhir?"}
    D3 -->|"Ya"| O4[/"Tampilkan '[x] Tanggal Mulai > Tanggal Akhir!'"/]
    O4 --> I3
    D3 -->|"Tidak"| P1["filter_absensi(): merge absensi.csv + pengguna.csv & terapkan filter"]
    P1 --> D4{"Ada data hasil filter?"}
    D4 -->|"Tidak"| O5[/"Tampilkan '[!] Tidak ada data absensi yang sesuai filter.'"/]
    O5 --> I3
    D4 -->|"Ya"| O6[/"Tampilkan tabel rekap & total catatan kehadiran"/]
    O6 --> I2[/"Input pilihan ekspor (1: CSV, 2: Excel, 3: JSON, 0: Batal)"/]
    I2 --> D5{"Pilihan ekspor?"}
    D5 -->|"1"| P2["ekspor_csv(): tulis berkas .csv di exports/"]
    D5 -->|"2"| P3["ekspor_excel(): tulis berkas .xlsx (openpyxl / fallback zip XML)"]
    D5 -->|"3"| P4["ekspor_json(): tulis berkas .json di exports/"]
    D5 -->|"0 / Pilihan lain"| O7[/"Tampilkan '[i] Ekspor dibatalkan.'"/]
    O7 --> I3
    P2 --> D6{"Tulis file berhasil?"}
    P3 --> D6
    P4 --> D6
    D6 -->|"Ya"| O8[/"Tampilkan '[v] Laporan berhasil diekspor ke path'"/]
    D6 -->|"Tidak (OSError)"| O9[/"Tampilkan '[x] Gagal menulis file laporan'"/]
    O8 --> I3
    O9 --> I3
    I3 --> Exit(["Kembali ke Menu Utama"])
```

---

## 11. Konfigurasi Sistem (`menu_konfigurasi_sistem()` & `config/settings.py`)

```mermaid
flowchart TD
    Start(["Mulai menu_konfigurasi_sistem()"]) --> L1(["Loop Konfigurasi Sistem"])
    L1 --> O1[/"Tampilkan config saat ini & menu (1: Kamera, 2: Threshold, 3: Delay, 0: Kembali)"/]
    O1 --> I1[/"Input pilihan parameter (.strip())"/]
    I1 --> D1{"Pilihan parameter?"}
    D1 -->|"0"| Exit(["Kembali ke Menu Utama"])
    D1 -->|"Pilihan lain"| O2[/"Tampilkan '[!] Pilihan tidak valid.'"/]
    O2 --> I3[/"tekan_enter()"/]
    D1 -->|"1"| I2a[/"Input indeks kamera baru (int)"/]
    I2a --> D2a{"Angka int >= 0?"}
    D2a -->|"Tidak (ValueError / < 0)"| O3a[/"Tampilkan '[x] Error tipe angka / tidak boleh negatif'"/]
    O3a --> I3
    D2a -->|"Ya"| P1["Perbarui config & simpan_config() ke .env"]
    D1 -->|"2"| I2b[/"Input threshold baru (float)"/]
    I2b --> D2b{"Angka float 0.0 s.d. 1.0?"}
    D2b -->|"Tidak (ValueError / di luar 0-1)"| O3b[/"Tampilkan '[x] Error tipe desimal / rentang 0.0-1.0'"/]
    O3b --> I3
    D2b -->|"Ya"| P1
    D1 -->|"3"| I2c[/"Input delay anti-duplikasi baru (int menit)"/]
    I2c --> D2c{"Angka int >= 0?"}
    D2c -->|"Tidak (ValueError / < 0)"| O3c[/"Tampilkan '[x] Error tipe angka / tidak boleh negatif'"/]
    O3c --> I3
    D2c -->|"Ya"| P1
    P1 --> O4[/"Tampilkan '[v] Konfigurasi diubah & disimpan ke .env'"/]
    O4 --> I3
    I3 --> L1
```

---

## 12. Engine Rekam Wajah (`engine/face_engine.py:rekam_wajah()`)

```mermaid
flowchart TD
    Start(["Mulai rekam_wajah()"]) --> P1["Buka VideoCapture(camera_index)"]
    P1 --> D1{"Kamera berhasil dibuka?"}
    D1 -->|"Tidak"| P2["Siapkan pesan error kamera tidak dapat dibuka"]
    P2 --> F1["finally: release() kamera & destroyAllWindows()"]
    F1 --> RF(["Return False, pesan"])
    D1 -->|"Ya"| L1(["Loop baca frame kamera"])
    L1 --> P3["ret, frame = cap.read()"]
    P3 -->|"Exception"| P4["Siapkan pesan error pada kamera"]
    P4 --> F1
    P3 --> D2{"ret valid & frame ada?"}
    D2 -->|"Tidak"| P5["Siapkan pesan gagal membaca frame"]
    P5 --> F1
    D2 -->|"Ya"| P6["Resize 0.5x, deteksi wajah preview, gambar kotak & tampilkan imshow"]
    P6 --> I1[/"Baca tombol waitKey(1)"/]
    I1 --> D3{"Tombol Q atau ESC?"}
    D3 -->|"Ya"| P7["Siapkan pesan perekaman dibatalkan"]
    P7 --> F1
    D3 -->|"Tidak"| D4{"Tombol == SPASI?"}
    D4 -->|"Tidak"| L1
    D4 -->|"Ya"| P8["Deteksi lokasi wajah pada frame penuh"]
    P8 --> D5{"Jumlah wajah terdeteksi?"}
    D5 -->|"0"| P9["Ubah status: 'Wajah tidak terdeteksi! Coba lagi.'"]
    P9 --> L1
    D5 -->|"> 1"| P10["Ubah status: 'Terdeteksi >1 wajah! Pastikan hanya 1 orang.'"]
    P10 --> L1
    D5 -->|"1"| P11["Ekstrak encoding 128-d via face_encodings()"]
    P11 --> D6{"Encoding berhasil diekstrak?"}
    D6 -->|"Tidak"| P12["Ubah status: 'Gagal mengekstrak fitur wajah! Coba lagi.'"]
    P12 --> L1
    D6 -->|"Ya"| F2["finally: release() kamera & destroyAllWindows()"]
    F2 --> RT(["Return True, vektor_embedding_list"])
```

---

## 13. Engine Scan Wajah Real-Time (`engine/face_engine.py:scan_wajah()`)

```mermaid
flowchart TD
    Start(["Mulai scan_wajah(daftar_biometrik)"]) --> P1["Siapkan known_ids, known_names, known_nim, known_encodings & buka kamera"]
    P1 --> D1{"Kamera berhasil dibuka?"}
    D1 -->|"Tidak"| P2["Status = 'error_kamera' (tidak dapat dibuka)"]
    P2 --> F1["finally: release() kamera & destroyAllWindows()"]
    F1 --> R1(["Return status, nilai"])
    D1 -->|"Ya"| P3["Set unknown_frames = 0, mulai = time.time(), batas = 30 detik"]
    P3 --> L1(["Loop pemindaian frame"])
    L1 --> D2{"Waktu > 30 detik?"}
    D2 -->|"Ya"| P4["Status = 'batal' (timeout 30 detik)"]
    P4 --> F1
    D2 -->|"Tidak"| P5["ret, frame = cap.read()"]
    P5 -->|"Exception"| P6["Status = 'error_kamera' (error kamera)"]
    P6 --> F1
    P5 --> D3{"ret valid & frame ada?"}
    D3 -->|"Tidak"| P7["Status = 'error_kamera' (koneksi terputus)"]
    P7 --> F1
    D3 -->|"Ya"| P8["Resize 0.5x & deteksi lokasi_wajah"]
    P8 --> D4{"Wajah terdeteksi di frame?"}
    D4 -->|"Tidak"| O1[/"Tampilkan frame imshow & baca waitKey(1)"/]
    D4 -->|"Ya"| P9["Ekstrak encodings dari wajah terdeteksi"]
    P9 --> D5{"encodings & known_encodings ada?"}
    D5 -->|"Ya"| P10["Hitung face_distance() & jarak_min terbaik"]
    P10 --> D6{"jarak_min <= threshold?"}
    D6 -->|"Ya"| O2[/"Gambar kotak hijau + label (ID - Nama - NIM) & waitKey(500)"/]
    O2 --> P11["Status = 'terdeteksi', nilai = id_pengguna"]
    P11 --> F1
    D6 -->|"Tidak"| P12["unknown_frames += 1 & gambar kotak merah 'Unknown'"]
    D5 -->|"Tidak"| P12
    P12 --> D7{"unknown_frames >= 15?"}
    D7 -->|"Ya"| O3[/"Tampilkan kotak merah & waitKey(300)"/]
    O3 --> P13["Status = 'unknown', nilai = None"]
    P13 --> F1
    D7 -->|"Tidak"| O1
    O1 --> D8{"Tombol Q atau ESC?"}
    D8 -->|"Ya"| P14["Status = 'batal', nilai = None"]
    P14 --> F1
    D8 -->|"Tidak"| L1
```
