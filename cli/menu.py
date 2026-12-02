"""
Menu utama & sub-menu CLI (semua input/print ada di sini).
Layer ini hanya menangani tampilan dan input, lalu memanggil services.
"""

from cli.utils import header, garis, tekan_enter
from config.settings import config
from services.auth_service import validasi_login
from services.attendance_service import proses_kehadiran
from services.user_service import (
    daftar_pengguna_baru,
    lihat_semua_pengguna,
    lihat_pengguna,
    edit_data_pengguna,
    hapus_data_pengguna,
)
from services.report_service import filter_absensi, ekspor_csv, ekspor_json


# ============================================================
# LOGIN ADMIN (UI)
# ============================================================

def menu_login_admin():
    """Menampilkan form login dan memvalidasi kredensial."""
    header("LOGIN ADMINISTRATOR")
    username = input("  Username : ")
    password = input("  Password : ")

    if validasi_login(username, password):
        print("\n  [✓] Login berhasil! Selamat datang, Admin.")
        return True
    else:
        print("\n  [✗] Username atau password salah!")
        return False


# ============================================================
# MENU 1: CATAT KEHADIRAN
# ============================================================

def menu_catat_kehadiran():
    """UI untuk proses pencatatan kehadiran."""
    header("CATAT KEHADIRAN (Simulasi Face Scan)")

    status, detail = proses_kehadiran()

    if status == "unknown":
        print("\n  [!] Wajah tidak dikenali (Unknown).")
        print(f"  [LOG] {detail}")

    elif status == "tidak_ditemukan":
        print(f"\n  [✗] ID '{detail}' tidak ditemukan dalam data.")

    elif status == "duplikat":
        print(f"\n  [!] {detail['nama']} sudah melakukan absensi hari ini.")
        print(f"  (Anti-duplikasi aktif: delay {detail['delay']} menit)")

    elif status == "berhasil":
        print(f"\n  [✓] Kehadiran berhasil dicatat!")
        print(f"      Nama   : {detail['nama']}")
        print(f"      NIM/NIP: {detail['nim_nip']}")
        print(f"      Waktu  : {detail['waktu']}")

    tekan_enter()


# ============================================================
# MENU 2: KELOLA DATA PENGGUNA
# ============================================================

def menu_kelola_pengguna():
    """Sub-menu manajemen data pengguna."""
    while True:
        header("KELOLA DATA PENGGUNA")
        print("  1. Pendaftaran Pengguna Baru")
        print("  2. Tampilkan Data Pengguna")
        print("  3. Edit Data Pengguna")
        print("  4. Hapus Data Pengguna")
        print("  0. Kembali ke Menu Utama")

        pilihan = input("\n  Masukkan pilihan: ").strip()

        if pilihan == "1":
            _ui_daftar_pengguna()
        elif pilihan == "2":
            _ui_tampilkan_pengguna()
        elif pilihan == "3":
            _ui_edit_pengguna()
        elif pilihan == "4":
            _ui_hapus_pengguna()
        elif pilihan == "0":
            break
        else:
            print("  [!] Pilihan tidak valid.")
            tekan_enter()


def _ui_daftar_pengguna():
    """UI untuk registrasi pengguna baru."""
    header("PENDAFTARAN PENGGUNA BARU")

    nim_nip = input("  NIM/NIP       : ").strip()
    nama    = input("  Nama Lengkap  : ").strip()
    jabatan = input("  Jabatan       : ").strip()

    berhasil, hasil = daftar_pengguna_baru(nim_nip, nama, jabatan)

    if not berhasil:
        print(f"\n  [✗] {hasil}")
    else:
        pengguna = lihat_pengguna(hasil)
        print(f"\n  [✓] Pengguna berhasil didaftarkan!")
        print(f"      ID      : {hasil}")
        print(f"      Nama    : {pengguna['nama']}")
        print(f"      NIM/NIP : {pengguna['nim_nip']}")
        print(f"      Jabatan : {pengguna['jabatan']}")
        print(f"      Wajah   : Terekam")

    tekan_enter()


