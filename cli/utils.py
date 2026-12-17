"""
Fungsi-fungsi tampilan CLI (garis, header, warna status, tekan_enter).
Menggunakan colorama agar output terminal lebih rapi dan mudah dibaca.
"""

import sys

from colorama import Fore, Style, init

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

init(autoreset=True)


def garis(char="=", panjang=60):
    """Mencetak garis pemisah."""
    print(char * panjang)


def header(judul):
    """Mencetak header dengan judul berwarna cyan."""
    print(Fore.CYAN + Style.BRIGHT + "=" * 60)
    print(Fore.CYAN + Style.BRIGHT + f"  {judul}")
    print(Fore.CYAN + Style.BRIGHT + "=" * 60)

def sukses(pesan):
    """Mencetak pesan sukses berwarna hijau."""
    print(Fore.GREEN + pesan)

def gagal(pesan):
    """Mencetak pesan error/gagal berwarna merah."""
    print(Fore.RED + pesan)

def peringatan(pesan):
    """Mencetak pesan peringatan berwarna kuning."""
    print(Fore.YELLOW + pesan)

def info(pesan):
    """Mencetak pesan informasi berwarna cyan."""
    print(Fore.CYAN + pesan)

def tekan_enter():
    """Menunggu user menekan Enter untuk melanjutkan."""
    try:
        input("\n[Tekan Enter untuk kembali ke menu...]")
    except EOFError:
        pass