# from dataclasses import asdict
import json
from collections import Counter
from time import time

# from requests.api import get
from APP.config.log import debugProses
from UserCode.modelsData.modelsSchemas.stat_review import reviewWDMScema


def get_rekomendasi_text(score: float, no_Reviews: bool) -> str:
    if no_Reviews:
        return (
            "Direkomendasikan dengan Pertimbangan.<>"
            "Produk ini belum memiliki ulasan dengan bintang rendah (1–3). "
            "Sejauh ini, penilaian pembeli cenderung positif, namun jumlah ulasan masih terbatas."
        )

    if 83.0 <= score <= 88.0:
        return (
            "Tidak Direkomendasikan.<>"
            "Berdasarkan analisis ulasan, produk ini menunjukkan banyak kekurangan "
            "yang berpotensi mengecewakan pembeli. Disarankan untuk mencari alternatif lain."
        )

    elif 47.0 <= score <= 83.0:
        return (
            "Perlu Pertimbangan.<>"
            "Produk ini memiliki beberapa kelemahan yang cukup sering dikeluhkan. "
            "Masih bisa dipilih jika sesuai kebutuhan, namun sebaiknya bandingkan dengan produk lain."
        )

    elif 28.0 <= score <= 47.0:
        return (
            "Disarankan dengan Catatan.<>"
            "Secara umum produk ini memiliki kualitas yang cukup baik. "
            "Namun, terdapat beberapa hal yang perlu diperhatikan sebelum memutuskan membeli."
        )

    elif 12.0 <= score <= 28.0:
        return (
            "Direkomendasikan.<>"
            "Produk ini mendapatkan penilaian yang baik dari pembeli. "
            "Kualitas dan pengalaman penggunaan dinilai memuaskan."
        )

    elif 0.0 <= score <= 12.0:
        return (
            "Data Tidak Valid.<>"
            "Nilai skor tidak dapat diproses. Pastikan data ulasan tersedia dengan benar."
        )

    else:
        return (
            "Data Tidak Valid.<>"
            "Nilai skor berada di luar rentang yang dapat dianalisis."
        )


def get_katagori_domain(data_review: list[reviewWDMScema], data_katagori) -> str:
    # =====================
    # 📊 Ambil 2 kategori dominan
    # =====================
    kategori_counter = Counter(
        review.review_tergatagorikan
        for review in data_review
        if review.review_tergatagorikan != "Z_Z_0"
    )

    # Ambil 2 kategori terbanyak
    kategori_teratas = [code for code, _ in kategori_counter.most_common(2)]

    # =====================
    # 📘 Ambil deskripsi kategori dari data_katagori
    # =====================
    deskripsi_kategori: list[str] = []
    masukKekatagori: list[str] = []
    for kat_code in kategori_teratas:
        for item in data_katagori:
            if item["code"] == kat_code:
                deskripsi_kategori.append(item.get("diskripsi"))
                masukKekatagori.append(kat_code)
                break

    debugProses(deskripsi_kategori, "deskripsi_kategori")
    # Gabungkan deskripsi (jika ada)
    if deskripsi_kategori:
        text_kategori = str(
            f"Kategori dominan: {', '.join(deskripsi_kategori)}<>Link:({','.join(masukKekatagori)})"
        )
    else:
        text_kategori = str("Belum ada kategori dominan yang terdeteksi.")

    # Optional: logging
    debugProses(
        {
            "kategori_teratas": kategori_teratas,
            "text_kategori": text_kategori,
        }
    )

    return text_kategori


async def hitung_rata_rata(data_bobot: list) -> float:
    if not data_bobot:
        return 0.0

    total_skor = sum(item["skor"] for item in data_bobot)
    rata_rata = total_skor / len(data_bobot)

    return round(rata_rata, 2)  # bulatkan ke 2 desimal jika perlu


def hitung_bobot_waktu(unix_review: int, waktu_sekarang: int):
    selisih_detik = waktu_sekarang - unix_review
    minggu = selisih_detik // (60 * 60 * 24 * 7)

    if minggu < 1:
        return 6
    elif minggu < 2:
        return 5
    elif minggu < 4:
        return 4
    elif minggu < 8:
        return 2
    else:
        return 1


def cari_bobot_katagori(kode, list_katagori):
    for item in list_katagori:
        if item["code"] == kode:
            return item["bobot"]
    return 1


async def algoritma_WDM_Review(data_review: list[reviewWDMScema], katagori: list):
    waktuSekarang = int(time())
    hasil = []

    for review in data_review:
        # print({"id": review.id})
        skor = 0

        # 1. Tambahan respond toko 1
        tambahan_respond = 1
        # print({"tambahan_respond": tambahan_respond})

        # 2. Bobot waktu (dikali 2)
        bobot_waktu = hitung_bobot_waktu(review.review_create, waktuSekarang) * 2
        # print({"bobot_waktu": bobot_waktu})

        # 3. Tambahan jika ada gambar/video
        tambahan_gambar = 3 if review.review_hasImgVid else 0
        # print({"tambahan_gambar": tambahan_gambar})

        # 4. Bobot kategori (dikali 4)
        bobot_kategori = cari_bobot_katagori(review.review_tergatagorikan, katagori) * 4
        # print({"bobot_kategori": bobot_kategori})

        # 5. Tambahan jika user tidak anonim
        tambahan_anon = 0 if review.user_isAnon else 5
        # print({"tambahan_anon": tambahan_anon})

        # Total skor
        skor = (
            tambahan_respond
            + bobot_waktu
            + tambahan_gambar
            + bobot_kategori
            + tambahan_anon
        )
        # print({"id": review.id, "skor": skor})

        hasil.append({"id": review.id, "skor": skor})

    return hasil


async def algoritma_WDM_produk(
    data_bintang,
    rata2bobot: float,
    data_katagori: list,
    data_review: list[reviewWDMScema],
    apakah_sepi: bool = False,
) -> tuple[str, str]:
    # Ubah list ke dict agar mudah akses
    data_bintang = json.loads(data_bintang)
    bintang = {item["rate"]: item["totalReviews"] for item in data_bintang}

    b1 = bintang.get(1, 0)
    b2 = bintang.get(2, 0)
    b3 = bintang.get(3, 0)

    skor = 0.0

    # 1. rating 1 > 3
    if b1 > b3:
        skor += 5.0

    # 2. rating 2>3
    if b2 > b3:
        skor += 4.0

    # 3. rating 1>2
    if b1 > b2:
        skor += 3.0

    # 4. rata2Bobot review
    skor += rata2bobot * 2.0

    # 5. apakah sepi
    if apakah_sepi:
        skor += 2.0  # perhtungan sepi

    # 6. Cek apakah Memilik Review
    # cek apakah ada review ?
    # bila len data_review hanya ada 1 maka cek apakah ada id 0
    # bila terdeteksi review memiliki id 0
    no_Reviews: bool = False
    if len(data_review) == 1 and str(data_review[0].id) == "0":
        no_Reviews = True

    # =====================
    # 📄 Gabungkan hasil akhir
    # =====================
    rekom_text = (
        get_rekomendasi_text(skor, no_Reviews)
        + "<>"
        + get_katagori_domain(data_review, data_katagori)
    )

    # Optional: logging
    debugProses(
        {
            "skor": skor,
            "no_Reviews": no_Reviews,
        }
    )

    return str(skor), str(rekom_text)