def _ui_tampilkan_pengguna():
    """UI untuk menampilkan seluruh data pengguna."""
    header("DATA PENGGUNA TERDAFTAR")

    semua = lihat_semua_pengguna()
    if not semua:
        print("  [!] Belum ada data pengguna.")
        tekan_enter()
        return

    print(f"  {'ID':<10} {'Nama':<20} {'NIM/NIP':<12} {'Jabatan':<15} {'Wajah'}")
    garis("-")
    for uid, data in semua.items():
        status_wajah = "✓" if data["wajah_terdaftar"] else "✗"
        print(f"  {uid:<10} {data['nama']:<20} {data['nim_nip']:<12} "
              f"{data['jabatan']:<15} {status_wajah}")

    tekan_enter()


def _ui_edit_pengguna():
    """UI untuk mengedit data pengguna."""
    header("EDIT DATA PENGGUNA")

    uid = input("  Masukkan ID Pengguna: ").strip()
    pengguna = lihat_pengguna(uid)

    if pengguna is None:
        print(f"\n  [✗] ID '{uid}' tidak ditemukan.")
        tekan_enter()
        return

    print(f"\n  Data saat ini:")
    print(f"    Nama    : {pengguna['nama']}")
    print(f"    NIM/NIP : {pengguna['nim_nip']}")
    print(f"    Jabatan : {pengguna['jabatan']}")

    print(f"\n  Masukkan data baru (kosongkan jika tidak ingin mengubah):")
    nama_baru    = input(f"    Nama    [{pengguna['nama']}]: ").strip()
    nim_baru     = input(f"    NIM/NIP [{pengguna['nim_nip']}]: ").strip()
    jabatan_baru = input(f"    Jabatan [{pengguna['jabatan']}]: ").strip()

    edit_data_pengguna(uid, nama=nama_baru, nim_nip=nim_baru, jabatan=jabatan_baru)
    print(f"\n  [✓] Data pengguna '{uid}' berhasil diperbarui.")
    tekan_enter()


def _ui_hapus_pengguna():
    """UI untuk menghapus data pengguna."""
    header("HAPUS DATA PENGGUNA")

    uid = input("  Masukkan ID Pengguna: ").strip()
    pengguna = lihat_pengguna(uid)

    if pengguna is None:
        print(f"\n  [✗] ID '{uid}' tidak ditemukan.")
        tekan_enter()
        return

    print(f"\n  Data yang akan dihapus:")
    print(f"    Nama    : {pengguna['nama']}")
    print(f"    NIM/NIP : {pengguna['nim_nip']}")

    konfirmasi = input("\n  Yakin ingin menghapus? (y/n): ").strip().lower()

    if konfirmasi == "y":
        hapus_data_pengguna(uid)
        print(f"\n  [✓] Pengguna '{uid}' dan data biometriknya berhasil dihapus.")
    else:
        print("\n  [i] Penghapusan dibatalkan.")

    tekan_enter()


# ============================================================
# MENU 3: REKAP ABSENSI DAN PELAPORAN
# ============================================================

