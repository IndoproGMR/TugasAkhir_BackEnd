import re
from hashlib import sha256

import requests
from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.globalFunction import req_dataTokopedia
from UserCode.modelsData.modelsCRUD import dariUser
from UserCode.modelsData.modelsSchemas import new_input
from UserCode.modelsData.modelsTable import review_rating

from .baseRouter import *  # type: ignore[assignment]  # noqa: F403

review_rating.Base.metadata.create_all(bind=engine)  # noqa: F405

router = APIRouter(  # noqa: F405
    prefix="/api/v1",
    tags=["User input"],
)


@router.post("/new_link")
def new_link(dataInput: new_input.dariUser, db: Session = Depends(get_db)):  # noqa: F405
    # Regex untuk memvalidasi link produk Tokopedia
    # Format: https://www.tokopedia.com/nama_toko/nama_barang
    pattern = re.compile(
        r"^https:\/\/www\.tokopedia\.com\/[a-zA-Z0-9\-_]+\/[a-zA-Z0-9\-_]+"
    )

    # Cek apakah link valid
    if not pattern.match(dataInput.link):
        raise HTTPException(
            status_code=400,
            detail="Link Tokopedia tidak valid atau menggunakan short link.",
        )

    # Hapus query string (misal ?src=topads) agar hanya link utama
    formatted_link = re.sub(r"\?.*$", "", dataInput.link.strip())

    # Hash untuk identifikasi unik link
    link_Hash = sha256(formatted_link.encode()).hexdigest()

    # Simpan token & link ke DB
    dariUser.simpanCookieToken(db, dataInput.token)
    respons_Link = dariUser.simpanLinkTokopedia(db, formatted_link, link_Hash)

    return {"data": [{"respons_Link": respons_Link}, {"link_akses": link_Hash}]}


@router.post("/local/cekIndex")
def cekIndex_local(db: Session = Depends(get_db)):  # noqa: F405
    try:
        data = dariUser.cekIndex(db, 0)
        if not data:
            return {"message": 0}
    except Exception as e:
        LogProses(f"tidak dapat memproses cek Index: {e}")
        return {"message": "tidak dapat memproses cek Index"}

    try:
        dataProduk = req_dataTokopedia.requests_indexBarang(str(data.produk_link))
    except Exception as e:
        LogProses(f"tidak dapat memproses req ke tokopedia: {e}")

        return {"message": "tidak dapat memproses req ke tokopedia"}

    try:
        data2 = dariUser.simpanIndex(db, str(data.link_akses), dataProduk)
        LogProses(f"Cek Index: {data2}")
    except Exception as e:
        LogProses(f"tidak dapat memproses req ke tokopedia: {e}")
        return {"message": "tidak dapat memproses req ke tokopedia"}
    return {"message": "someting wrong"}


@router.post("/local/cekTopic")
def cekTopic_local(db: Session = Depends(get_db)):  # noqa: F405
    try:
        data = dariUser.cekIndex(db, 1)
        if not data:
            return {"message": 0}
    except Exception as e:
        LogProses(f"gagal men cek Index: {e}")
        return {"message": "gagal men cek Topic"}

    try:
        dataTopic = req_dataTokopedia.requests_RatingNTopics(str(data.produk_id))
    except Exception as e:
        LogProses(f"gagal mendapatkan topic:{e}")
        return {"message": "tidak dapat memproses req ke tokopedia"}

    try:
        result = dariUser.simpanTopic(db, str(data.produk_id), dataTopic)
        result2 = dariUser.updateIndex_Step2(db, str(data.produk_id), dataTopic)

        LogProses(f"Cek Topik: {result}\nUpdate Index: {result2}")

        return {"message": "berhasil menyimpan topic"}
    except Exception as e:
        LogProses(f"Gagal menyimpan topic: {e}")
        return {"message": "gagal menyimpan topic"}
    return {"message": "someting wrong"}


