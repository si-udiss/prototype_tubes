"""
Akses database SQLite & log file untuk Facial Absenta.
Struktur tabel mengikuti ERD.md:
  - pengguna  (id_pengguna PK, nim_nip, nama, role, username, password, tanggal_daftar)
  - biometrik (id_biometrik PK, id_pengguna FK UNIQUE, vector_embedding)
  - absensi   (id_absensi PK, id_pengguna FK, tanggal_hadir, waktu_hadir, timestamp_hadir, status)
"""

import hashlib
import hmac
import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path

from config import settings


# ============================================================
# KONEKSI & INISIALISASI DATABASE
# ============================================================

def _get_koneksi():
    """Membuka koneksi SQLite dengan foreign key aktif."""
    db_path = Path(settings.DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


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
    actual_digest = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), bytes.fromhex(salt), 100_000
    ).hex()
    return hmac.compare_digest(actual_digest, expected_digest)


def init_db():
    """
    Membuat tabel pengguna, biometrik, dan absensi sesuai ERD
    serta membuat akun Administrator default jika belum ada.
    """
    with _get_koneksi() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS pengguna (
                id_pengguna    TEXT PRIMARY KEY,
                nim_nip        TEXT UNIQUE NOT NULL,
                nama           TEXT NOT NULL,
                role           TEXT NOT NULL,
                username       TEXT UNIQUE,
                password       TEXT,
                tanggal_daftar TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS biometrik (
                id_biometrik     INTEGER PRIMARY KEY AUTOINCREMENT,
                id_pengguna      TEXT UNIQUE NOT NULL,
                vector_embedding TEXT NOT NULL,
                FOREIGN KEY (id_pengguna) REFERENCES pengguna(id_pengguna) ON DELETE CASCADE
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS absensi (
                id_absensi      INTEGER PRIMARY KEY AUTOINCREMENT,
                id_pengguna     TEXT NOT NULL,
                tanggal_hadir   TEXT NOT NULL,
                waktu_hadir     TEXT NOT NULL,
                timestamp_hadir TEXT NOT NULL,
                status          TEXT NOT NULL DEFAULT 'Hadir',
                FOREIGN KEY (id_pengguna) REFERENCES pengguna(id_pengguna) ON DELETE CASCADE
            )
        """)

        # Seed akun Administrator default dari config/.env jika belum ada admin
        admin_ada = conn.execute(
            "SELECT 1 FROM pengguna WHERE role = 'Administrator' LIMIT 1"
        ).fetchone()

        if not admin_ada:
            sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                """
                INSERT INTO pengguna (id_pengguna, nim_nip, nama, role, username, password, tanggal_daftar)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "ADM001",
                    "ADMIN001",
                    "Administrator",
                    "Administrator",
                    settings.ADMIN_USERNAME,
                    hash_password(settings.ADMIN_PASSWORD),
                    sekarang,
                ),
            )


def _generate_id_pengguna(conn):
    """Menghasilkan ID unik berformat USR001, USR002, dst."""
    rows = conn.execute(
        "SELECT id_pengguna FROM pengguna WHERE id_pengguna LIKE 'USR%'"
    ).fetchall()
    max_num = 0
    for row in rows:
        angka_str = row["id_pengguna"][3:]
        if angka_str.isdigit():
            max_num = max(max_num, int(angka_str))
    return f"USR{max_num + 1:03d}"


# ============================================================
# OPERASI AUTENTIKASI & PENGGUNA
# ============================================================

def get_admin_by_username(username):
    """Mengambil data akun Administrator berdasarkan username."""
    with _get_koneksi() as conn:
        row = conn.execute(
            "SELECT * FROM pengguna WHERE username = ? AND role = 'Administrator'",
            (username,),
        ).fetchone()
        return dict(row) if row else None


def get_semua_pengguna():
    """Mengembalikan dictionary seluruh pengguna non-admin beserta status biometriknya."""
    with _get_koneksi() as conn:
        rows = conn.execute("""
            SELECT p.id_pengguna, p.nim_nip, p.nama, p.role, p.tanggal_daftar,
                   CASE WHEN b.id_biometrik IS NOT NULL THEN 1 ELSE 0 END AS wajah_terdaftar
            FROM pengguna p
            LEFT JOIN biometrik b ON p.id_pengguna = b.id_pengguna
            WHERE p.role != 'Administrator'
            ORDER BY p.id_pengguna
        """).fetchall()

    hasil = {}
    for r in rows:
        hasil[r["id_pengguna"]] = {
            "nama": r["nama"],
            "nim_nip": r["nim_nip"],
            "role": r["role"],
            "tanggal_daftar": r["tanggal_daftar"],
            "wajah_terdaftar": bool(r["wajah_terdaftar"]),
        }
    return hasil


def get_pengguna(uid):
    """Mengembalikan data satu pengguna berdasarkan id_pengguna atau None."""
    with _get_koneksi() as conn:
        row = conn.execute(
            """
            SELECT p.id_pengguna, p.nim_nip, p.nama, p.role, p.tanggal_daftar,
                   CASE WHEN b.id_biometrik IS NOT NULL THEN 1 ELSE 0 END AS wajah_terdaftar
            FROM pengguna p
            LEFT JOIN biometrik b ON p.id_pengguna = b.id_pengguna
            WHERE p.id_pengguna = ?
            """,
            (uid,),
        ).fetchone()

    if not row:
        return None
    return {
        "id_pengguna": row["id_pengguna"],
        "nama": row["nama"],
        "nim_nip": row["nim_nip"],
        "role": row["role"],
        "tanggal_daftar": row["tanggal_daftar"],
        "wajah_terdaftar": bool(row["wajah_terdaftar"]),
    }


