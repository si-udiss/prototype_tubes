"""
Logika filter rekap absensi & ekspor laporan nyata ke format CSV, Excel (.xlsx), dan JSON.
"""

import csv
import json
import zipfile
from datetime import datetime
from pathlib import Path
from xml.sax.saxutils import escape

from config import settings
from storage.db_handler import get_riwayat_absensi


KOLOM_LAPORAN = [
    "id_absensi",
    "id_pengguna",
    "nim_nip",
    "nama",
    "role",
    "tanggal_hadir",
    "waktu_hadir",
    "timestamp_hadir",
    "status",
]


def validasi_tanggal(tanggal_str):
    """Memeriksa apakah format tanggal sesuai YYYY-MM-DD."""
    try:
        datetime.strptime(tanggal_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def filter_absensi(tanggal_mulai=None, tanggal_akhir=None, id_atau_nim=None):
    """
    Mengambil data riwayat absensi dari database berdasarkan filter opsional.
    Return: list of dict catatan kehadiran.
    """
    return get_riwayat_absensi(
        tanggal_mulai=tanggal_mulai or None,
        tanggal_akhir=tanggal_akhir or None,
        id_atau_nim=id_atau_nim or None,
    )


def _siapkan_path_ekspor(ekstensi, label="rekap"):
    """Membuat folder exports jika belum ada dan mengembalikan path file tujuan."""
    export_dir = Path(settings.EXPORT_DIR)
    export_dir.mkdir(parents=True, exist_ok=True)
    stem_waktu = datetime.now().strftime("%Y%m%d_%H%M%S")
    label_bersih = "".join(c if c.isalnum() or c in "-_" else "_" for c in label)
    return export_dir / f"rekap_absensi_{label_bersih}_{stem_waktu}.{ekstensi}"


def ekspor_csv(data, label="rekap"):
    """Menulis data rekap absensi ke file CSV (.csv). Return: path file hasil ekspor."""
    path_file = _siapkan_path_ekspor("csv", label)
    with open(path_file, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=KOLOM_LAPORAN, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(data)
    return str(path_file)


def ekspor_json(data, label="rekap"):
    """Menulis data rekap absensi ke file JSON (.json). Return: path file hasil ekspor."""
    path_file = _siapkan_path_ekspor("json", label)
    with open(path_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    return str(path_file)


def _nama_kolom_excel(index_nol):
    """Mengonversi indeks kolom (0, 1, 2, ...) menjadi huruf kolom Excel (A, B, C, ...)."""
    hasil = ""
    n = index_nol + 1
    while n > 0:
        n, sisa = divmod(n - 1, 26)
        hasil = chr(65 + sisa) + hasil
    return hasil


def _tulis_xlsx_sederhana(path_file, headers, rows):
    """
    Membuat file Excel (.xlsx) valid menggunakan modul bawaan Python (zipfile + XML)
    agar tetap berjalan lancar meskipun library openpyxl belum terpasang.
    """
    semua_baris = [headers] + rows
    baris_xml = []
    for idx_baris, baris in enumerate(semua_baris, start=1):
        sel_xml = []
        for idx_kol, nilai in enumerate(baris):
            ref = f"{_nama_kolom_excel(idx_kol)}{idx_baris}"
            teks = escape("" if nilai is None else str(nilai))
            sel_xml.append(f'<c r="{ref}" t="inlineStr"><is><t>{teks}</t></is></c>')
        baris_xml.append(f'<row r="{idx_baris}">{"".join(sel_xml)}</row>')

    sheet_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(baris_xml)}</sheetData>'
        "</worksheet>"
    )
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" '
        'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
        'Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    workbook_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<sheets><sheet name="Rekap Absensi" sheetId="1" r:id="rId1"/></sheets>'
        "</workbook>"
    )
    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        'Target="worksheets/sheet1.xml"/>'
        "</Relationships>"
    )

    with zipfile.ZipFile(path_file, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", root_rels)
        zf.writestr("xl/workbook.xml", workbook_xml)
        zf.writestr("xl/_rels/workbook.xml.rels", workbook_rels)
        zf.writestr("xl/worksheets/sheet1.xml", sheet_xml)


def ekspor_excel(data, label="rekap"):
    """
    Menulis data rekap absensi ke file Excel (.xlsx).
    Menggunakan openpyxl jika tersedia, atau fallback bawaan Python jika tidak tersedia.
    Return: path file hasil ekspor.
    """
    path_file = _siapkan_path_ekspor("xlsx", label)
    rows = [[item.get(k, "") for k in KOLOM_LAPORAN] for item in data]

    try:
        import openpyxl  # type: ignore

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Rekap Absensi"
        ws.append(KOLOM_LAPORAN)
        for row in rows:
            ws.append(row)
        wb.save(path_file)
    except ImportError:
        _tulis_xlsx_sederhana(path_file, KOLOM_LAPORAN, rows)

    return str(path_file)
