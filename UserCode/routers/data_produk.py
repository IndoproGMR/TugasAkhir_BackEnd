from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import review_Prosesing, stat_crud
from UserCode.modelsData.modelsSchemas import stat_review

from .baseRouter import *  # noqa: F403

router = APIRouter(  # noqa: F405
    prefix="/api/v1/produk",
    tags=["produk"],
)


@router.get("/perProduk/{banyakData}")
def reviewPerProduk(banyakData: int, db: Session = Depends(get_db)):  # noqa: F405
    return {"data": review_Prosesing.semuaReviewPerProduk(db, banyakData)}


@router.get("/latest/{banyakData}")
def reviewTerbaru(banyakData: int, db: Session = Depends(get_db)):  # noqa: F405
    data = stat_crud.latest_reviews(db, banyakData)

    result = []
    for item in data:
        # debugProses(f"data Item: {item.link_akses}")
        review = stat_review.produk_componnet(
            link_akses=str(item.link_akses),
            thumbnail="http://localhost:8000/asset/img/test_img.png",
            # thumbnail=item.thumbnail or "http://localhost:8000/asset/img/test_img.png",
            produk_link=item.produk_link or str("sedang dalam proses"),  # pyright: ignore[reportArgumentType]
            produk_name=item.produk_name or str("sedang dalam proses"),  # pyright: ignore[reportArgumentType]
            produk_toko=item.produk_toko or str("sedang dalam proses"),  # pyright: ignore[reportArgumentType]
            produk_harga=(
                str(item.produk_harga)
                if item.produk_harga is not None
                else "belum siap"
            ),
            rekomendasi_text=item.rekomendasi_text or str("Z_Z_0"),  # pyright: ignore[reportArgumentType]
            req_update=str(item.req_update),
            produk_rating=str(item.produk_rating),
        )
        result.append(review)

    # debugProses(data)
    return {"data": result}


@router.get("/{kodeAkses}")
async def Dataproduk(kodeAkses: str, db: Session = Depends(get_db)):  # noqa: F405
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


@router.post("/update/survai")
def update_survai(
    dataInput: stat_review.update_survai_produk, db: Session = Depends(get_db)
):  # noqa: F405
    # debugProses(dataInput)

    try:
        review_Prosesing.update_survai(
            db, str(dataInput.dataSurvai), dataInput.produk_id
        )
        return {"status": 1}
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"status": 0}
        # raise HTTPException(status_code=404, detail={"status": 0})
