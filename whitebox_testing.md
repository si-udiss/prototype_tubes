# White-Box Testing — Facial Absenta

Dokumen ini menyajikan perancangan dan hasil **White-Box Testing** untuk seluruh modul inti **Facial Absenta** dengan mengikuti metode pada panduan PDF referensi (*Basis Path Testing*):

1. **Penomoran Node pada Kode Sumber** — memetakan setiap blok sekuensial, kondisi percabangan (`if` / `elif` / `except`), dan perulangan (`while` / `for`) menjadi node bernomor `1, 2, 3, ...`.
2. **Diagram Alur Logika (*Control Flow Graph*)** — memodelkan aliran kendali dari `Start` hingga `Exit` menggunakan simbol proses dan keputusan (`T` / `F`) serta sisi kembali (*loop back-edge*).
3. **Perhitungan Kompleksitas Siklomatis ($V(G)$)** — menggunakan rumus McCabe:
   $$V(G) = E - N + 2 = P + 1$$
   dengan $E$ = jumlah *edge*, $N$ = jumlah *node* (termasuk `Start` dan `Exit`), dan $P$ = jumlah *predicate/decision node*.
4. **Penentuan Jalur Independen (*Basis Paths*) & Pengujian** — memastikan seluruh jalur, aliran input-output, keamanan, struktur, *loop*, dan *data flow* dijalankan minimal satu kali melalui [test_whitebox.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/tests/test_whitebox.py).

---

## Ringkasan Hasil Eksekusi & Cakupan Kode (*Observed*)

Pengujian dijalankan menggunakan `pytest` dan modul standar Python `trace` dengan isolasi direktori sementara (`tmp_path`) serta *mocking* perangkat kamera OpenCV:

- **Status Pengujian (`python -m pytest tests/test_whitebox.py -v`)**: **19 passed, 0 failed** (1 `DeprecationWarning` bawaan `face_recognition_models` terkait `pkg_resources`).
- **Cakupan Baris Eksekusi (`trace`)**: **819 / 820 baris (99.9%)** di seluruh 10 berkas sumber Python.

| Berkas Modul | Baris Tereksekusi | Cakupan | Keterangan |
| :--- | :---: | :---: | :--- |
| [main.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/main.py) | 10 / 10 | 100.0% | `parse_args()` dan blok `__main__` |
| [cli/menu.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/cli/menu.py) | 268 / 268 | 100.0% | Seluruh menu, validasi input, dan penanganan error I/O |
| [cli/utils.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/cli/utils.py) | 24 / 25 | 96.0% | 1 baris tidak tereksekusi: `pass` pada `except Exception` `reconfigure` konsol |
| [config/settings.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/config/settings.py) | 36 / 36 | 100.0% | `_resolve_path()`, `_baca_int()`, `_baca_float()`, `simpan_config()` |
| [engine/face_engine.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/engine/face_engine.py) | 99 / 99 | 100.0% | Seluruh cabang loop `rekam_wajah()` & `scan_wajah()` (kamera di-mock) |
| [services/attendance_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/attendance_service.py) | 29 / 29 | 100.0% | Seluruh 6 status keluaran & logika jeda anti-duplikasi |
| [services/auth_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/auth_service.py) | 8 / 8 | 100.0% | Seluruh jalur validasi kredensial admin |
| [services/report_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/report_service.py) | 74 / 74 | 100.0% | Validasi tanggal ketat, filter, ekspor CSV/JSON/Excel (fallback & mock `openpyxl`) |
| [services/user_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/user_service.py) | 47 / 47 | 100.0% | Registrasi, pencarian/edit/hapus via ID maupun NIM/NIP |
| [storage/db_handler.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/storage/db_handler.py) | 224 / 224 | 100.0% | PBKDF2-SHA256, CSV edge cases, CRUD, biometrik, & query absensi |

---

## 1. Autentikasi Administrator — `validasi_login()`

