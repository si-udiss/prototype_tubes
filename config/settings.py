"""
Konfigurasi sistem & kredensial untuk Facial Absenta.
Pada implementasi nyata, nilai-nilai ini dibaca dari file .env
"""

# Kredensial admin statis
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

# Konfigurasi sistem (bisa diubah saat runtime via menu Konfigurasi)
config = {
    "camera_index": 0,
    "threshold": 0.6,
    "anti_duplicate_delay_menit": 30,
}
