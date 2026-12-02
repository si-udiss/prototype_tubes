"""
Logika login & validasi administrator.
"""

from config.settings import ADMIN_USERNAME, ADMIN_PASSWORD


def validasi_login(username, password):
    """Memeriksa kredensial admin. Return True jika valid."""
    return username == ADMIN_USERNAME and password == ADMIN_PASSWORD
