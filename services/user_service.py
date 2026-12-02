"""
Logika CRUD pengguna (Create, Read, Update, Delete).
"""

from storage.db_handler import (
    get_semua_pengguna,
    get_pengguna,
    tambah_pengguna,
    update_pengguna,
    hapus_pengguna,
)
from engine.face_engine import rekam_wajah


def daftar_pengguna_baru(nim_nip, nama, jabatan):
    """
    Mendaftarkan pengguna baru + merekam wajah.
    Return: (berhasil: bool, id_baru: str atau pesan error: str)
    """
    if not nim_nip or not nama or not jabatan:
        return False, "Semua field harus diisi!"

    # Simulasi rekam wajah
    rekam_wajah()

    id_baru = tambah_pengguna(nama, nim_nip, jabatan)
    return True, id_baru


def lihat_semua_pengguna():
    """Return dictionary seluruh pengguna."""
    return get_semua_pengguna()


def lihat_pengguna(uid):
    """Return data satu pengguna atau None."""
    return get_pengguna(uid)


def edit_data_pengguna(uid, nama=None, nim_nip=None, jabatan=None):
    """
    Mengupdate data pengguna.
    Return: True jika berhasil, False jika ID tidak ditemukan.
    """
    return update_pengguna(uid, nama=nama, nim_nip=nim_nip, jabatan=jabatan)


def hapus_data_pengguna(uid):
    """
    Menghapus pengguna dan data biometriknya.
    Return: True jika berhasil, False jika ID tidak ditemukan.
    """
    return hapus_pengguna(uid)
