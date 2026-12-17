"""
Menu utama & sub-menu CLI (semua interaksi terminal ada di sini).
Layer ini hanya menangani tampilan dan input, lalu memanggil layer services.
"""

from cli.utils import gagal, garis, header, info, peringatan, sukses, tekan_enter
from config.settings import config, simpan_config
from services.attendance_service import proses_kehadiran
from services.auth_service import validasi_login
from services.report_service import (
    ekspor_csv,
    ekspor_excel,
    ekspor_json,
    filter_absensi,
    validasi_tanggal,
)
from services.user_service import (
    daftar_pengguna_baru,
    edit_data_pengguna,
    hapus_data_pengguna,
    lihat_pengguna,
    lihat_semua_pengguna,
)


# ============================================================
# LOGIN ADMIN (UI)
# ============================================================

def menu_login_admin():
    """Menampilkan form login dan memvalidasi kredensial administrator."""
    header("LOGIN ADMINISTRATOR")
    username = input("  Username : ")
    password = input("  Password : ")

    if validasi_login(username, password):
        sukses("\n  [✓] Login berhasil! Selamat datang, Admin.")
        return True

    gagal("\n  [✗] Username atau password salah!")
    tekan_enter()
    return False

# ============================================================
# MENU 1: CATAT KEHADIRAN
# ============================================================

def menu_catat_kehadiran():
    """UI untuk proses pencatatan kehadiran real-time."""
    header("CATAT KEHADIRAN (Kamera Real-Time)")

    info(
        f"  Konfigurasi aktif: Kamera={config['camera_index']}, "
        f"Threshold={config['threshold']}, Delay={config['anti_duplicate_delay_menit']} menit\n"
    )

    status, detail = proses_kehadiran()

    if status == "batal":
        peringatan(f"\n  [i] {detail}")

    elif status == "error_kamera":
        gagal(f"\n  [✗] {detail}")
        peringatan("  [i] Tips: Periksa koneksi kamera atau ubah Indeks Kamera di Konfigurasi Sistem.")

    elif status == "unknown":
        peringatan("\n  [!] Wajah tidak dikenali (Unknown).")
        peringatan(f"  [LOG] {detail}")

    elif status == "tidak_ditemukan":
        gagal(f"\n  [✗] ID '{detail}' tidak ditemukan dalam data.")

    elif status == "duplikat":
        peringatan(
            f"\n  [!] {detail['nama']} baru saja melakukan absensi "
            f"(anti-duplikasi: jeda {detail['delay']} menit, coba lagi ~{detail['sisa_menit']} menit lagi)."
        )

    elif status == "berhasil":
        sukses("\n  [✓] Kehadiran berhasil dicatat!")
        print(f"      ID      : {detail['id_pengguna']}")
        print(f"      Nama    : {detail['nama']}")
        print(f"      NIM/NIP : {detail['nim_nip']}")
        print(f"      Role    : {detail['role']}")
        print(f"      Waktu   : {detail['waktu']}")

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
            peringatan("  [!] Pilihan tidak valid.")
            tekan_enter()


def _ui_daftar_pengguna():
    """UI untuk registrasi pengguna baru + perekaman biometrik wajah."""
    header("PENDAFTARAN PENGGUNA BARU")

    nim_nip = input("  NIM/NIP                     : ").strip()
    nama = input("  Nama Lengkap                : ").strip()
    role = input("  Role (Mahasiswa/Dosen/Staf) : ").strip()

    if nim_nip and nama and role and role.lower() != "administrator":
        info("\n  Membuka kamera untuk merekam wajah...")

    berhasil, hasil = daftar_pengguna_baru(nim_nip, nama, role)

    if not berhasil:
        gagal(f"\n  [✗] {hasil}")
    else:
        pengguna = lihat_pengguna(hasil)
        sukses("\n  [✓] Pengguna berhasil didaftarkan!")
        print(f"      ID      : {hasil}")
        if pengguna:
            print(f"      Nama    : {pengguna['nama']}")
            print(f"      NIM/NIP : {pengguna['nim_nip']}")
            print(f"      Role    : {pengguna['role']}")
        print("      Wajah   : Vektor biometrik tersimpan")

    tekan_enter()


def _ui_tampilkan_pengguna():
    """UI untuk menampilkan seluruh atau mencari satu data pengguna terdaftar."""
    header("DATA PENGGUNA TERDAFTAR")

    semua = lihat_semua_pengguna()
    if not semua:
        peringatan("  [!] Belum ada data pengguna.")
        tekan_enter()
        return

    kata_kunci = input(
        "  Cari ID Pengguna / NIM-NIP (kosongkan untuk tampilkan semua): "
    ).strip()

    if kata_kunci:
        pengguna = lihat_pengguna(kata_kunci)
        if pengguna is None:
            gagal(f"\n  [✗] Pengguna dengan ID atau NIM/NIP '{kata_kunci}' tidak ditemukan.")
            tekan_enter()
            return
        daftar_tampil = {pengguna["id_pengguna"]: pengguna}
    else:
        daftar_tampil = semua

    print(f"\n  {'ID':<8} {'NIM/NIP':<14} {'Nama':<20} {'Role':<12} {'Wajah'}")
    garis("-", 64)
    for uid, data in daftar_tampil.items():
        status_wajah = "✓" if data["wajah_terdaftar"] else "✗"
        print(
            f"  {uid:<8} {data['nim_nip']:<14} {data['nama']:<20} "
            f"{data['role']:<12} {status_wajah}"
        )

    tekan_enter()


