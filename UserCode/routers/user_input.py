from hashlib import sha256
import json
from fastapi import Depends
import requests
from sqlalchemy.orm import Session
import ast

from .baseRouter import *

from UserCode.globalFunction import req_dataTokopedia
from UserCode.modelsData.modelsSchemas import new_input
from UserCode.modelsData.modelsTable import review_rating
from UserCode.modelsData.modelsCRUD import dariUser

review_rating.Base.metadata.create_all(bind=engine)

router = APIRouter(
    prefix="/api/v1",
    tags=["User input"],
)




import re
from fastapi import HTTPException

@router.post("/new_link")
def new_link(dataInput: new_input.dariUser, db: Session = Depends(get_db)):

    # Regex untuk memvalidasi link produk Tokopedia
    # Format: https://www.tokopedia.com/nama_toko/nama_barang
    pattern = re.compile(
        r"^https:\/\/www\.tokopedia\.com\/[a-zA-Z0-9\-_]+\/[a-zA-Z0-9\-_]+"
    )

    # Cek apakah link valid
    if not pattern.match(dataInput.link):
        raise HTTPException(
            status_code=400,
            detail="Link Tokopedia tidak valid atau menggunakan short link."
        )

    # Hapus query string (misal ?src=topads) agar hanya link utama
    formatted_link = re.sub(r"\?.*$", "", dataInput.link.strip())

    # Hash untuk identifikasi unik link
    link_Hash = sha256(formatted_link.encode()).hexdigest()

    # Simpan token & link ke DB
    respons_cookie = dariUser.simpanCookieToken(db, dataInput.token)
    respons_Link = dariUser.simpanLinkTokopedia(db, formatted_link, link_Hash)

    return {
        "data": [
            {"respons_Link": respons_Link},
            {"link_akses": link_Hash}
        ]
    }

# @router.post("/new_link")
# def new_link(dataInput: new_input.dariUser, db: Session = Depends(get_db)):
#
#     # validasi link yang di kirim oleh user
#
#     """
#     Memformat URL Tokopedia untuk mendapatkan bagian utama.
#     Contoh:
#     - Input: "https://www.tokopedia.com/nama_toko/nama_barang?query"
#     - Output: "https://www.tokopedia.com/nama_toko/nama_barang" dan harus ini
#
#     ada input link short 
#     - input: "https://www.tokopedia.com/short"
#     ini tidak bisa
#     """
#     # if(False):
#     # return {"data":[{"respons_Link":"bermasalah"},{"link_akses":"0"}]}
#
#     link_Hash = sha256(dataInput.link.encode()).hexdigest()
#
#     respons_cookie = dariUser.simpanCookieToken(db, dataInput.token)
#     respons_Link = dariUser.simpanLinkTokopedia(db, dataInput.link, link_Hash)
#
#     # debugProses(f"\nlink: {data2}\nToken: {data1}\nLinkHash: {link_Hash}")
#
#     return {"data": [{"respons_Link": respons_Link}, {"link_akses": link_Hash}]}


@router.post("/local/cekIndex")
def cekIndex_local(db: Session = Depends(get_db)):
    try:
        data = dariUser.cekIndex(db, 0)
        # print(data)
        if not data:
            # return {"message": "Tidak ada yang perlu di proses"}
            return {"message": 0}
    except Exception as e:
        LogProses(f"tidak dapat memproses cek Index: {e}")
        return {"message": "tidak dapat memproses cek Index"}

    try:
        dataProduk = req_dataTokopedia.requests_indexBarang(data.produk_link)
        # print(dataProduk)
    except Exception as e:
        LogProses(f"tidak dapat memproses req ke tokopedia: {e}")

        return {"message": "tidak dapat memproses req ke tokopedia"}

    try:
        data2 = dariUser.simpanIndex(db, data.link_akses, dataProduk)
        LogProses(f"Cek Index: {data2}")
        # print(data2)
    except Exception as e:
        LogProses(f"tidak dapat memproses req ke tokopedia: {e}")
        return {"message": "tidak dapat memproses req ke tokopedia"}
    return {"message": "berhasil menyimpan index"}

    # return {"data": data, "dataProduk": dataProduk, "data2": data2}


