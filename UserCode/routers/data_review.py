from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import review_Prosesing, stat_crud
from UserCode.modelsData.modelsSchemas import stat_review
from UserCode.modelsData.modelsSchemas.stat_review import (
    revalidasi_Review,
    update_survai_produk,
    validasi_Produk,
    validasi_Review,
)
from UserCode.routers.prosesing_text import ProsesWDM

from .baseRouter import *  # noqa: F403

router = APIRouter(  # noqa: F405
    prefix="/api/v1/reviews",
    tags=["Review"],
)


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


@router.get("/perProduk/{banyakData}")
def reviewPerProduk(banyakData: int, db: Session = Depends(get_db)):  # noqa: F405
    data = review_Prosesing.semuaReviewPerProduk(db, banyakData)
    # print(banyakData)
    return {"data": data}


@router.get("/produkNeedValidasi")
def produkNeedValidasi(db: Session = Depends(get_db)):  # noqa: F405
    data = review_Prosesing.semua_produkPerluValidasi(db)
    return {"data": data}


@router.get("/produkNeedValidasi/review")
def produkNeedValidasiReview(produk_id: str, db: Session = Depends(get_db)):  # noqa: F405
    data = review_Prosesing.semua_reviewPerProduk(db, produk_id)
    return {"data": data}


@router.post("/validasi/review")
def validasireview(dataInput: validasi_Review, db: Session = Depends(get_db)):  # noqa: F405
    # debugProses(str(dataInput))

    # debugProses(int(dataInput.isSteamingValid))
    # return
    try:
        review_Prosesing.update_validasiReview(db, dataInput)
        return {"status": 1}
        # data = ""
        # raise HTTPException(status_code=404, detail={"status": 0})
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"status": 0}
        # raise HTTPException(status_code=404, detail={"status": 0})

    # return {"message": "hello world"}


@router.post("/validasi/produk")
async def validasiproduk(dataInput: validasi_Produk, db: Session = Depends(get_db)):  # noqa: F405
    # debugProses(str(dataInput))

    try:
        review_Prosesing.update_validasiProduk(db, dataInput)

        # response = requests.post(
        #     f"http://localhost:8000/admin/local/prosesing/Proses_WDM/2", timeout=10
        # )
        # response.raise_for_status()

        await ProsesWDM(2, db)

        return {"status": 1}
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"status": 0}
        # raise HTTPException(status_code=404, detail={"status": 0})

    # return {"message": "hello world"}


@router.post("/revalidasi/review")
def fuck_validasireview(dataInput: revalidasi_Review, db: Session = Depends(get_db)):  # noqa: F405
    # debugProses(str(dataInput))

    # debugProses(int(dataInput.isSteamingValid))
    # return
    try:
        review_Prosesing.update_upsValidasiReview(db, dataInput)
        return {"status": 1}
        # data = ""
        # raise HTTPException(status_code=404, detail={"status": 0})
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"status": 0}
        # raise HTTPException(status_code=404, detail={"status": 0})

    # return {"message": "hello world"}


@router.post("/update/survai")
def update_survai(dataInput: update_survai_produk, db: Session = Depends(get_db)):  # noqa: F405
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


@router.get("/{reviewID}")
def fullReview(reviewID: str, db: Session = Depends(get_db)):  # noqa: F405
    try:
        return {"data": stat_crud.dataReviewByID(db, reviewID)}
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"data": {}}
