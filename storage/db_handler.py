"""
Akses data berbasis file CSV menggunakan library pandas + log file untuk Facial Absenta.
Setiap entitas di ERD.md disimpan sebagai satu file CSV di dalam folder DATA_DIR:
  - pengguna.csv  (id_pengguna, nim_nip, nama, role, username, password, tanggal_daftar)
  - biometrik.csv (id_biometrik, id_pengguna, vector_embedding)
  - absensi.csv   (id_absensi, id_pengguna, tanggal_hadir, waktu_hadir, timestamp_hadir, status)
"""

import hashlib
import hmac
import json
import os
from datetime import datetime
from pathlib import Path

import pandas as pd

from config import settings


KOLOM_PENGGUNA = [
    "id_pengguna",
    "nim_nip",
    "nama",
    "role",
    "username",
    "password",
    "tanggal_daftar",
]
KOLOM_BIOMETRIK = ["id_biometrik", "id_pengguna", "vector_embedding"]
KOLOM_ABSENSI = [
    "id_absensi",
    "id_pengguna",
    "tanggal_hadir",
    "waktu_hadir",
    "timestamp_hadir",
    "status",
]


# ============================================================
# HELPER FILE CSV (PANDAS) & PASSWORD HASH
# ============================================================

def _path_tabel(nama_file):
    """Mengembalikan Path lengkap menuju file CSV di folder DATA_DIR."""
    return Path(settings.DATA_DIR) / nama_file


def _baca_csv(nama_file, kolom):
    """Membaca file CSV ke DataFrame pandas sebagai string agar angka/nol depan aman."""
    path = _path_tabel(nama_file)
    if not path.exists():
        return pd.DataFrame(columns=kolom)
    try:
        df = pd.read_csv(path, dtype=str, keep_default_na=False)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=kolom)
    for k in kolom:
        if k not in df.columns:
            df[k] = ""
    return df[kolom]


def _simpan_csv(df, nama_file, kolom):
    """Menyimpan DataFrame pandas ke file CSV."""
    path = _path_tabel(nama_file)
    path.parent.mkdir(parents=True, exist_ok=True)
    df[kolom].to_csv(path, index=False, encoding="utf-8")


def hash_password(password):
    """Membuat hash password menggunakan PBKDF2-SHA256 + salt acak."""
    salt = os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100_000
    ).hex()
    return f"{salt}${digest}"


def verifikasi_password(password, stored_hash):
    """Memeriksa kecocokan password plaintext dengan hash yang tersimpan."""
    if not stored_hash or "$" not in stored_hash:
        return False
    salt, expected_digest = stored_hash.split("$", 1)
    try:
        salt_bytes = bytes.fromhex(salt)
    except ValueError:
        return False
    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt_bytes, 100_000
    ).hex()
    return hmac.compare_digest(actual_digest, expected_digest)


def init_db():
    """
    Menyiapkan file pengguna.csv, biometrik.csv, dan absensi.csv sesuai ERD
    serta membuat akun Administrator default jika belum ada.
    """
    Path(settings.DATA_DIR).mkdir(parents=True, exist_ok=True)

    # Buat file CSV kosong jika belum ada
    if not _path_tabel("pengguna.csv").exists():
        _simpan_csv(pd.DataFrame(columns=KOLOM_PENGGUNA), "pengguna.csv", KOLOM_PENGGUNA)
    if not _path_tabel("biometrik.csv").exists():
        _simpan_csv(pd.DataFrame(columns=KOLOM_BIOMETRIK), "biometrik.csv", KOLOM_BIOMETRIK)
    if not _path_tabel("absensi.csv").exists():
        _simpan_csv(pd.DataFrame(columns=KOLOM_ABSENSI), "absensi.csv", KOLOM_ABSENSI)

    # Seed akun Administrator default jika belum ada admin
    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    admin_ada = not df_pengguna[df_pengguna["role"] == "Administrator"].empty

    if not admin_ada:
        sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        admin_baru = pd.DataFrame(
            [
                {
                    "id_pengguna": "ADM001",
                    "nim_nip": "ADMIN001",
                    "nama": "Administrator",
                    "role": "Administrator",
                    "username": settings.ADMIN_USERNAME,
                    "password": hash_password(settings.ADMIN_PASSWORD),
                    "tanggal_daftar": sekarang,
                }
            ]
        )
        df_pengguna = pd.concat([df_pengguna, admin_baru], ignore_index=True)
        _simpan_csv(df_pengguna, "pengguna.csv", KOLOM_PENGGUNA)