@router.post("/local/cekReview_123")
def cekReview_local(db: Session = Depends(get_db)):  # noqa: F405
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
            dariUser.updateIndex_Step4(db, str(data.produk_id))
            return {"message": "tidak ada review"}

        dataReview = req_dataTokopedia.requests_ReviewBarang(
            str(data.produk_id),
            data.totalReview,  # type: ignore
        )

        # debugProses(f"dataReview {dataReview}")
    except Exception as e:
        LogProses(f"gagal mendapatkan review:{e}")
        return {"message": "gagal men cek Review"}

    try:
        dariUser.simpanReviewBarang(db, dataReview)
        dariUser.updateIndex_Step3(db, str(data.produk_id))

        return {"message": "berhasil menyimpan semua review"}
    except Exception as e:
        LogProses(f"gagal menyimpan review: {e}")
        return {"message": "gagal menyimpan review"}


@router.post("/local/cekReview_45")
def cekReview_local_45(db: Session = Depends(get_db)):  # noqa: F405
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
            str(data.produk_id),
            data.totalReview,  # type: ignore
        )

        # debugProses(f"dataReview {dataReview}")
    except Exception as e:
        LogProses(f"gagal mendapatkan review:{e}")

        return {"message": "gagal men cek Index"}

    try:
        dariUser.simpanReviewBarang_temp(db, dataReview)
        dariUser.updateIndex_Step4(db, str(data.produk_id))

        return {"message": "berhasil menyimpan semua review"}
    except Exception as e:
        LogProses(f"gagal menyimpan review: {e}")
        return {"message": "gagal menyimpan review"}


@router.post("/new_survai")
def new_survai(data: new_input.inToDataSurvai, db: Session = Depends(get_db)):  # noqa: F405
    try:
        dariUser.simpanSurvai(db, data)

        return {"message": "berhasil menyimpan data"}
    except Exception as e:
        LogProses(f"tidak dapat menyimpan data: {e}")
        return {"message": "tidak dapat menyimpan data"}


@router.get("/datasurvai/{visitorID}")
def datasurvai(visitorID: str, db: Session = Depends(get_db)):  # noqa: F405
    return {"data": dariUser.dataSurvaiByVisitor(db, visitorID)}


@router.get("/local/ScrapingProduk")
def ScrapingReview(db: Session = Depends(get_db)):  # noqa: F405
    try:
        # cek Index
        respond_index = cekIndex_local(db)
        LogProses(str(respond_index))
        if respond_index.get("message") != 0:
            return {"message": "cek Index Done"}

        # cek Topic
        respond_topic = cekTopic_local(db)
        LogProses(str(respond_topic))
        if respond_topic.get("message") != 0:
            return {"message": "cek Topic Done"}

        # cek review 123
        respond_review123 = cekReview_local(db)
        LogProses(str(respond_review123))
        if respond_review123.get("message") != 0:
            return {"message": "cek review 123 Done"}
        # cek review 45
        respond_review45 = cekReview_local_45(db)
        LogProses(str(respond_review45))
        if respond_review45.get("message") != 0:
            return {"message": "cek review 45 Done"}

        return {"message": "tidak ada Produk yang perlu di scraping"}

        # datarespond = req_CekIndex(db)
        # return {"message": datarespond}
    except Exception as e:
        LogProses(f"error saat req Data: {e}")
        return {"message": f"gagal dalam Scraping {e}"}


# setiap 1 menit sekali
# def req_CekIndex(db: Session = Depends(get_db)):
#     respond = cekIndex_local(db)
#     if respond.get("message") == 0:  # type: ignore
#         req_CekTopic(db)

#     # bila respond 0 maka akan lanjut ke cekTopic
#     LogProses(str(respond))
#     return respond


# setelah req_CekIndex 1 menit kemudian menjalankan cek topic
# def req_CekTopic(db: Session = Depends(get_db)):
#     respond = cekTopic_local(db)
#     if respond.get("message") == 0:  # type: ignore
#         req_CekReview_123(db)

#     # bila respond 0 maka akan lanjut ke cekReview_123
#     LogProses(str(respond))
#     return respond


# def req_CekReview_123(db: Session = Depends(get_db)):
#     respond = cekReview_local(db)
#     if respond.get("message") == 0:  # type: ignore
#         req_CekReview_45(db)

#     # bila respond 0 maka akan lanjut ke cekReview_45
#     LogProses(str(respond))
#     return respond


# def req_CekReview_45(db: Session = Depends(get_db)):
#     respond = cekReview_local_45(db)

#     LogProses(str(respond))
#     return respond
