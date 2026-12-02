"""
Logika CRUD pengguna (Create, Read, Update, Delete).
"""

from engine.face_engine import rekam_wajah
from storage.db_handler import (
    get_pengguna,
    get_pengguna_by_nim,
    get_semua_pengguna,
    hapus_pengguna,
    tambah_pengguna,
    update_pengguna,
)


def daftar_pengguna_baru(nim_nip, nama, role, sim_mode=False):
    """
    Mendaftarkan pengguna baru + merekam wajah.
    Return: (berhasil: bool, id_baru_atau_pesan_error: str)
    """
    if not nim_nip or not nama or not role:
        return False, "Semua field harus diisi!"

    if get_pengguna_by_nim(nim_nip) is not None:
        return False, f"NIM/NIP '{nim_nip}' sudah terdaftar!"

    ok, hasil_rekam = rekam_wajah(sim_mode=sim_mode)
    if not ok:
        return False, hasil_rekam

    id_baru = tambah_pengguna(nama, nim_nip, role, hasil_rekam)
    return True, id_baru


def lihat_semua_pengguna():
    """Return dictionary seluruh pengguna non-admin."""
    return get_semua_pengguna()


def lihat_pengguna(uid):
    """Return data satu pengguna atau None."""
    pengguna = get_pengguna(uid)
    if pengguna and pengguna["role"] == "Administrator":
        return None
    return pengguna


def edit_data_pengguna(uid, nama=None, nim_nip=None, role=None):
    """
    Mengupdate data pengguna.
    Return: (berhasil: bool, pesan: str)
    """
    pengguna = lihat_pengguna(uid)
    if pengguna is None:
        return False, f"ID '{uid}' tidak ditemukan."

    if nim_nip and nim_nip != pengguna["nim_nip"]:
        duplikat = get_pengguna_by_nim(nim_nip)
        if duplikat is not None:
            return False, f"NIM/NIP '{nim_nip}' sudah digunakan oleh {duplikat['id_pengguna']}."

    berhasil = update_pengguna(uid, nama=nama, nim_nip=nim_nip, role=role)
    if not berhasil:
        return False, f"Gagal memperbarui data '{uid}'."
    return True, f"Data pengguna '{uid}' berhasil diperbarui."


def hapus_data_pengguna(uid):
    """
    Menghapus pengguna beserta data biometrik & log absensinya.
    Return: True jika berhasil, False jika ID tidak ditemukan.
    """
    return hapus_pengguna(uid)
