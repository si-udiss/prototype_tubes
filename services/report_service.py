"""
Logika filter rekap absensi & ekspor laporan (CSV/JSON).
"""

from storage.db_handler import get_riwayat_absensi


def filter_absensi(tanggal=None, id_pengguna=None):
    """
    Memfilter riwayat absensi berdasarkan tanggal dan/atau ID.
    Return: list of record yang cocok.
    """
    hasil = []
    for record in get_riwayat_absensi():
        cocok_tanggal = (tanggal is None) or record["waktu"].startswith(tanggal)
        cocok_id = (id_pengguna is None) or (record["id_pengguna"] == id_pengguna)
        if cocok_tanggal and cocok_id:
            hasil.append(record)
    return hasil


def ekspor_csv(data, tanggal):
    """
    Simulasi ekspor data ke file CSV.
    Pada implementasi nyata: menulis file CSV sesungguhnya.
    Return: nama file yang di-generate.
    """
    nama_file = f"rekap_absensi_{tanggal}.csv"
    # TODO: implementasi penulisan file CSV
    return nama_file


def ekspor_json(data, tanggal):
    """
    Simulasi ekspor data ke file JSON.
    Pada implementasi nyata: menulis file JSON sesungguhnya.
    Return: nama file yang di-generate.
    """
    nama_file = f"rekap_absensi_{tanggal}.json"
    # TODO: implementasi penulisan file JSON
    return nama_file
