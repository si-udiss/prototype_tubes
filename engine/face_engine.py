"""
Deteksi wajah, ekstraksi embedding, dan pencocokan.
Pada implementasi nyata, modul ini menggunakan library
seperti face_recognition, dlib, atau InsightFace.
Saat ini semua fungsi disimulasikan.
"""

from config.settings import config


def scan_wajah():
    """
    Simulasi scanning wajah via kamera.
    Return: ID pengguna yang cocok, atau "unknown".
    Pada implementasi nyata: mengaktifkan kamera, mendeteksi wajah,
    mengekstrak embedding, lalu mencocokkan dengan database.
    """
    print("  [Kamera aktif - simulasi scanning wajah...]")
    print(f"  Konfigurasi: Threshold={config['threshold']}, "
          f"Delay={config['anti_duplicate_delay_menit']} menit\n")

    id_terdeteksi = input(
        "  Masukkan ID Pengguna yang terdeteksi\n"
        "  (ketik 'unknown' jika wajah tidak dikenali): "
    ).strip()

    return id_terdeteksi


def rekam_wajah():
    """
    Simulasi perekaman wajah pengguna baru.
    Pada implementasi nyata: mengaktifkan kamera, memotret,
    dan mengekstrak vektor biometrik.
    """
    print("\n  [Kamera aktif - memotret wajah pengguna...]")
    print("  [Mengekstrak vektor biometrik wajah...]")
    return True  # simulasi selalu berhasil
