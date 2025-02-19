from hashlib import sha256
from fastapi import Depends
from sqlalchemy.orm import Session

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


@router.post("/new_link")
def new_link(dataInput: new_input.dariUser, db: Session = Depends(get_db)):
    link_Hash = sha256(dataInput.link.encode()).hexdigest()

    data1 = dariUser.simpanCookieToken(db, dataInput.token)
    data2 = dariUser.simpanLinkTokopedia(db, dataInput.link, link_Hash)

    return {"message": [{"data1": data1}, {"data2": data2}], "link": link_Hash}


@router.post("/local/cekIndex")
def cekIndex_local(db: Session = Depends(get_db)):
    try:
        data = dariUser.cekIndex(db, 0)
        # print(data)
        if not data:
            return {"message": "Tidak ada yang perlu di proses"}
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
            return {"message": "tidak ada topic yang harus di cek"}
    except Exception as e:
        LogProses(f"gagal men cek Index: {e}")
        return {"message": "gagal men cek Index"}

    try:
        dataTopic = req_dataTokopedia.requests_RatingNTopics(data.produk_id)

        # debugProses(dataTopic)

    except Exception as e:
        LogProses(f"gagal mendapatkan topic:{e}")

    try:
        result = dariUser.simpanTopic(db, data.produk_id, dataTopic)
        result2 = dariUser.updateIndex_Step2(db, data.produk_id, dataTopic)

        return {"message": "berhasil menyimpan topic"}
    except Exception as e:
        LogProses(f"Gagal menyimpan topic: {e}")
        return {"message": "gagal menyimpan topic"}


@router.post("/local/cekReview_123")
def cekReview_local(db: Session = Depends(get_db)):
    try:
        data = dariUser.cekIndex(db, 2)
        if not data:
            return {"message": "tidak ada topic yang harus di cek"}
    except Exception as e:
        LogProses(f"gagal men cek Index: {e}")
        return {"message": "gagal men cek Index"}

    try:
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
            return {"message": "tidak ada topic yang harus di cek"}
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

        return {"message": "berhasil menyimpan semua review"}
    except Exception as e:
        LogProses(f"gagal menyimpan review: {e}")
        return {"message": "gagal menyimpan review"}


@router.get("/local/prosesReview")
def prosesReview():

    return {"message": "hello world"}