Sumber: [auth_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/auth_service.py#L9-L18)

### 1.1 Penomoran Node pada Kode
```python
def validasi_login(username, password):
    if not username or not password:                         # (1)
        return False                                         # (2)

    admin = get_admin_by_username(username)                  # (3)
    if admin is None:                                        # (4)
        return False                                         # (5)

    return verifikasi_password(password, admin["password"])  # (6)
```

### 1.2 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1{"1: not username or not password"}
    N1 -->|T| N2["2: return False"]
    N1 -->|F| N3["3: admin = get_admin_by_username(username)"]
    N3 --> N4{"4: admin is None"}
    N4 -->|T| N5["5: return False"]
    N4 -->|F| N6["6: return verifikasi_password(...)"]
    N2 --> Exit(["Exit"])
    N5 --> Exit
    N6 --> Exit
```

### 1.3 Kompleksitas Siklomatis & Basis Path
- $N = 8$ (`Start`, `1..6`, `Exit`), $E = 9$, $P = 2$ (Node `1`, `4`)
- $V(G) = 9 - 8 + 2 = 3$ ($P + 1 = 3$)

| Path ID | Jalur Node | Skenario Uji (`test_whitebox.py`) | Hasil Diharapkan | Status |
| :---: | :--- | :--- | :--- | :---: |
| **P1** | `Start → 1(T) → 2 → Exit` | `validasi_login("", "admin123")`, `("admin", "")`, `("", "")` | `False` | PASS |
| **P2** | `Start → 1(F) → 3 → 4(T) → 5 → Exit` | `validasi_login("bukanadmin", "admin123")` | `False` | PASS |
| **P3** | `Start → 1(F) → 3 → 4(F) → 6 → Exit` | `validasi_login("admin", "admin123")` & `("admin", "salah123")` | `True` / `False` | PASS |

---

## 2. Verifikasi Keamanan Hash Password — `verifikasi_password()`

Sumber: [db_handler.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/storage/db_handler.py#L81-L93)

### 2.1 Penomoran Node pada Kode
```python
def verifikasi_password(password, stored_hash):
    if not stored_hash or "$" not in stored_hash:              # (1)
        return False                                           # (2)
    salt, expected_digest = stored_hash.split("$", 1)          # (3)
    try:
        salt_bytes = bytes.fromhex(salt)                       # (4)
    except ValueError:
        return False                                           # (5)
    actual_digest = hashlib.pbkdf2_hmac(                       # (6)
        "sha256", password.encode("utf-8"), salt_bytes, 100_000
    ).hex()
    return hmac.compare_digest(actual_digest, expected_digest)
```

### 2.2 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1{"1: not stored_hash or '$' not in stored_hash"}
    N1 -->|T| N2["2: return False"]
    N1 -->|F| N3["3: split salt dan expected_digest"]
    N3 --> N4{"4: bytes.fromhex(salt) valid?"}
    N4 -->|F: ValueError| N5["5: return False"]
    N4 -->|T| N6["6: hitung PBKDF2-SHA256 & compare_digest"]
    N2 --> Exit(["Exit"])
    N5 --> Exit
    N6 --> Exit
```

### 2.3 Kompleksitas Siklomatis & Basis Path
- $N = 8$, $E = 9$, $P = 2$ (Node `1`, `4`) → $V(G) = 3$

| Path ID | Jalur Node | Skenario Uji | Hasil Diharapkan | Status |
| :---: | :--- | :--- | :--- | :---: |
| **P1** | `Start → 1(T) → 2 → Exit` | `stored_hash = ""` atau `"tanpadollar"` | `False` | PASS |
| **P2** | `Start → 1(F) → 3 → 4(F) → 5 → Exit` | `stored_hash = "zzzz$deadbeef"` (*invalid hex*) | `False` | PASS |
| **P3** | `Start → 1(F) → 3 → 4(T) → 6 → Exit` | Hash PBKDF2 valid dengan password cocok & salah | `True` / `False` | PASS |

---

## 3. Pencarian Pengguna via ID atau NIM/NIP — `get_pengguna_by_id_atau_nim()`

Sumber: [db_handler.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/storage/db_handler.py#L218-L232)

### 3.1 Penomoran Node pada Kode
```python
def get_pengguna_by_id_atau_nim(id_atau_nim):
    kunci = (id_atau_nim or "").strip()                        # (1)
    if not kunci:                                              # (2)
        return None                                            # (3)

    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)    # (4)
    cocok = df_pengguna[df_pengguna["id_pengguna"] == kunci]
    if cocok.empty:                                            # (5)
        cocok = df_pengguna[df_pengguna["nim_nip"] == kunci]   # (6)
    if cocok.empty:                                            # (7)
        return None                                            # (8)

    df_biometrik = _baca_csv("biometrik.csv", KOLOM_BIOMETRIK) # (9)
    return _format_pengguna_row(cocok.iloc[0], df_biometrik)
```

### 3.2 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1["1: kunci = strip(id_atau_nim)"]
    N1 --> N2{"2: not kunci"}
    N2 -->|T| N3["3: return None"]
    N2 -->|F| N4["4: baca pengguna.csv & cek id_pengguna"]
    N4 --> N5{"5: cocok.empty"}
    N5 -->|T| N6["6: cari berdasarkan nim_nip"]
    N5 -->|F| N7{"7: cocok.empty"}
    N6 --> N7
    N7 -->|T| N8["8: return None"]
    N7 -->|F| N9["9: baca biometrik.csv & return dict"]
    N3 --> Exit(["Exit"])
    N8 --> Exit
    N9 --> Exit
```

### 3.3 Kompleksitas Siklomatis & Basis Path
- $N = 11$, $E = 13$, $P = 3$ (Node `2`, `5`, `7`) → $V(G) = 13 - 11 + 2 = 4$

| Path ID | Jalur Node | Skenario Uji | Hasil Diharapkan | Status |
| :---: | :--- | :--- | :--- | :---: |
| **P1** | `Start → 1 → 2(T) → 3 → Exit` | `""` atau `"   "` | `None` | PASS |
| **P2** | `Start → 1 → 2(F) → 4 → 5(F) → 7(F) → 9 → Exit` | `"USR001"` (cocok `id_pengguna`) | Dict `USR001` | PASS |
| **P3** | `Start → 1 → 2(F) → 4 → 5(T) → 6 → 7(F) → 9 → Exit` | `" 2201001 "` (cocok `nim_nip`) | Dict `USR001` | PASS |
| **P4** | `Start → 1 → 2(F) → 4 → 5(T) → 6 → 7(T) → 8 → Exit` | `"USR999"` (tidak ada di ID maupun NIM) | `None` | PASS |

---

## 4. Pendaftaran Pengguna Baru — `daftar_pengguna_baru()`

Sumber: [user_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/user_service.py#L16-L39)

### 4.1 Penomoran Node pada Kode
```python
def daftar_pengguna_baru(nim_nip, nama, role):
    nim_nip = (nim_nip or "").strip()                          # (1)
    nama = (nama or "").strip()
    role = (role or "").strip()

    if not nim_nip or not nama or not role:                    # (2)
        return False, "Semua field harus diisi!"               # (3)

    if role.lower() == "administrator":                        # (4)
        return False, "Role 'Administrator' ..."               # (5)

    if get_pengguna_by_nim(nim_nip) is not None:               # (6)
        return False, f"NIM/NIP '{nim_nip}' sudah terdaftar!"  # (7)

    ok, hasil_rekam = rekam_wajah()                            # (8)
    if not ok:                                                 # (9)
        return False, hasil_rekam                              # (10)

    id_baru = tambah_pengguna(nama, nim_nip, role, hasil_rekam)# (11)
    return True, id_baru
```

### 4.2 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1["1: strip nim_nip, nama, role"]
    N1 --> N2{"2: not nim_nip or not nama or not role"}
    N2 -->|T| N3["3: return False, field kosong"]
    N2 -->|F| N4{"4: role.lower() == 'administrator'"}
    N4 -->|T| N5["5: return False, role dilarang"]
    N4 -->|F| N6{"6: NIM/NIP sudah terdaftar?"}
    N6 -->|T| N7["7: return False, duplikat NIM/NIP"]
    N6 -->|F| N8["8: ok, hasil_rekam = rekam_wajah()"]
    N8 --> N9{"9: not ok"}
    N9 -->|T| N10["10: return False, hasil_rekam"]
    N9 -->|F| N11["11: tambah_pengguna & return True, id_baru"]
    N3 --> Exit(["Exit"])
    N5 --> Exit
    N7 --> Exit
    N10 --> Exit
    N11 --> Exit
```

### 4.3 Kompleksitas Siklomatis & Basis Path
- $N = 13$, $E = 16$, $P = 4$ (Node `2`, `4`, `6`, `9`) → $V(G) = 16 - 13 + 2 = 5$

| Path ID | Jalur Node | Skenario Uji | Hasil Diharapkan | Status |
| :---: | :--- | :--- | :--- | :---: |
| **P1** | `Start → 1 → 2(T) → 3 → Exit` | `nim_nip = " "` | `(False, "Semua field harus diisi!")` | PASS |
| **P2** | `Start → 1 → 2(F) → 4(T) → 5 → Exit` | `role = "Administrator"` | `(False, "Role 'Administrator' ...")` | PASS |
| **P3** | `Start → 1 → 2(F) → 4(F) → 6(T) → 7 → Exit` | NIM `2201001` sudah terdaftar | `(False, "NIM/NIP ... sudah terdaftar!")` | PASS |
| **P4** | `Start → 1 → 2(F) → 4(F) → 6(F) → 8 → 9(T) → 10 → Exit` | `rekam_wajah()` dibatalkan / gagal | `(False, pesan_error)` | PASS |
| **P5** | `Start → 1 → 2(F) → 4(F) → 6(F) → 8 → 9(F) → 11 → Exit` | Data valid & embedding 128-d berhasil | `(True, "USR001")` | PASS |

---

## 5. Edit Data Pengguna — `edit_data_pengguna()`

Sumber: [user_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/user_service.py#L53-L78)

### 5.1 Penomoran Node pada Kode
```python
def edit_data_pengguna(id_atau_nim, nama=None, nim_nip=None, role=None):
    pengguna = lihat_pengguna(id_atau_nim)                     # (1)
    if pengguna is None:                                       # (2)
        return False, f"Pengguna ... tidak ditemukan."         # (3)

    target_uid = pengguna["id_pengguna"]                       # (4)
    nama = nama.strip() if isinstance(nama, str) else nama
    nim_nip = nim_nip.strip() if isinstance(nim_nip, str) else nim_nip
    role = role.strip() if isinstance(role, str) else role

    if role and role.lower() == "administrator":               # (5)
        return False, "Role 'Administrator' ..."               # (6)

    if nim_nip and nim_nip != pengguna["nim_nip"]:             # (7)
        duplikat = get_pengguna_by_nim(nim_nip)                # (8)
        if duplikat is not None:                               # (9)
            return False, f"NIM/NIP '{nim_nip}' sudah digunakan"# (10)

    berhasil = update_pengguna(target_uid, ...)                # (11)
    if not berhasil:                                           # (12)
        return False, f"Gagal memperbarui data '{target_uid}'."# (13)
    return True, f"Data pengguna '{target_uid}' berhasil diperbarui." # (14)
```

### 5.2 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1["1: pengguna = lihat_pengguna(id_atau_nim)"]
    N1 --> N2{"2: pengguna is None"}
    N2 -->|T| N3["3: return False, tidak ditemukan"]
    N2 -->|F| N4["4: target_uid & strip input baru"]
    N4 --> N5{"5: role == 'administrator'"}
    N5 -->|T| N6["6: return False, role dilarang"]
    N5 -->|F| N7{"7: nim_nip baru != nim_nip lama"}
    N7 -->|T| N8["8: duplikat = get_pengguna_by_nim(nim_nip)"]
    N8 --> N9{"9: duplikat is not None"}
    N9 -->|T| N10["10: return False, NIM/NIP terpakai"]
    N9 -->|F| N11["11: berhasil = update_pengguna(...)"]
    N7 -->|F| N11
    N11 --> N12{"12: not berhasil"}
    N12 -->|T| N13["13: return False, gagal DB"]
    N12 -->|F| N14["14: return True, berhasil diperbarui"]
    N3 --> Exit(["Exit"])
    N6 --> Exit
    N10 --> Exit
    N13 --> Exit
    N14 --> Exit
```

### 5.3 Kompleksitas Siklomatis & Basis Path
- $N = 16$, $E = 20$, $P = 5$ (Node `2`, `5`, `7`, `9`, `12`) → $V(G) = 20 - 16 + 2 = 6$

| Path ID | Jalur Node | Skenario Uji | Hasil Diharapkan | Status |
| :---: | :--- | :--- | :--- | :---: |
| **P1** | `Start → 1 → 2(T) → 3 → Exit` | ID/NIM `"USR999"` atau `"ADM001"` | `(False, ... tidak ditemukan)` | PASS |
| **P2** | `Start → 1 → 2(F) → 4 → 5(T) → 6 → Exit` | Ubah role ke `"administrator"` | `(False, Role Administrator ...)` | PASS |
| **P3** | `Start → 1 → 2(F) → 4 → 5(F) → 7(T) → 8 → 9(T) → 10 → Exit` | Ubah NIM ke NIM milik `USR002` | `(False, ... digunakan USR002)` | PASS |
| **P4** | `Start → 1 → 2(F) → 4 → 5(F) → 7(T) → 8 → 9(F) → 11 → 12(F) → 14 → Exit` | Ubah ke NIM baru unik (`2201010`) | `(True, ... berhasil diperbarui)` | PASS |
| **P5** | `Start → 1 → 2(F) → 4 → 5(F) → 7(F) → 11 → 12(F) → 14 → Exit` | Edit parsial tanpa ubah NIM | `(True, ... berhasil diperbarui)` | PASS |
| **P6** | `Start → ... → 11 → 12(T) → 13 → Exit` | `update_pengguna()` return `False` | `(False, Gagal memperbarui ...)` | PASS |

---

## 6. Alur Presensi & Anti-Duplikasi — `proses_kehadiran()`

Sumber: [attendance_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/attendance_service.py#L18-L75)

### 6.1 Penomoran Node pada Kode
```python
def proses_kehadiran():
    daftar_biometrik = get_semua_biometrik()                   # (1)
    status_scan, nilai = scan_wajah(daftar_biometrik)

    if status_scan == "batal":                                 # (2)
        return "batal", nilai or "Pemindaian wajah dibatalkan."# (3)

    if status_scan == "error_kamera":                          # (4)
        return "error_kamera", nilai                           # (5)

    waktu_sekarang = datetime.now()                            # (6)
    waktu_str = waktu_sekarang.strftime("%Y-%m-%d %H:%M:%S")

    if status_scan == "unknown":                               # (7)
        path_log = catat_log_unknown(waktu_str)                # (8)
        return "unknown", ...

    pengguna = get_pengguna(nilai)                             # (9)
    if pengguna is None or pengguna["role"] == "Administrator":# (10)
        return "tidak_ditemukan", nilai                        # (11)

    delay_menit = config["anti_duplicate_delay_menit"]         # (12)
    terakhir_str = get_absensi_terakhir(nilai)
    if terakhir_str and delay_menit > 0:                       # (13)
        terakhir_dt = datetime.strptime(...)                   # (14)
        selisih_menit = (waktu_sekarang - terakhir_dt).total_seconds() / 60
        if selisih_menit < delay_menit:                        # (15)
            sisa_menit = max(1, int(round(delay_menit - selisih_menit))) # (16)
            return "duplikat", ...

    tambah_absensi(nilai, timestamp_dt=waktu_sekarang, status="Hadir")   # (17)
    return "berhasil", ...
```

### 6.2 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1["1: ambil biometrik & scan_wajah()"]
    N1 --> N2{"2: status_scan == 'batal'"}
    N2 -->|T| N3["3: return 'batal'"]
    N2 -->|F| N4{"4: status_scan == 'error_kamera'"}
    N4 -->|T| N5["5: return 'error_kamera'"]
    N4 -->|F| N6["6: ambil timestamp sekarang"]
    N6 --> N7{"7: status_scan == 'unknown'"}
    N7 -->|T| N8["8: catat_log_unknown & return 'unknown'"]
    N7 -->|F| N9["9: pengguna = get_pengguna(nilai)"]
    N9 --> N10{"10: None atau Administrator"}
    N10 -->|T| N11["11: return 'tidak_ditemukan'"]
    N10 -->|F| N12["12: ambil delay_menit & absensi terakhir"]
    N12 --> N13{"13: terakhir_str & delay_menit > 0"}
    N13 -->|T| N14["14: hitung selisih_menit"]
    N14 --> N15{"15: selisih_menit < delay_menit"}
    N15 -->|T| N16["16: return 'duplikat'"]
    N15 -->|F| N17["17: tambah_absensi & return 'berhasil'"]
    N13 -->|F| N17
    N3 --> Exit(["Exit"])
    N5 --> Exit
    N8 --> Exit
    N11 --> Exit
    N16 --> Exit
    N17 --> Exit
```

### 6.3 Kompleksitas Siklomatis & Basis Path
- $N = 19$, $E = 24$, $P = 6$ (Node `2`, `4`, `7`, `10`, `13`, `15`) → $V(G) = 24 - 19 + 2 = 7$

| Path ID | Jalur Node | Skenario Uji | Hasil Diharapkan | Status |
| :---: | :--- | :--- | :--- | :---: |
| **P1** | `Start → 1 → 2(T) → 3 → Exit` | `scan_wajah` → `("batal", None)` | `"batal"` | PASS |
| **P2** | `Start → 1 → 2(F) → 4(T) → 5 → Exit` | `scan_wajah` → `("error_kamera", ...)` | `"error_kamera"` | PASS |
| **P3** | `Start → 1 → 2(F) → 4(F) → 6 → 7(T) → 8 → Exit` | `scan_wajah` → `("unknown", None)` | `"unknown"` + log ditulis | PASS |
| **P4** | `Start → ... → 7(F) → 9 → 10(T) → 11 → Exit` | ID `"ADM001"` / tidak ada | `"tidak_ditemukan"` | PASS |
| **P5** | `Start → ... → 10(F) → 12 → 13(F) → 17 → Exit` | Absen pertama / `delay == 0` | `"berhasil"` | PASS |
| **P6** | `Start → ... → 13(T) → 14 → 15(T) → 16 → Exit` | Absen ulang < 30 menit | `"duplikat"` | PASS |
| **P7** | `Start → ... → 13(T) → 14 → 15(F) → 17 → Exit` | Absen ulang >= 31 menit | `"berhasil"` | PASS |

---

## 7. Engine Perekaman Wajah — `rekam_wajah()`

Sumber: [face_engine.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/engine/face_engine.py#L15-L85)

### 7.1 Penomoran Node pada Kode
```python
def rekam_wajah():
    cap = None                                                 # (1)
    try:
        cap = cv2.VideoCapture(config["camera_index"])
        if not cap.isOpened():                                 # (2)
            return False, ...                                  # (3)
        pesan_status = "Hadapkan wajah ..."                    # (4)
        while True:
            ret, frame = cap.read()                            # (5) (+ cek exception try)
            if not ret or frame is None:                       # (6)
                return False, "Gagal membaca frame..."         # (7)
            # resize, face_locations, gambar kotak, imshow     # (8)
            if tombol in (ord("q"), ord("Q"), 27):             # (9)
                return False, "Perekaman wajah dibatalkan."    # (10)
            if tombol == 32:                                   # (11)
                rgb_full = ...; lokasi_full = ...              # (12)
                if len(lokasi_full) == 0:                      # (13)
                    pesan_status = "Wajah tidak terdeteksi!"   # (14)
                elif len(lokasi_full) > 1:                     # (15)
                    pesan_status = "Terdeteksi >1 wajah!"      # (16)
                else:
                    encodings = face_recognition.face_encodings(...) # (17)
                    if encodings:                              # (18)
                        return True, encodings[0].tolist()     # (19)
                    pesan_status = "Gagal mengekstrak..."      # (20)
            # akhir iterasi loop                               # (21)
    except Exception as e:
        return False, f"Terjadi error pada kamera: {e}"        # (22)
    finally:
        # cap.release() & cv2.destroyAllWindows()              # (23)
```

### 7.2 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1["1: cap = VideoCapture"]
    N1 --> N2{"2: not cap.isOpened()"}
    N2 -->|T| N3["3: return False, tidak dapat dibuka"]
    N2 -->|F| N4["4: inisialisasi pesan_status"]
    N4 --> N5{"5: cap.read() / blok try"}
    N5 -->|Exception| N22["22: except -> return False, error"]
    N5 -->|Normal| N6{"6: not ret or frame is None"}
    N6 -->|T| N7["7: return False, gagal baca frame"]
    N6 -->|F| N8["8: preview bounding box & imshow"]
    N8 --> N9{"9: tombol Q / ESC"}
    N9 -->|T| N10["10: return False, dibatalkan"]
    N9 -->|F| N11{"11: tombol == SPASI"}
    N11 -->|F| N21["21: lanjut iterasi loop"]
    N11 -->|T| N12["12: deteksi wajah frame penuh"]
    N12 --> N13{"13: len(lokasi_full) == 0"}
    N13 -->|T| N14["14: status wajah tidak terdeteksi"]
    N13 -->|F| N15{"15: len(lokasi_full) > 1"}
    N15 -->|T| N16["16: status >1 wajah"]
    N15 -->|F| N17["17: face_encodings()"]
    N17 --> N18{"18: if encodings"}
    N18 -->|T| N19["19: return True, embedding 128-d"]
    N18 -->|F| N20["20: status gagal ekstrak"]
    N14 --> N21
    N16 --> N21
    N20 --> N21
    N21 --> N5
    N3 --> N23["23: finally release & destroyAllWindows"]
    N7 --> N23
    N10 --> N23
    N19 --> N23
    N22 --> N23
    N23 --> Exit(["Exit"])
```

### 7.3 Kompleksitas Siklomatis & Basis Path
- $N = 25$, $E = 32$, $P = 8$ (Node `2`, `5`, `6`, `9`, `11`, `13`, `15`, `18`) → $V(G) = 32 - 25 + 2 = 9$

| Path ID | Jalur Utama yang Ditempuh | Skenario Uji (`test_rekam_wajah_semua_jalur`) | Status |
| :---: | :--- | :--- | :---: |
| **P1** | `Start → 1 → 2(T) → 3 → 23 → Exit` | `cap.isOpened() == False` | PASS |
| **P2** | `Start → 1 → 2(F) → 4 → 5(N) → 6(T) → 7 → 23 → Exit` | `cap.read() == (False, None)` | PASS |
| **P3** | `Start → 1 → 2(F) → 4 → 5(Exc) → 22 → 23 → Exit` | `RuntimeError` saat baca frame & `destroyAllWindows` error | PASS |
| **P4** | `... → 9(T) → 10 → 23 → Exit` | Menekan tombol `'q'` | PASS |
| **P5** | `... → 9(F) → 11(F) → 21 → 5 ...` | Tombol `'a'` (bukan SPASI/Q), ulang loop | PASS |
| **P6** | `... → 11(T) → 12 → 13(T) → 14 → 21 → 5 ...` | SPASI saat 0 wajah terdeteksi | PASS |
| **P7** | `... → 13(F) → 15(T) → 16 → 21 → 5 ...` | SPASI saat 2 wajah terdeteksi | PASS |
| **P8** | `... → 15(F) → 17 → 18(F) → 20 → 21 → 5 ...` | SPASI saat 1 wajah, `face_encodings` kosong | PASS |
| **P9** | `... → 15(F) → 17 → 18(T) → 19 → 23 → Exit` | SPASI saat 1 wajah valid, menghasilkan vektor 128-d | PASS |

---

## 8. Engine Pemindaian Wajah Real-Time — `scan_wajah()`

Sumber: [face_engine.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/engine/face_engine.py#L88-L203)

### 8.1 Penomoran Node pada Kode
```python
def scan_wajah(daftar_biometrik):
    # (1) ekstrak known_ids, known_names, known_nim, known_encodings, cap = VideoCapture
    if not cap.isOpened():                                     # (2)
        return "error_kamera", ...                             # (3)
    unknown_frames = 0; mulai = time.time(); batas_detik = 30  # (4)
    while True:
        if time.time() - mulai > batas_detik:                  # (5)
            return "batal", "Waktu pemindaian habis..."        # (6)
        ret, frame = cap.read()                                # (7) (+ cek exception try)
        if not ret or frame is None:                           # (8)
            return "error_kamera", "Koneksi kamera terputus..."# (9)
        # (10) resize, rgb_small, lokasi_wajah, putText banner
        if lokasi_wajah:                                       # (11)
            # (12) encodings, koordinat top/right/bottom/left
            if encodings and known_encodings:                  # (13)
                # (14) hitung face_distance & jarak_min
                if jarak_min <= config["threshold"]:           # (15)
                    return "terdeteksi", known_ids[idx_terbaik]# (16)
            # (17) unknown_frames += 1 & gambar kotak merah Unknown
            if unknown_frames >= 15:                           # (18)
                return "unknown", None                         # (19)
        # (20) imshow & tombol = waitKey(1)
        if tombol in (ord("q"), ord("Q"), 27):                 # (21)
            return "batal", None                               # (22)
    # except Exception -> return "error_kamera"                # (23)
    # finally -> cap.release() & destroyAllWindows()           # (24)
```

### 8.2 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1["1: siapkan known arrays & VideoCapture"]
    N1 --> N2{"2: not cap.isOpened()"}
    N2 -->|T| N3["3: return 'error_kamera'"]
    N2 -->|F| N4["4: unknown_frames = 0, mulai = time.time()"]
    N4 --> N5{"5: timeout > 30 detik"}
    N5 -->|T| N6["6: return 'batal', timeout"]
    N5 -->|F| N7{"7: cap.read() / blok try"}
    N7 -->|Exception| N23["23: except -> return 'error_kamera'"]
    N7 -->|Normal| N8{"8: not ret or frame is None"}
    N8 -->|T| N9["9: return 'error_kamera', putus"]
    N8 -->|F| N10["10: deteksi lokasi_wajah"]
    N10 --> N11{"11: if lokasi_wajah"}
    N11 -->|F| N20["20: imshow & waitKey(1)"]
    N11 -->|T| N12["12: ekstrak encodings"]
    N12 --> N13{"13: encodings & known_encodings"}
    N13 -->|F| N17["17: unknown_frames += 1"]
    N13 -->|T| N14["14: hitung jarak_min"]
    N14 --> N15{"15: jarak_min <= threshold"}
    N15 -->|T| N16["16: return 'terdeteksi', id"]
    N15 -->|F| N17
    N17 --> N18{"18: unknown_frames >= 15"}
    N18 -->|T| N19["19: return 'unknown', None"]
    N18 -->|F| N20
    N20 --> N21{"21: tombol Q / ESC"}
    N21 -->|T| N22["22: return 'batal', None"]
    N21 -->|F| N5
    N3 --> N24["24: finally release & destroyAllWindows"]
    N6 --> N24
    N9 --> N24
    N16 --> N24
    N19 --> N24
    N22 --> N24
    N23 --> N24
    N24 --> Exit(["Exit"])
```

### 8.3 Kompleksitas Siklomatis & Basis Path
- $N = 26$, $E = 34$, $P = 9$ (Node `2`, `5`, `7`, `8`, `11`, `13`, `15`, `18`, `21`) → $V(G) = 34 - 26 + 2 = 10$
- Seluruh 10 jalur independen (gagal buka kamera, *timeout* 30 detik, *exception* driver, kamera terputus, tanpa wajah lalu `ESC`, *encodings* kosong, wajah tidak cocok `< 15` frame dengan iterasi ulang ke node `5`, mencapai `unknown_frames >= 15`, wajah cocok `<= threshold`, serta tombol lanjut loop) telah diverifikasi pada `test_scan_wajah_semua_jalur()` (**PASS**).

---

## 9. Filter & Query Riwayat Absensi (*Data Flow*) — `get_riwayat_absensi()`

Sumber: [db_handler.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/storage/db_handler.py#L379-L430)

### 9.1 Diagram Alur Logika
```mermaid
flowchart TD
    Start(["Start"]) --> N1["1: baca absensi.csv & pengguna.csv"]
    N1 --> N2{"2: absensi atau pengguna kosong?"}
    N2 -->|T| N3["3: return []"]
    N2 -->|F| N4["4: merge df_absensi + df_pengguna"]
    N4 --> N5{"5: if tanggal_mulai"}
    N5 -->|T| N6["6: filter tanggal_hadir >= tanggal_mulai"]
    N5 -->|F| N7{"7: if tanggal_akhir"}
    N6 --> N7
    N7 -->|T| N8["8: filter tanggal_hadir <= tanggal_akhir"]
    N7 -->|F| N9{"9: if id_atau_nim"}
    N8 --> N9
    N9 -->|T| N10["10: filter id_pengguna atau nim_nip"]
    N9 -->|F| N11{"11: df_gabung.empty"}
    N10 --> N11
    N11 -->|T| N12["12: return []"]
    N11 -->|F| N13["13: sort timestamp_hadir desc"]
    N13 --> N14{"14: loop iterrows()"}
    N14 -->|Ada baris| N15["15: append dict absensi"]
    N15 --> N14
    N14 -->|Selesai| N16["16: return hasil"]
    N3 --> Exit(["Exit"])
    N12 --> Exit
    N16 --> Exit
```

### 9.2 Kompleksitas Siklomatis & Basis Path
- $N = 18$, $E = 23$, $P = 6$ (Node `2`, `5`, `7`, `9`, `11`, `14`) → $V(G) = 23 - 18 + 2 = 7$
- Seluruh 7 jalur filter & iterasi (*empty table*, tanpa filter, filter `tanggal_mulai`, filter `tanggal_akhir`, filter `nim_nip`, kombinasi filter hasil kosong, dan kombinasi filter cocok penuh) diverifikasi pada `test_get_riwayat_absensi_semua_jalur_filter()` (**PASS**).

---

## 10. Pengujian Modul Pendukung & Antarmuka CLI

Seluruh jalur internal pada modul lainnya juga telah diuji dan divalidasi di [test_whitebox.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/tests/test_whitebox.py):

- **[report_service.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/services/report_service.py)**: `validasi_tanggal()` (tanggal valid, format 1-digit seperti `"2026-12-2"`, dan `ValueError`), `_nama_kolom_excel()` (termasuk indeks `>= 26` seperti `"AA"`), `ekspor_csv()`, `ekspor_json()`, dan kedua cabang `ekspor_excel()` (`openpyxl` tersedia vs `ImportError` fallback `_tulis_xlsx_sederhana`).
- **[settings.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/config/settings.py)**: `_resolve_path()` (relatif vs absolut), `_baca_int()` & `_baca_float()` (`None`, string kosong, non-numerik, angka valid), serta `simpan_config()` (membuat `.env` baru vs memperbarui `.env` yang sudah ada).
- **[cli/menu.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/cli/menu.py) & [main.py](file:///c:/Users/yushi/Desktop/KULIAH/%23%20TUGAS%20BESAR/FacialAbsenta/main.py)**: `parse_args()`, blok `__main__`, seluruh 6 status pada `menu_catat_kehadiran()`, seluruh sub-menu & error handling di `menu_kelola_pengguna()` (termasuk pencarian via ID dan NIM/NIP), seluruh validasi tanggal & ekspor/OSError pada `menu_rekap_absensi()`, batas nilai pada `menu_konfigurasi_sistem()`, serta penanganan `KeyboardInterrupt` / `EOFError`.
