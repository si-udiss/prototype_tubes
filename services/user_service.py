"""
Logika CRUD pengguna (Create, Read, Update, Delete).
"""

from engine.face_engine import rekam_wajah
from storage.db_handler import (
    get_pengguna_by_id_atau_nim,
    get_pengguna_by_nim,
    get_semua_pengguna,
    hapus_pengguna,
    tambah_pengguna,
    update_pengguna,
)


def daftar_pengguna_baru(nim_nip, nama, role):
    """
    Mendaftarkan pengguna baru + merekam wajah.
    Return: (berhasil: bool, id_baru_atau_pesan_error: str)
    """
    nim_nip = (nim_nip or "").strip()
    nama = (nama or "").strip()
    role = (role or "").strip()

    if not nim_nip or not nama or not role:
        return False, "Semua field harus diisi!"

    if role.lower() == "administrator":
        return False, "Role 'Administrator' tidak dapat digunakan untuk pengguna absensi."

    if get_pengguna_by_nim(nim_nip) is not None:
        return False, f"NIM/NIP '{nim_nip}' sudah terdaftar!"

    ok, hasil_rekam = rekam_wajah()
    if not ok:
        return False, hasil_rekam

    id_baru = tambah_pengguna(nama, nim_nip, role, hasil_rekam)
    return True, id_baru

def lihat_semua_pengguna():
    """Return dictionary seluruh pengguna non-admin."""
    return get_semua_pengguna()

def lihat_pengguna(id_atau_nim):
    """Mencari dan mengembalikan data satu pengguna berdasarkan ID atau NIM/NIP, atau None."""
    pengguna = get_pengguna_by_id_atau_nim(id_atau_nim)
    if pengguna and pengguna["role"] == "Administrator":
        return None
    return pengguna


def edit_data_pengguna(id_atau_nim, nama=None, nim_nip=None, role=None):
    """
    Mengupdate data pengguna berdasarkan ID Pengguna atau NIM/NIP.
    Return: (berhasil: bool, pesan: str)
    """
    pengguna = lihat_pengguna(id_atau_nim)
    if pengguna is None:
        return False, f"Pengguna dengan ID atau NIM/NIP '{id_atau_nim}' tidak ditemukan."

    target_uid = pengguna["id_pengguna"]
    nama = nama.strip() if isinstance(nama, str) else nama
    nim_nip = nim_nip.strip() if isinstance(nim_nip, str) else nim_nip
    role = role.strip() if isinstance(role, str) else role

    if role and role.lower() == "administrator":
        return False, "Role 'Administrator' tidak dapat digunakan untuk pengguna absensi."

    if nim_nip and nim_nip != pengguna["nim_nip"]:
        duplikat = get_pengguna_by_nim(nim_nip)
        if duplikat is not None:
            return False, f"NIM/NIP '{nim_nip}' sudah digunakan oleh {duplikat['id_pengguna']}."

    berhasil = update_pengguna(target_uid, nama=nama, nim_nip=nim_nip, role=role)
    if not berhasil:
        return False, f"Gagal memperbarui data '{target_uid}'."
    return True, f"Data pengguna '{target_uid}' berhasil diperbarui."


def hapus_data_pengguna(id_atau_nim):
    """
    Menghapus pengguna beserta data biometrik & log absensinya berdasarkan ID atau NIM/NIP.
    Return: True jika berhasil, False jika pengguna tidak ditemukan.
    """
    pengguna = lihat_pengguna(id_atau_nim)
    if pengguna is None:
        return False
    return hapus_pengguna(pengguna["id_pengguna"])