from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import stat_crud

from .baseRouter import *  # noqa: F403

router = APIRouter(  # noqa: F405
    prefix="/api/v1/stat",
    tags=["Stat"],
)


@router.get("/banyak-data")
def banyakdata(db: Session = Depends(get_db)):  # noqa: F405
    data = stat_crud.count_Produk_total(db)

    return {"data": data}


@router.get("/banyak-selesai")
def banyakorangTerbantu(db: Session = Depends(get_db)):  # noqa: F405
    data = stat_crud.count_Produk_Done(db)

    return {"data": data}