def get_pengguna_by_nim(nim_nip):
    """Mencari pengguna berdasarkan NIM/NIP (untuk validasi duplikasi)."""
    with _get_koneksi() as conn:
        row = conn.execute(
            "SELECT id_pengguna, nim_nip, nama, role FROM pengguna WHERE nim_nip = ?",
            (nim_nip,),
        ).fetchone()
        return dict(row) if row else None


def tambah_pengguna(nama, nim_nip, role, embedding):
    """
    Menyimpan pengguna baru ke tabel pengguna dan embedding wajahnya ke tabel biometrik
    dalam satu transaksi (relasi One-to-One).
    Return: id_pengguna baru (mis. 'USR001').
    """
    sekarang = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    embedding_json = json.dumps(embedding)

    with _get_koneksi() as conn:
        id_baru = _generate_id_pengguna(conn)
        conn.execute(
            """
            INSERT INTO pengguna (id_pengguna, nim_nip, nama, role, tanggal_daftar)
            VALUES (?, ?, ?, ?, ?)
            """,
            (id_baru, nim_nip, nama, role, sekarang),
        )
        conn.execute(
            """
            INSERT INTO biometrik (id_pengguna, vector_embedding)
            VALUES (?, ?)
            """,
            (id_baru, embedding_json),
        )
    return id_baru


def update_pengguna(uid, **fields):
    """Memperbarui field tertentu (nama, nim_nip, role) pada pengguna."""
    allowed = {"nama", "nim_nip", "role"}
    updates = {k: v for k, v in fields.items() if k in allowed and v}

    with _get_koneksi() as conn:
        ada = conn.execute(
            "SELECT 1 FROM pengguna WHERE id_pengguna = ? AND role != 'Administrator'",
            (uid,),
        ).fetchone()
        if not ada:
            return False

        if not updates:
            return True

        set_clause = ", ".join(f"{col} = ?" for col in updates)
        values = list(updates.values()) + [uid]
        conn.execute(f"UPDATE pengguna SET {set_clause} WHERE id_pengguna = ?", values)
        return True


def hapus_pengguna(uid):
    """Menghapus pengguna beserta data biometrik & absensinya (ON DELETE CASCADE)."""
    with _get_koneksi() as conn:
        cur = conn.execute(
            "DELETE FROM pengguna WHERE id_pengguna = ? AND role != 'Administrator'",
            (uid,),
        )
        return cur.rowcount > 0


# ============================================================
# OPERASI BIOMETRIK
# ============================================================

def get_semua_biometrik():
    """
    Mengembalikan daftar seluruh embedding terdaftar.
    Return: list of tuple (id_pengguna, nama, vector_embedding_list)
    """
    with _get_koneksi() as conn:
        rows = conn.execute("""
            SELECT b.id_pengguna, p.nama, b.vector_embedding
            FROM biometrik b
            JOIN pengguna p ON b.id_pengguna = p.id_pengguna
            ORDER BY b.id_pengguna
        """).fetchall()

    hasil = []
    for r in rows:
        vektor = json.loads(r["vector_embedding"])
        hasil.append((r["id_pengguna"], r["nama"], vektor))
    return hasil


# ============================================================
# OPERASI ABSENSI & LOG UNKNOWN
# ============================================================

def get_riwayat_absensi(tanggal_mulai=None, tanggal_akhir=None, id_atau_nim=None):
    """
    Mengambil riwayat absensi (JOIN pengguna) dengan filter opsional:
    rentang tanggal_hadir dan/atau id_pengguna / nim_nip.
    """
    query = """
        SELECT a.id_absensi, a.id_pengguna, p.nim_nip, p.nama, p.role,
               a.tanggal_hadir, a.waktu_hadir, a.timestamp_hadir, a.status
        FROM absensi a
        JOIN pengguna p ON a.id_pengguna = p.id_pengguna
        WHERE 1=1
    """
    params = []

    if tanggal_mulai:
        query += " AND a.tanggal_hadir >= ?"
        params.append(tanggal_mulai)
    if tanggal_akhir:
        query += " AND a.tanggal_hadir <= ?"
        params.append(tanggal_akhir)
    if id_atau_nim:
        query += " AND (a.id_pengguna = ? OR p.nim_nip = ?)"
        params.extend([id_atau_nim, id_atau_nim])

    query += " ORDER BY a.timestamp_hadir DESC, a.id_absensi DESC"

    with _get_koneksi() as conn:
        rows = conn.execute(query, params).fetchall()
        return [dict(r) for r in rows]


def get_absensi_terakhir(id_pengguna):
    """Mengambil catatan absensi terakhir seorang pengguna (untuk cek anti-duplikasi)."""
    with _get_koneksi() as conn:
        row = conn.execute(
            """
            SELECT timestamp_hadir
            FROM absensi
            WHERE id_pengguna = ?
            ORDER BY timestamp_hadir DESC, id_absensi DESC
            LIMIT 1
            """,
            (id_pengguna,),
        ).fetchone()
        return row["timestamp_hadir"] if row else None


def tambah_absensi(id_pengguna, timestamp_dt=None, status="Hadir"):
    """Menyimpan record absensi baru ke tabel absensi."""
    dt = timestamp_dt or datetime.now()
    tanggal_str = dt.strftime("%Y-%m-%d")
    waktu_str = dt.strftime("%H:%M:%S")
    timestamp_str = dt.strftime("%Y-%m-%d %H:%M:%S")

    with _get_koneksi() as conn:
        cur = conn.execute(
            """
            INSERT INTO absensi (id_pengguna, tanggal_hadir, waktu_hadir, timestamp_hadir, status)
            VALUES (?, ?, ?, ?, ?)
            """,
            (id_pengguna, tanggal_str, waktu_str, timestamp_str, status),
        )
        return {
            "id_absensi": cur.lastrowid,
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
