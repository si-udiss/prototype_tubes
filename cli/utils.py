"""
Fungsi-fungsi tampilan CLI (garis, header, tekan_enter).
"""


def garis(char="=", panjang=50):
    """Mencetak garis pemisah."""
    print(char * panjang)


def header(judul):
    """Mencetak header dengan judul."""
    garis()
    print(f"  {judul}")
    garis()


def tekan_enter():
    """Menunggu user menekan Enter untuk melanjutkan."""
    input("\n[Tekan Enter untuk kembali ke menu...]")
