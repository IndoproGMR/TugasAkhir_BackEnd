from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import stat_crud
from UserCode.routers.baseRouter import get_db

# from .baseRouter import *  # noqa: F403

router = APIRouter(  # noqa: F405
    prefix="/api/v1/stat",
    tags=["Stat"],
)


@router.get("/dataDashboard")
def dataDashboard(db: Session = Depends(get_db)):
    total = banyakproduk(db)["data"]
    needValidasi = banyakDataPerluValidasi(db)["data"]
    doneValidasi = banyakDataSelesaiValidasi(db)["data"]
    needStemming = banyakDataPerluStemming(db)["data"]
    needScraping = banyakDataPerluScraping(db)["data"]
    needProdukHitungWDM = banyakProdukPerluDiHitungWDM(db)["data"]

    return {
        "data": {
            "total": total,
            "needValidasineedValidasi": needValidasi,
            "doneValidasi": doneValidasi,
            "produk_needScraping": needScraping,
            "review_needStemming": needStemming,
            "produk_needHitungWDM": needProdukHitungWDM,
        }
    }


@router.get("/banyak-produk")
def banyakproduk(db: Session = Depends(get_db)):  # noqa: F405
    review, produk = stat_crud.count_total(db)
    return {"data": {"review": review, "produk": produk}}


@router.get("/banyak-selesaiValidasi")
def banyakDataSelesaiValidasi(db: Session = Depends(get_db)):  # noqa: F405
    review, produk = stat_crud.count_Done(db)
    return {
        "data": {
            "review": {
                "total": (review[0] + review[1]),
                "with_produk": review[0],
                "withOut_produk": review[1],
            },
            "produk": produk,
        }
    }


@router.get("/banyak-perluScraping")
def banyakDataPerluScraping(db: Session = Depends(get_db)):
    data = stat_crud.count_Produk_NeedScraping(db)
    return {"data": data}


@router.get("/banyak-perluStemming")
def banyakDataPerluStemming(db: Session = Depends(get_db)):
    data = stat_crud.count_review_NeedStemming(db)
    return {"data": data}


@router.get("/banyak-perluValidasi")
def banyakDataPerluValidasi(db: Session = Depends(get_db)):
    review, produk = stat_crud.count_NeedValidasi(db)
    return {"data": {"review": review, "produk": produk}}


@router.get("/banyak-perluHitungWDM")
def banyakProdukPerluDiHitungWDM(db: Session = Depends(get_db)):
    data = stat_crud.count_NeedHitungWDM(db)
    return {"data": data}
