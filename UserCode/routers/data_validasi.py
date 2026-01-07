from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import review_Prosesing
from UserCode.modelsData.modelsSchemas.stat_review import (
    revalidasi_Review,
    validasi_Produk,
    validasi_Review,
)
from UserCode.routers.prosesing_text import ProsesWDM

from .baseRouter import *  # noqa: F403

router = APIRouter(  # noqa: F405
    prefix="/api/v1/validasi",
    tags=["validasi"],
)


@router.get("/produkNeedValidasi/produk")
def produkNeedValidasi(db: Session = Depends(get_db)):  # noqa: F405
    data = review_Prosesing.semua_produkPerluValidasi(db)
    return {"data": data}


@router.get("/produkNeedValidasi/review")
def produkNeedValidasiReview(produk_id: str, db: Session = Depends(get_db)):  # noqa: F405
    data = review_Prosesing.semua_reviewPerProdukbyProdukID(db, produk_id)
    return {"data": data}


@router.post("/review")
def validasireview(dataInput: validasi_Review, db: Session = Depends(get_db)):  # noqa: F405
    # debugProses(str(dataInput))

    # return
    try:
        review_Prosesing.update_validasiReview(db, dataInput)
        return {"status": 1}
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"status": 0}


@router.post("/produk")
async def validasiproduk(dataInput: validasi_Produk, db: Session = Depends(get_db)):  # noqa: F405
    # debugProses(str(dataInput))

    try:
        review_Prosesing.update_validasiProduk(db, dataInput)

        await ProsesWDM(2, db)

        return {"status": 1}
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"status": 0}

    # return {"message": "hello world"}


@router.post("/revalidasi/review")
def fuck_validasireview(dataInput: revalidasi_Review, db: Session = Depends(get_db)):  # noqa: F405
    # debugProses(str(dataInput))

    # return
    try:
        review_Prosesing.update_upsValidasiReview(db, dataInput)
        return {"status": 1}
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"status": 0}

    # return {"message": "hello world"}