def _ui_edit_pengguna():
    """UI untuk mengedit data pengguna berdasarkan ID atau NIM/NIP."""
    header("EDIT DATA PENGGUNA")

    kunci = input("  Masukkan ID Pengguna / NIM-NIP: ").strip()
    pengguna = lihat_pengguna(kunci)

    if pengguna is None:
        gagal(f"\n  [✗] Pengguna dengan ID atau NIM/NIP '{kunci}' tidak ditemukan.")
        tekan_enter()
        return

    uid = pengguna["id_pengguna"]
    print("\n  Data saat ini:")
    print(f"    ID      : {uid}")
    print(f"    Nama    : {pengguna['nama']}")
    print(f"    NIM/NIP : {pengguna['nim_nip']}")
    print(f"    Role    : {pengguna['role']}")

    print("\n  Masukkan data baru (kosongkan jika tidak ingin mengubah):")
    nama_baru = input(f"    Nama    [{pengguna['nama']}]: ").strip()
    nim_baru = input(f"    NIM/NIP [{pengguna['nim_nip']}]: ").strip()
    role_baru = input(f"    Role    [{pengguna['role']}]: ").strip()

    berhasil, pesan = edit_data_pengguna(uid, nama=nama_baru, nim_nip=nim_baru, role=role_baru)
    if berhasil:
        sukses(f"\n  [✓] {pesan}")
    else:
        gagal(f"\n  [✗] {pesan}")
    tekan_enter()


def _ui_hapus_pengguna():
    """UI untuk menghapus data pengguna berdasarkan ID atau NIM/NIP."""
    header("HAPUS DATA PENGGUNA")

    kunci = input("  Masukkan ID Pengguna / NIM-NIP: ").strip()
    pengguna = lihat_pengguna(kunci)

    if pengguna is None:
        gagal(f"\n  [✗] Pengguna dengan ID atau NIM/NIP '{kunci}' tidak ditemukan.")
        tekan_enter()
        return

    uid = pengguna["id_pengguna"]
    print("\n  Data yang akan dihapus:")
    print(f"    ID      : {uid}")
    print(f"    Nama    : {pengguna['nama']}")
    print(f"    NIM/NIP : {pengguna['nim_nip']}")
    print(f"    Role    : {pengguna['role']}")

    konfirmasi = input("\n  Yakin ingin menghapus? (y/n): ").strip().lower()

    if konfirmasi == "y":
        hapus_data_pengguna(uid)
        sukses(f"\n  [✓] Pengguna '{uid}' ({pengguna['nim_nip']}) dan data biometriknya berhasil dihapus.")
    else:
        info("\n  [i] Penghapusan dibatalkan.")

    tekan_enter()

# ============================================================
# MENU 3: REKAP ABSENSI DAN PELAPORAN
# ============================================================

