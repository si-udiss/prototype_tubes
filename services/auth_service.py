"""
Logika login & validasi administrator.
Memeriksa akun Administrator di database menggunakan verifikasi hash password.
"""

from storage.db_handler import get_admin_by_username, verifikasi_password


def validasi_login(username, password):
    """Memeriksa kredensial admin di database. Return True jika valid."""
    if not username or not password:
        return False

    admin = get_admin_by_username(username)
    if admin is None:
        return False

    return verifikasi_password(password, admin["password"])
