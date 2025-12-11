import base64
import json

from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import stat_crud
from UserCode.modelsData.modelsSchemas import stat_review

from .baseRouter import *

router = APIRouter(
    prefix="/api/v1/stat",
    tags=["Stat"],
)

# banyak data
# banyak data yang telah di proses


# @router.get("/latest/{banyakData}")
# def latest_review(banyakData: int, db: Session = Depends(get_db)):
#     data = stat_crud.latest_reviews(db, banyakData)

#     result = []
#     for item in data:
#         # debugProses(f"data Item: {item.link_akses}")
#         review = stat_review.produk_componnet(
#             link_akses=str(item.link_akses),
#             thumbnail="http://localhost:8000/asset/img/test_img.png",
#             # thumbnail=item.thumbnail or "http://localhost:8000/asset/img/test_img.png",
#             produk_link=item.produk_link or "sedang dalam proses",
#             produk_name=item.produk_name or "sedang dalam proses",
#             produk_harga=(
#                 str(item.produk_harga)
#                 if item.produk_harga is not None
#                 else "belum siap"
#             ),
#             rekomendasi_text=item.rekomendasi_text or "Z_Z_0",
#             req_update=str(item.req_update),
#             produk_rating=str(item.produk_rating),
#         )
#         result.append(review)

#     # debugProses(data)
#     return {"data": result}


@router.get("/banyak-data")
def banyakdata(db: Session = Depends(get_db)):
    data = stat_crud.count_Produk_total(db)

    return {"data": data}


@router.get("/banyak-selesai")
def banyakorangTerbantu(db: Session = Depends(get_db)):
    data = stat_crud.count_Produk_Done(db)

    return {"data": data}


@router.get("/produkdata/{kodeAkses}")
async def Dataproduk(kodeAkses: str, db: Session = Depends(get_db)):
    # debugProses(f"kodeAkses produk: {kodeAkses}")

    # key = f"Produk_{kodeAkses}"

    # dataCache = await cache_manager.get(key)

    # if dataCache:
    #     debugProses("cache hit")
    #     # decode base64 -> json -> dict
    #     decoded = base64.b64decode(dataCache).decode("utf-8")
    #     return {"data": json.loads(decoded)}

    # debugProses("cache miss")

    dataIndex, produk_id = stat_crud.dataProduk(db, kodeAkses)
    dataReview = stat_crud.dataProduk_review(db, produk_id)
    dataReview45 = stat_crud.dataProduk_review45(db, produk_id)

    dataRespon = {"index": dataIndex, "review": dataReview, "review45": dataReview45}

    # json_str = json.dumps(dataRespon, ensure_ascii=False)
    # dataBase64 = base64.b64encode(json_str.encode("utf-8")).decode("utf-8")

    # await cache_manager.add(key, dataBase64, 120)

    return {"data": dataRespon}

    # return {
    #     "data": {"index": dataIndex, "review": dataReview, "review45": dataReview45}
    # }
