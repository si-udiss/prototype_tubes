"""
Engine pengenalan wajah (deteksi wajah, ekstraksi 128-d embedding, dan pencocokan).
Mendukung dua mode:
  1. Mode Kamera Real-Time (OpenCV + face_recognition)
  2. Mode Simulasi (--sim) untuk pengujian tanpa kamera
"""

import time

import cv2
import face_recognition
import numpy as np

from config.settings import config


def rekam_wajah(sim_mode=False):
    """
    Merekam sampel wajah pengguna baru dan mengekstrak vektor embedding 128 dimensi.
    Return: (berhasil: bool, embedding_list atau pesan_error: str)
    """
    if sim_mode:
        # Mode simulasi mengembalikan vektor dummy 128 dimensi
        return True, [0.0] * 128

    cap = None
    try:
        cap = cv2.VideoCapture(config["camera_index"])
        if not cap.isOpened():
            return False, f"Kamera indeks {config['camera_index']} tidak dapat dibuka."

        pesan_status = "Hadapkan wajah | SPASI: Ambil Foto | Q: Batal"
        while True:
            ret, frame = cap.read()
            if not ret or frame is None:
                return False, "Gagal membaca frame dari kamera."

            # Perkecil frame untuk deteksi bounding box agar preview tetap lancar
            small = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            lokasi_wajah = face_recognition.face_locations(rgb_small)

            # Gambar kotak di sekitar wajah yang terdeteksi
            tampilan = frame.copy()
            for top, right, bottom, left in lokasi_wajah:
                cv2.rectangle(
                    tampilan,
                    (left * 2, top * 2),
                    (right * 2, bottom * 2),
                    (0, 255, 0),
                    2,
                )

            cv2.putText(
                tampilan,
                pesan_status,
                (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 255),
                2,
            )
            cv2.imshow("Facial Absenta - Rekam Wajah", tampilan)

            tombol = cv2.waitKey(1) & 0xFF
            if tombol in (ord("q"), ord("Q"), 27):  # Q atau ESC
                return False, "Perekaman wajah dibatalkan."

            if tombol == 32:  # SPASI
                rgb_full = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                lokasi_full = face_recognition.face_locations(rgb_full)

                if len(lokasi_full) == 0:
                    pesan_status = "Wajah tidak terdeteksi! Coba lagi."
                elif len(lokasi_full) > 1:
                    pesan_status = "Terdeteksi >1 wajah! Pastikan hanya 1 orang."
                else:
                    encodings = face_recognition.face_encodings(rgb_full, lokasi_full)
                    if encodings:
                        return True, encodings[0].tolist()
                    pesan_status = "Gagal mengekstrak fitur wajah! Coba lagi."

    except Exception as e:
        return False, f"Terjadi error pada kamera: {e}"
    finally:
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()


def scan_wajah(daftar_biometrik, sim_mode=False):
    """
    Memindai wajah dari kamera dan mencocokkannya dengan embedding terdaftar.
    Parameter daftar_biometrik: list of (id_pengguna, nama, vector_list)
    Return: (status: str, nilai)
      - ("terdeteksi", id_pengguna)
      - ("unknown", None)
      - ("batal", None)
      - ("error_kamera", pesan_error)
    """
    if sim_mode:
        print("  [Kamera aktif - MODE SIMULASI]")
        print(
            f"  Konfigurasi: Threshold={config['threshold']}, "
            f"Delay={config['anti_duplicate_delay_menit']} menit\n"
        )
        id_input = input(
            "  Masukkan ID Pengguna yang terdeteksi\n"
            "  (ketik 'unknown' jika tak dikenal, atau 'batal' untuk keluar): "
        ).strip()

        if id_input.lower() == "batal":
            return "batal", None
        if id_input.lower() == "unknown":
            return "unknown", None
        return "terdeteksi", id_input

    known_ids = [item[0] for item in daftar_biometrik]
    known_names = [item[1] for item in daftar_biometrik]
    known_encodings = [np.array(item[2], dtype=np.float64) for item in daftar_biometrik]

    cap = None
    try:
        cap = cv2.VideoCapture(config["camera_index"])
        if not cap.isOpened():
            return "error_kamera", f"Kamera indeks {config['camera_index']} tidak dapat dibuka."

        unknown_frames = 0
        mulai = time.time()
        batas_detik = 30

        while True:
            if time.time() - mulai > batas_detik:
                return "batal", "Waktu pemindaian habis (timeout 30 detik)."

            ret, frame = cap.read()
            if not ret or frame is None:
                return "error_kamera", "Koneksi kamera terputus saat memindai."

            small = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb_small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            lokasi_wajah = face_recognition.face_locations(rgb_small)

            tampilan = frame.copy()
            cv2.putText(
                tampilan,
                f"Scan Wajah (Threshold={config['threshold']}) | Q: Batal",
                (15, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 255),
                2,
            )

            if lokasi_wajah:
                encodings = face_recognition.face_encodings(rgb_small, lokasi_wajah)
                top, right, bottom, left = lokasi_wajah[0]

                if encodings and known_encodings:
                    jarak = face_recognition.face_distance(known_encodings, encodings[0])
                    idx_terbaik = int(np.argmin(jarak))
                    jarak_min = float(jarak[idx_terbaik])

                    if jarak_min <= config["threshold"]:
                        label = f"{known_ids[idx_terbaik]} - {known_names[idx_terbaik]}"
                        cv2.rectangle(
                            tampilan,
                            (left * 2, top * 2),
                            (right * 2, bottom * 2),
                            (0, 255, 0),
                            2,
                        )
                        cv2.putText(
                            tampilan,
                            label,
                            (left * 2, max(20, top * 2 - 10)),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (0, 255, 0),
                            2,
                        )
                        cv2.imshow("Facial Absenta - Scan Wajah", tampilan)
                        cv2.waitKey(500)
                        return "terdeteksi", known_ids[idx_terbaik]

                # Wajah terdeteksi tetapi belum cocok dengan siapa pun
                unknown_frames += 1
                cv2.rectangle(
                    tampilan,
                    (left * 2, top * 2),
                    (right * 2, bottom * 2),
                    (0, 0, 255),
                    2,
                )
                cv2.putText(
                    tampilan,
                    "Unknown",
                    (left * 2, max(20, top * 2 - 10)),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.7,
                    (0, 0, 255),
                    2,
                )
                if unknown_frames >= 15:
                    cv2.imshow("Facial Absenta - Scan Wajah", tampilan)
                    cv2.waitKey(300)
                    return "unknown", None

            cv2.imshow("Facial Absenta - Scan Wajah", tampilan)
            tombol = cv2.waitKey(1) & 0xFF
            if tombol in (ord("q"), ord("Q"), 27):
                return "batal", None

    except Exception as e:
        return "error_kamera", f"Terjadi error pada kamera: {e}"
    finally:
        if cap is not None:
            cap.release()
        cv2.destroyAllWindows()