def _generate_id_pengguna(df_pengguna):
    """Menghasilkan ID unik berformat USR001, USR002, dst."""
    max_num = 0
    for uid in df_pengguna["id_pengguna"]:
        if isinstance(uid, str) and uid.startswith("USR"):
            angka_str = uid[3:]
            if angka_str.isdigit():
                max_num = max(max_num, int(angka_str))
    return f"USR{max_num + 1:03d}"


def _next_int_id(df, kolom_id):
    """Menghasilkan angka integer berikutnya (auto-increment) untuk kolom ID CSV."""
    if df.empty:
        return 1
    angka = pd.to_numeric(df[kolom_id], errors="coerce").dropna()
    return int(angka.max()) + 1 if not angka.empty else 1


# ============================================================
# OPERASI AUTENTIKASI & PENGGUNA
# ============================================================

def get_admin_by_username(username):
    """Mengambil data akun Administrator berdasarkan username."""
    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    cocok = df_pengguna[
        (df_pengguna["username"] == username)
        & (df_pengguna["role"] == "Administrator")
    ]
    if cocok.empty:
        return None
    return cocok.iloc[0].to_dict()


def get_semua_pengguna():
    """Mengembalikan dictionary seluruh pengguna non-admin beserta status biometriknya."""
    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    df_non_admin = df_pengguna[df_pengguna["role"] != "Administrator"].copy()
    if df_non_admin.empty:
        return {}

    df_biometrik = _baca_csv("biometrik.csv", KOLOM_BIOMETRIK)
    id_berwajah = set(df_biometrik["id_pengguna"].tolist())
    df_non_admin = df_non_admin.sort_values("id_pengguna")

    hasil = {}
    for _, row in df_non_admin.iterrows():
        uid = row["id_pengguna"]
        hasil[uid] = {
            "nama": row["nama"],
            "nim_nip": row["nim_nip"],
            "role": row["role"],
            "tanggal_daftar": row["tanggal_daftar"],
            "wajah_terdaftar": uid in id_berwajah,
        }
    return hasil


def _format_pengguna_row(row, df_biometrik):
    """Membentuk dictionary data pengguna beserta status biometriknya."""
    uid = row["id_pengguna"]
    wajah_ada = not df_biometrik[df_biometrik["id_pengguna"] == uid].empty
    return {
        "id_pengguna": uid,
        "nama": row["nama"],
        "nim_nip": row["nim_nip"],
        "role": row["role"],
        "tanggal_daftar": row["tanggal_daftar"],
        "wajah_terdaftar": wajah_ada,
    }


def get_pengguna(uid):
    """Mengembalikan data satu pengguna berdasarkan id_pengguna atau None."""
    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    cocok = df_pengguna[df_pengguna["id_pengguna"] == uid]
    if cocok.empty:
        return None

    df_biometrik = _baca_csv("biometrik.csv", KOLOM_BIOMETRIK)
    return _format_pengguna_row(cocok.iloc[0], df_biometrik)


def get_pengguna_by_id_atau_nim(id_atau_nim):
    """Mengembalikan data satu pengguna berdasarkan id_pengguna atau nim_nip."""
    kunci = (id_atau_nim or "").strip()
    if not kunci:
        return None

    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    cocok = df_pengguna[df_pengguna["id_pengguna"] == kunci]
    if cocok.empty:
        cocok = df_pengguna[df_pengguna["nim_nip"] == kunci]
    if cocok.empty:
        return None

    df_biometrik = _baca_csv("biometrik.csv", KOLOM_BIOMETRIK)
    return _format_pengguna_row(cocok.iloc[0], df_biometrik)


def get_pengguna_by_nim(nim_nip):
    """Mencari pengguna berdasarkan NIM/NIP (untuk validasi duplikasi)."""
    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    cocok = df_pengguna[df_pengguna["nim_nip"] == nim_nip]
    if cocok.empty:
        return None
    row = cocok.iloc[0]
    return {
        "id_pengguna": row["id_pengguna"],
        "nim_nip": row["nim_nip"],
        "nama": row["nama"],
        "role": row["role"],
    }


