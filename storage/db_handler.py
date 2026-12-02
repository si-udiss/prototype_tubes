"""
Akses data pengguna, biometrik, dan log absensi.
Pada implementasi nyata, modul ini berkomunikasi dengan database.
Saat ini menggunakan dictionary & list sebagai pengganti.
"""

# Data pengguna terdaftar: { id: { nama, nim_nip, jabatan, wajah_terdaftar } }
_data_pengguna = {
    "USR001": {
        "nama": "Budi Santoso",
        "nim_nip": "2201001",
        "jabatan": "Mahasiswa",
        "wajah_terdaftar": True,
    },
    "USR002": {
        "nama": "Siti Aminah",
        "nim_nip": "2201002",
        "jabatan": "Mahasiswa",
        "wajah_terdaftar": True,
    },
}

# Riwayat absensi: list of dict
_riwayat_absensi = [
    {"id_pengguna": "USR001", "nama": "Budi Santoso", "waktu": "2026-11-06 08:01:23", "status": "Hadir"},
    {"id_pengguna": "USR002", "nama": "Siti Aminah", "waktu": "2026-11-06 08:05:47", "status": "Hadir"},
]

# Counter ID otomatis
_id_counter = len(_data_pengguna) + 1


# ---- Operasi Pengguna ----

def get_semua_pengguna():
    """Mengembalikan seluruh data pengguna."""
    return _data_pengguna


def get_pengguna(uid):
    """Mengembalikan data satu pengguna atau None."""
    return _data_pengguna.get(uid)


def tambah_pengguna(nama, nim_nip, jabatan):
    """Menambahkan pengguna baru, mengembalikan ID yang di-generate."""
    global _id_counter
    id_baru = f"USR{_id_counter:03d}"
    _id_counter += 1
    _data_pengguna[id_baru] = {
        "nama": nama,
        "nim_nip": nim_nip,
        "jabatan": jabatan,
        "wajah_terdaftar": True,
    }
    return id_baru


def update_pengguna(uid, **fields):
    """Memperbarui field tertentu pada pengguna. Return True jika berhasil."""
    if uid not in _data_pengguna:
        return False
    for key, value in fields.items():
        if value:  # hanya update jika value tidak kosong
            _data_pengguna[uid][key] = value
    return True


def hapus_pengguna(uid):
    """Menghapus pengguna. Return True jika berhasil."""
    if uid in _data_pengguna:
        del _data_pengguna[uid]
        return True
    return False


# ---- Operasi Absensi ----

def get_riwayat_absensi():
    """Mengembalikan seluruh riwayat absensi."""
    return _riwayat_absensi


def tambah_absensi(id_pengguna, nama, waktu, status="Hadir"):
    """Menambahkan record absensi baru."""
    record = {
        "id_pengguna": id_pengguna,
        "nama": nama,
        "waktu": waktu,
        "status": status,
    }
    _riwayat_absensi.append(record)
    return record
