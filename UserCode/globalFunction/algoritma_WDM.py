# from dataclasses import asdict
import json
from time import time
from collections import Counter

# from requests.api import get

from APP.config.log import debugProses


def get_rekomendasi_text(score: float, no_Reviews: bool) -> str:
    if no_Reviews:
        return "Direkomendasikan dengan Pertimbangan.<>Produk ini belum memiliki review dengan bintang rendah (1-3), sehingga sejauh ini penilaian pengguna cenderung positif."

    if 83.0 <= score <= 88.0:
        return "Tidak Direkomendasikan.<>Produk ini memiliki skor yang sangat rendah dan sebaiknya dihindari."
    elif 47.0 <= score <= 83.0:
        return "Perlu Pertimbangan.<>Produk ini memiliki kekurangan yang signifikan di beberapa aspek, namun masih bisa dipertimbangkan jika tidak ada alternatif yang lebih baik."
    elif 25.0 <= score <= 47.0:
        return "Disarankan dengan Catatan.<>Produk ini memiliki nilai cukup baik, namun perhatikan beberapa catatan penting sebelum membeli."
    elif 0.0 <= score <= 25.0:
        return "Direkomendasikan.<>Produk ini memiliki kualitas yang sangat baik berdasarkan skor yang diberikan."
    else:
        # debugProses(score)
        # raise ValueError(
        #     "Skor tidak valid. Harap pastikan nilai skor berada antara 0 hingga 88."
        # )
        return "Skor tidak valid.<>Harap pastikan nilai skor berada antara 0 hingga 88."


def get_katagori_domain(data_review, data_katagori):
    # =====================
    # 📊 Ambil 2 kategori dominan
    # =====================
    kategori_counter = Counter(
        review["review_tergatagorikan"]
        for review in data_review
        if review.get("review_tergatagorikan") != "Z_Z_0"
    )

    # Ambil 2 kategori terbanyak
    kategori_teratas = [code for code, _ in kategori_counter.most_common(2)]

    # debugProses(kategori_teratas)

    # =====================
    # 📘 Ambil deskripsi kategori dari data_katagori
    # =====================
    deskripsi_kategori = []
    for kat_code in kategori_teratas:
        for item in data_katagori:
            if item["code"] == kat_code:
                debugProses(kat_code, "kat_code")
                debugProses(item, "item")
                deskripsi_kategori.append(
                    item.get("diskripsi")
                    # item.get("deskripsi", item.get("nama", kat_code))
                )
                break

    debugProses(deskripsi_kategori, "deskripsi_kategori")
    # Gabungkan deskripsi (jika ada)
    if deskripsi_kategori:
        text_kategori = f"Kategori dominan: {', '.join(deskripsi_kategori)}."
    else:
        text_kategori = "Belum ada kategori dominan yang terdeteksi."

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


def hitung_bobot_waktu(unix_review, waktu_sekarang):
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


async def algoritma_WDM_Review(data_review: list, katagori: list):
    waktuSekarang = int(time())
    hasil = []

    for review in data_review:
        skor = 0

        # 1. Bobot waktu (dikali 2)
        bobot_waktu = hitung_bobot_waktu(review["review_create"], waktuSekarang) * 2

        # 2. Bobot kategori (dikali 4)
        bobot_kategori = (
            cari_bobot_katagori(review["review_tergatagorikan"], katagori) * 4
        )

        # 3. Tambahan jika user tidak anonim
        tambahan_anon = 0 if review["user_isAnon"] else 5

        # 4. Tambahan jika ada gambar/video
        tambahan_gambar = 3 if review["review_hasImgVid"] else 0

        # 5. Tambahan respond toko 1
        tambahan_respond = 1

        # Total skor
        skor = (
            bobot_waktu
            + bobot_kategori
            + tambahan_anon
            + tambahan_gambar
            + tambahan_respond
        )

        hasil.append({"id": review["id"], "skor": skor})

    return hasil


async def algoritma_WDM_produk(
    data_bintang,
    rata2bobot: float,
    data_katagori: list,
    data_review: list,
    apakah_sepi: bool = False,
):

    # bila terdeteksi review memiliki id 0
    # no review = True

    # Ubah list ke dict agar mudah akses
    data_bintang = json.loads(data_bintang)
    bintang = {item["rate"]: item["totalReviews"] for item in data_bintang}

    b1 = bintang.get(1, 0)
    b2 = bintang.get(2, 0)
    b3 = bintang.get(3, 0)

    skor = 0.0

    # nomer 5,4,3
    if b1 > b3:
        skor += 5.0
    if b2 > b3:
        skor += 4.0
    if b1 > b2:
        skor += 3.0

    # nomer 2
    skor += rata2bobot * 2.0

    # nomer 1
    if apakah_sepi:
        skor += 2.0  # perhtungan sepi

    # debugProses(skor)

    # debugProses(data_review)
    # [{"id":"0","review_create":"1","review_tergatagorikan":"Z_Z_0","user_isAnon":True,"review_hasImgVid":False}]
    # cek apakah ada review ?
    # bila len data_review hanya ada 1 maka cek apakah ada id 0
    # no_Reviews = False

    no_Reviews = False
    if len(data_review) == 1 and str(data_review[0].get("id", "")) == "0":
        no_Reviews = True

    # dapatkan 2 data_katagori terbesar dari perhitungan count pada data_review (review_tergatagorikan yang bukan Z_Z_0)
    # lalu ambil diskripsi dari data_katagori berdasarkan code dari data_katagori dan data_review
    # lalu tambahkan mencajadi 1 string

    # text_rekomendasi digabung dengan get_rekomendasi_text(skor)
    # text_rekomendasi = (
    #     get_rekomendasi_text(skor, no_Reviews) + "<>"
    # )  # ditambah dari diskripsi katagori
    # katagori yang di ambil bukan dari (Z_Z_0) tapi 2 paling besar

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

    return str(skor), rekom_text

    # return str(skor), get_rekomendasi_text(skor, no_Reviews)