def tambah_pengguna(nama, nim_nip, role, embedding):
    """
    Menyimpan pengguna baru ke pengguna.csv dan embedding wajahnya ke biometrik.csv
    (relasi One-to-One).
    Return: id_pengguna baru (mis. 'USR001').
    """
    sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    embedding_json = json.dumps(embedding)

    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    df_biometrik = _baca_csv("biometrik.csv", KOLOM_BIOMETRIK)

    id_baru = _generate_id_pengguna(df_pengguna)
    baris_pengguna = pd.DataFrame(
        [
            {
                "id_pengguna": id_baru,
                "nim_nip": nim_nip,
                "nama": nama,
                "role": role,
                "username": "",
                "password": "",
                "tanggal_daftar": sekarang,
            }
        ]
    )
    df_pengguna = pd.concat([df_pengguna, baris_pengguna], ignore_index=True)

    id_bio_baru = _next_int_id(df_biometrik, "id_biometrik")
    baris_bio = pd.DataFrame(
        [
            {
                "id_biometrik": str(id_bio_baru),
                "id_pengguna": id_baru,
                "vector_embedding": embedding_json,
            }
        ]
    )
    df_biometrik = pd.concat([df_biometrik, baris_bio], ignore_index=True)

    _simpan_csv(df_pengguna, "pengguna.csv", KOLOM_PENGGUNA)
    _simpan_csv(df_biometrik, "biometrik.csv", KOLOM_BIOMETRIK)
    return id_baru


def update_pengguna(uid, **fields):
    """Memperbarui field tertentu (nama, nim_nip, role) pada pengguna.csv."""
    allowed = {"nama", "nim_nip", "role"}
    updates = {k: v for k, v in fields.items() if k in allowed and v}

    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    mask = (df_pengguna["id_pengguna"] == uid) & (df_pengguna["role"] != "Administrator")
    if not mask.any():
        return False

    if not updates:
        return True

    for col, val in updates.items():
        df_pengguna.loc[mask, col] = val

    _simpan_csv(df_pengguna, "pengguna.csv", KOLOM_PENGGUNA)
    return True


def hapus_pengguna(uid):
    """Menghapus pengguna beserta data biometrik & absensinya (cascade)."""
    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    mask_target = (df_pengguna["id_pengguna"] == uid) & (
        df_pengguna["role"] != "Administrator"
    )
    if not mask_target.any():
        return False

    df_pengguna = df_pengguna[~mask_target]
    _simpan_csv(df_pengguna, "pengguna.csv", KOLOM_PENGGUNA)

    df_biometrik = _baca_csv("biometrik.csv", KOLOM_BIOMETRIK)
    df_biometrik = df_biometrik[df_biometrik["id_pengguna"] != uid]
    _simpan_csv(df_biometrik, "biometrik.csv", KOLOM_BIOMETRIK)

    df_absensi = _baca_csv("absensi.csv", KOLOM_ABSENSI)
    df_absensi = df_absensi[df_absensi["id_pengguna"] != uid]
    _simpan_csv(df_absensi, "absensi.csv", KOLOM_ABSENSI)

    return True


# ============================================================
# OPERASI BIOMETRIK
# ============================================================

def get_semua_biometrik():
    """
    Mengembalikan daftar seluruh embedding terdaftar hasil penggabungan (merge)
    biometrik.csv dan pengguna.csv.
    Return: list of tuple (id_pengguna, nama, vector_embedding_list)
    """
    df_biometrik = _baca_csv("biometrik.csv", KOLOM_BIOMETRIK)
    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    if df_biometrik.empty or df_pengguna.empty:
        return []

    df_pengguna_aktif = df_pengguna[df_pengguna["role"] != "Administrator"]
    if df_pengguna_aktif.empty:
        return []

    df_gabung = pd.merge(
        df_biometrik,
        df_pengguna_aktif[["id_pengguna", "nama", "nim_nip"]],
        on="id_pengguna",
        how="inner",
    ).sort_values("id_pengguna")

    hasil = []
    for _, row in df_gabung.iterrows():
        try:
            vektor = json.loads(row["vector_embedding"])
        except (json.JSONDecodeError, TypeError):
            continue
        if isinstance(vektor, list) and vektor:
            hasil.append((row["id_pengguna"], row["nama"], row["nim_nip"], vektor))
    return hasil


# ============================================================
# OPERASI ABSENSI & LOG UNKNOWN
# ============================================================