def menu_rekap_absensi():
    """UI untuk menampilkan rekap absensi dan ekspor laporan."""
    header("REKAP ABSENSI DAN PELAPORAN")

    # Parameter filter statis (prototype)
    filter_tanggal = "2026-11-06"
    filter_id = None

    print(f"  [Filter statis]")
    print(f"    Tanggal : {filter_tanggal}")
    print(f"    ID      : {'Semua' if filter_id is None else filter_id}")
    garis("-")

    hasil = filter_absensi(tanggal=filter_tanggal, id_pengguna=filter_id)

    if not hasil:
        print("  [!] Tidak ada data absensi yang sesuai filter.")
        tekan_enter()
        return

    # Tampilkan tabel
    print(f"\n  {'No':<5} {'ID':<10} {'Nama':<20} {'Waktu':<22} {'Status'}")
    garis("-")
    for i, r in enumerate(hasil, 1):
        print(f"  {i:<5} {r['id_pengguna']:<10} {r['nama']:<20} "
              f"{r['waktu']:<22} {r['status']}")

    print(f"\n  Total: {len(hasil)} catatan kehadiran")

    # Opsi ekspor
    garis("-")
    print("\n  Ekspor laporan?")
    print("  1. Ekspor ke CSV")
    print("  2. Ekspor ke JSON")
    print("  0. Tidak, kembali")

    pilihan_ekspor = input("\n  Pilihan: ").strip()

    if pilihan_ekspor == "1":
        nama_file = ekspor_csv(hasil, filter_tanggal)
        print(f"\n  [✓] Laporan berhasil diekspor ke '{nama_file}' (simulasi)")
    elif pilihan_ekspor == "2":
        nama_file = ekspor_json(hasil, filter_tanggal)
        print(f"\n  [✓] Laporan berhasil diekspor ke '{nama_file}' (simulasi)")
    else:
        print("\n  [i] Ekspor dibatalkan.")

    tekan_enter()


# ============================================================
# MENU 4: KONFIGURASI SISTEM
# ============================================================

def menu_konfigurasi_sistem():
    """UI untuk mengubah parameter konfigurasi sistem."""
    while True:
        header("KONFIGURASI SISTEM")

        print(f"  Konfigurasi saat ini:")
        print(f"    1. Indeks Kamera           : {config['camera_index']}")
        print(f"    2. Threshold Sensitivitas  : {config['threshold']}")
        print(f"    3. Anti-Duplikasi (menit)  : {config['anti_duplicate_delay_menit']}")
        print(f"    0. Kembali ke Menu Utama")

        pilihan = input("\n  Pilih parameter yang ingin diubah: ").strip()

        if pilihan == "1":
            try:
                nilai = int(input("    Indeks kamera baru: "))
                config["camera_index"] = nilai
                print(f"    [✓] Indeks kamera diubah menjadi {nilai}")
            except ValueError:
                print("    [✗] Input harus berupa angka!")

        elif pilihan == "2":
            try:
                nilai = float(input("    Threshold baru (0.0 - 1.0): "))
                if 0.0 <= nilai <= 1.0:
                    config["threshold"] = nilai
                    print(f"    [✓] Threshold diubah menjadi {nilai}")
                else:
                    print("    [✗] Nilai harus antara 0.0 dan 1.0!")
            except ValueError:
                print("    [✗] Input harus berupa angka desimal!")

        elif pilihan == "3":
            try:
                nilai = int(input("    Delay anti-duplikasi (menit): "))
                config["anti_duplicate_delay_menit"] = nilai
                print(f"    [✓] Delay diubah menjadi {nilai} menit")
            except ValueError:
                print("    [✗] Input harus berupa angka!")

        elif pilihan == "0":
            break
        else:
            print("    [!] Pilihan tidak valid.")

        tekan_enter()


# ============================================================
# MENU UTAMA
# ============================================================

def menu_utama():
    """Loop utama aplikasi."""
    while True:
        header("FACIAL ABSENTA - Sistem Absensi Face Recognition")
        print("  1. Catat Kehadiran")
        print("  2. Kelola Data Pengguna")
        print("  3. Rekap Absensi dan Pelaporan")
        print("  4. Konfigurasi Sistem")
        print("  0. Keluar")

        pilihan = input("\n  Masukkan pilihan menu: ").strip()

        if pilihan == "1":
            menu_catat_kehadiran()

        elif pilihan in ("2", "3", "4"):
            if menu_login_admin():
                if pilihan == "2":
                    menu_kelola_pengguna()
                elif pilihan == "3":
                    menu_rekap_absensi()
                elif pilihan == "4":
                    menu_konfigurasi_sistem()

        elif pilihan == "0":
            header("TERIMA KASIH")
            print("  Aplikasi Facial Absenta ditutup.")
            garis()
            break
        else:
            print("\n  [!] Pilihan tidak valid. Silakan coba lagi.")
            tekan_enter()