def menu_rekap_absensi():
    """UI untuk filter dinamis rekap absensi dan ekspor ke CSV / Excel / JSON."""
    header("REKAP ABSENSI DAN PELAPORAN")

    print("  Masukkan filter (kosongkan dan tekan Enter untuk tampilkan semua):")
    tanggal_mulai = input("    Tanggal Mulai (YYYY-MM-DD) : ").strip()
    tanggal_akhir = input("    Tanggal Akhir (YYYY-MM-DD) : ").strip()
    id_atau_nim = input("    ID Pengguna / NIM-NIP      : ").strip()

    if tanggal_mulai and not validasi_tanggal(tanggal_mulai):
        gagal("\n  [✗] Format Tanggal Mulai tidak valid! Gunakan YYYY-MM-DD (contoh: 2026-12-02).")
        tekan_enter()
        return

    if tanggal_akhir and not validasi_tanggal(tanggal_akhir):
        gagal("\n  [✗] Format Tanggal Akhir tidak valid! Gunakan YYYY-MM-DD (contoh: 2026-12-02).")
        tekan_enter()
        return

    if tanggal_mulai and tanggal_akhir and tanggal_mulai > tanggal_akhir:
        gagal("\n  [✗] Tanggal Mulai tidak boleh lebih besar dari Tanggal Akhir!")
        tekan_enter()
        return

    garis("-", 72)
    hasil = filter_absensi(
        tanggal_mulai=tanggal_mulai,
        tanggal_akhir=tanggal_akhir,
        id_atau_nim=id_atau_nim,
    )

    if not hasil:
        peringatan("  [!] Tidak ada data absensi yang sesuai filter.")
        tekan_enter()
        return

    print(
        f"\n  {'No':<4} {'ID':<8} {'NIM/NIP':<12} {'Nama':<18} "
        f"{'Waktu':<20} {'Status'}"
    )
    garis("-", 72)
    for i, r in enumerate(hasil, 1):
        print(
            f"  {i:<4} {r['id_pengguna']:<8} {r['nim_nip']:<12} {r['nama']:<18} "
            f"{r['timestamp_hadir']:<20} {r['status']}"
        )

    info(f"\n  Total: {len(hasil)} catatan kehadiran")

    garis("-", 72)
    print("\n  Ekspor laporan?")
    print("  1. Ekspor ke CSV (.csv)")
    print("  2. Ekspor ke Excel (.xlsx)")
    print("  3. Ekspor ke JSON (.json)")
    print("  0. Tidak, kembali")

    pilihan_ekspor = input("\n  Pilihan: ").strip()
    label = tanggal_mulai or "semua"

    try:
        if pilihan_ekspor == "1":
            path_file = ekspor_csv(hasil, label=label)
            sukses(f"\n  [✓] Laporan berhasil diekspor ke '{path_file}'")
        elif pilihan_ekspor == "2":
            path_file = ekspor_excel(hasil, label=label)
            sukses(f"\n  [✓] Laporan berhasil diekspor ke '{path_file}'")
        elif pilihan_ekspor == "3":
            path_file = ekspor_json(hasil, label=label)
            sukses(f"\n  [✓] Laporan berhasil diekspor ke '{path_file}'")
        else:
            info("\n  [i] Ekspor dibatalkan.")
    except OSError as e:
        gagal(f"\n  [✗] Gagal menulis file laporan: {e}")

    tekan_enter()

# ============================================================
# MENU 4: KONFIGURASI SISTEM
# ============================================================

def menu_konfigurasi_sistem():
    """UI untuk mengubah dan menyimpan parameter konfigurasi sistem ke .env."""
    while True:
        header("KONFIGURASI SISTEM")

        print("  Konfigurasi saat ini (tersimpan di .env):")
        print(f"    1. Indeks Kamera           : {config['camera_index']}")
        print(f"    2. Threshold Sensitivitas  : {config['threshold']}")
        print(f"    3. Anti-Duplikasi (menit)  : {config['anti_duplicate_delay_menit']}")
        print("    0. Kembali ke Menu Utama")

        pilihan = input("\n  Pilih parameter yang ingin diubah: ").strip()

        if pilihan == "1":
            try:
                nilai = int(input("    Indeks kamera baru (>= 0): "))
                if nilai < 0:
                    gagal("    [✗] Indeks kamera tidak boleh negatif!")
                else:
                    config["camera_index"] = nilai
                    simpan_config()
                    sukses(f"    [✓] Indeks kamera diubah menjadi {nilai} & disimpan ke .env")
            except ValueError:
                gagal("    [✗] Input harus berupa angka!")

        elif pilihan == "2":
            try:
                nilai = float(input("    Threshold baru (0.0 - 1.0): "))
                if 0.0 <= nilai <= 1.0:
                    config["threshold"] = nilai
                    simpan_config()
                    sukses(f"    [✓] Threshold diubah menjadi {nilai} & disimpan ke .env")
                else:
                    gagal("    [✗] Nilai harus antara 0.0 dan 1.0!")
            except ValueError:
                gagal("    [✗] Input harus berupa angka desimal!")

        elif pilihan == "3":
            try:
                nilai = int(input("    Delay anti-duplikasi (menit >= 0): "))
                if nilai < 0:
                    gagal("    [✗] Delay tidak boleh negatif!")
                else:
                    config["anti_duplicate_delay_menit"] = nilai
                    simpan_config()
                    sukses(f"    [✓] Delay diubah menjadi {nilai} menit & disimpan ke .env")
            except ValueError:
                gagal("    [✗] Input harus berupa angka!")

        elif pilihan == "0":
            break
        else:
            peringatan("    [!] Pilihan tidak valid.")

        tekan_enter()

# ============================================================
# MENU UTAMA
# ============================================================

def menu_utama():
    """Loop utama aplikasi."""
    while True:
        try:
            header("FACIAL ABSENTA - Sistem Absensi Face Recognition")
            print()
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
                info("  Aplikasi Facial Absenta ditutup.")
                garis()
                break
            else:
                peringatan("\n  [!] Pilihan tidak valid. Silakan coba lagi.")
                tekan_enter()

        except (KeyboardInterrupt, EOFError):
            print()
            header("TERIMA KASIH")
            info("  Aplikasi Facial Absenta dihentikan oleh pengguna.")
            garis()
            break