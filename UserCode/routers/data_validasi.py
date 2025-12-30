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


@router.get("/produkNeedValidasi")
def produkNeedValidasi(db: Session = Depends(get_db)):  # noqa: F405
    data = review_Prosesing.semua_produkPerluValidasi(db)
    return {"data": data}


@router.get("/produkNeedValidasi/review")
def produkNeedValidasiReview(produk_id: str, db: Session = Depends(get_db)):  # noqa: F405
    data = review_Prosesing.semua_reviewPerProduk(db, produk_id)
    return {"data": data}


@router.post("/review")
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


@router.post("/produk")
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