@router.post("/local/cekTopic")
def cekTopic_local(db: Session = Depends(get_db)):
    try:
        data = dariUser.cekIndex(db, 1)
        if not data:
            # return {"message": "tidak ada topic yang harus di cek"}
            return {"message": 0}
    except Exception as e:
        LogProses(f"gagal men cek Index: {e}")
        return {"message": "gagal men cek Topic"}

    try:
        dataTopic = req_dataTokopedia.requests_RatingNTopics(data.produk_id)

        # debugProses(dataTopic)

    except Exception as e:
        LogProses(f"gagal mendapatkan topic:{e}")

    try:
        result = dariUser.simpanTopic(db, data.produk_id, dataTopic)
        result2 = dariUser.updateIndex_Step2(db, data.produk_id, dataTopic)

        LogProses(f"Cek Topik: {result}\nUpdate Index: {result2}")

        return {"message": "berhasil menyimpan topic"}
    except Exception as e:
        LogProses(f"Gagal menyimpan topic: {e}")
        return {"message": "gagal menyimpan topic"}


@router.post("/local/cekReview_123")
def cekReview_local(db: Session = Depends(get_db)):
    try:
        data = dariUser.cekIndex(db, 2)
        if not data:
            # return {"message": "tidak ada reviewa yang harus di cek"}
            return {"message": 0}
    except Exception as e:
        LogProses(f"gagal men cek Index: {e}")
        return {"message": "gagal men cek Review"}

    try:
        if str(data.totalReview) == "0":
            debugProses(str(data.produk_id))
            dariUser.updateIndex_Step4(db, data.produk_id)
            return {"message": "tidak ada review"}

        dataReview = req_dataTokopedia.requests_ReviewBarang(
            data.produk_id, data.totalReview
        )

        # debugProses(f"dataReview {dataReview}")
    except Exception as e:
        LogProses(f"gagal mendapatkan review:{e}")

    try:
        result = dariUser.simpanReviewBarang(db, dataReview)
        result2 = dariUser.updateIndex_Step3(db, data.produk_id)

        return {"message": "berhasil menyimpan semua review"}
    except Exception as e:
        LogProses(f"gagal menyimpan review: {e}")
        return {"message": "gagal menyimpan review"}


@router.post("/local/cekReview_45")
def cekReview_local_45(db: Session = Depends(get_db)):
    try:
        data = dariUser.cekIndex(db, 3)
        if not data:
            # return {"message": "tidak ada review yang harus di cek"}
            return {"message": 0}
    except Exception as e:
        LogProses(f"gagal men cek Index: {e}")
        return {"message": "gagal men cek Index"}

    try:
        dataReview = req_dataTokopedia.requests_ReviewBarang_temp(
            data.produk_id, data.totalReview
        )

        # debugProses(f"dataReview {dataReview}")
    except Exception as e:
        LogProses(f"gagal mendapatkan review:{e}")

    try:
        result = dariUser.simpanReviewBarang_temp(db, dataReview)
        result2 = dariUser.updateIndex_Step4(db, data.produk_id)

        # response = requests.post(
        #     f"http://localhost:8000/admin/local/prosesing/Proses_WDM/1", timeout=10
        # )
        # response.raise_for_status()

        # debugProses(response)

        return {"message": "berhasil menyimpan semua review"}
    except Exception as e:
        LogProses(f"gagal menyimpan review: {e}")
        return {"message": "gagal menyimpan review"}


# @router.get("/local/prosesReview")
# async def prosesReview():
#     # raw_cache = await cache_manager.get("steamingReview")
#     # dataCache = ast.literal_eval(raw_cache)
#     # debugProses(str(dataCache))
#
#     return {"message": "hello world"}