def get_riwayat_absensi(tanggal_mulai=None, tanggal_akhir=None, id_atau_nim=None):
    """
    Mengambil riwayat absensi (merge absensi.csv + pengguna.csv) dengan filter opsional:
    rentang tanggal_hadir dan/atau id_pengguna / nim_nip.
    """
    df_absensi = _baca_csv("absensi.csv", KOLOM_ABSENSI)
    df_pengguna = _baca_csv("pengguna.csv", KOLOM_PENGGUNA)
    if df_absensi.empty or df_pengguna.empty:
        return []

    df_gabung = pd.merge(
        df_absensi,
        df_pengguna[["id_pengguna", "nim_nip", "nama", "role"]],
        on="id_pengguna",
        how="inner",
    )

    if tanggal_mulai:
        df_gabung = df_gabung[df_gabung["tanggal_hadir"] >= tanggal_mulai]
    if tanggal_akhir:
        df_gabung = df_gabung[df_gabung["tanggal_hadir"] <= tanggal_akhir]
    if id_atau_nim:
        df_gabung = df_gabung[
            (df_gabung["id_pengguna"] == id_atau_nim)
            | (df_gabung["nim_nip"] == id_atau_nim)
        ]

    if df_gabung.empty:
        return []

    df_gabung = df_gabung.copy()
    df_gabung["_id_num"] = pd.to_numeric(df_gabung["id_absensi"], errors="coerce").fillna(0)
    df_gabung = df_gabung.sort_values(
        by=["timestamp_hadir", "_id_num"], ascending=[False, False]
    )

    hasil = []
    for _, row in df_gabung.iterrows():
        hasil.append(
            {
                "id_absensi": int(row["_id_num"]),
                "id_pengguna": row["id_pengguna"],
                "nim_nip": row["nim_nip"],
                "nama": row["nama"],
                "role": row["role"],
                "tanggal_hadir": row["tanggal_hadir"],
                "waktu_hadir": row["waktu_hadir"],
                "timestamp_hadir": row["timestamp_hadir"],
                "status": row["status"],
            }
        )
    return hasil


def get_absensi_terakhir(id_pengguna):
    """Mengambil timestamp absensi terakhir seorang pengguna (untuk cek anti-duplikasi)."""
    df_absensi = _baca_csv("absensi.csv", KOLOM_ABSENSI)
    cocok = df_absensi[df_absensi["id_pengguna"] == id_pengguna]
    if cocok.empty:
        return None

    cocok = cocok.copy()
    cocok["_id_num"] = pd.to_numeric(cocok["id_absensi"], errors="coerce").fillna(0)
    terakhir = cocok.sort_values(
        by=["timestamp_hadir", "_id_num"], ascending=[False, False]
    ).iloc[0]
    return terakhir["timestamp_hadir"]


def tambah_absensi(id_pengguna, timestamp_dt=None, status="Hadir"):
    """Menyimpan record absensi baru ke file absensi.csv."""
    dt = timestamp_dt or datetime.now()
    tanggal_str = dt.strftime("%Y-%m-%d")
    waktu_str = dt.strftime("%H:%M:%S")
    timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")

    df_absensi = _baca_csv("absensi.csv", KOLOM_ABSENSI)
    id_baru = _next_int_id(df_absensi, "id_absensi")

    baris_baru = pd.DataFrame(
        [
            {
                "id_absensi": str(id_baru),
                "id_pengguna": id_pengguna,
                "tanggal_hadir": tanggal_str,
                "waktu_hadir": waktu_str,
                "timestamp_hadir": timestamp_str,
                "status": status,
            }
        ]
    )
    df_absensi = pd.concat([df_absensi, baris_baru], ignore_index=True)
    _simpan_csv(df_absensi, "absensi.csv", KOLOM_ABSENSI)

    return {
        "id_absensi": id_baru,
        "id_pengguna": id_pengguna,
        "tanggal_hadir": tanggal_str,
        "waktu_hadir": waktu_str,
        "timestamp_hadir": timestamp_str,
        "status": status,
    }


def catat_log_unknown(waktu_str, keterangan="Wajah tidak dikenal terdeteksi"):
    """Mencatat percobaan akses wajah tidak dikenal ke file log tersendiri."""
    log_path = Path(settings.UNKNOWN_LOG_PATH)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    baris_log = f"[{waktu_str}] UNKNOWN - {keterangan}\n"
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(baris_log)
    return str(log_path)
