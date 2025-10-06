import json

from UserCode.globalFunction import NodeDefault
from .baseRouter import *
from fastapi import Depends
from sqlalchemy.orm import Session


from UserCode.modelsData.modelsTable import katagori
from UserCode.modelsData.modelsCRUD import katagorireview
from UserCode.modelsData.modelsSchemas import katagori as katagoriSchema


router = APIRouter(
    prefix="/admin/katagori",
    tags=["katagori"],
)

katagori.Base.metadata.create_all(bind=engine)


@router.get("/semuaData")
def semuaData(db: Session = Depends(get_db)):
    datakatagoti,dataCode = katagorireview.semuaKatagori(db)

    return {"katagori": datakatagoti,"semuaData":dataCode}


@router.get("/{namaKatagori}")
def katagori1an(namaKatagori: str, db: Session = Depends(get_db)):
    try:
        data = katagorireview.JsonNodeRaw(db, namaKatagori)
        return data

    except Exception as e:
        LogProses(f"gagal mengambil katagori: {e}")
        return {}


@router.patch("/saveDraf")
def saveDraf(datakatagoti: katagoriSchema.saveDraf, db: Session = Depends(get_db)):

    try:
        data = katagorireview.update_Draf(db, datakatagoti)
        return {"message": "hello"}
    except Exception as e:
        LogProses(f"gagal menyimpan update_Draf: {e}")

    return {"message": "hello world"}


@router.patch("/updateNode")
def updateNode(datakatagoti: katagoriSchema.updateNode, db: Session = Depends(get_db)):

    try:
        data = katagorireview.update_Production(db, datakatagoti)
        return {"message": "hello"}
    except Exception as e:
        LogProses(f"gagal menyimpan update_Draf: {e}")

    return {"message": "hello world"}


@router.post("/init")
def initDataKatagori(db: Session = Depends(get_db)):
    dataInit = NodeDefault.initNode()

    try:
        katagorireview.katagoriINIT(db, dataInit)
        return {"message": "berhasil menyimpan data Default Node"}
    except Exception as e:
        LogProses(f"gagal menyimpan data Default Node:{e}")
        return {"message": "gagal menyimpan data Default Node"}


@router.get("/cek/NodeProduction/{namaKatagori}")
def NodeProduction(namaKatagori: str, db: Session = Depends(get_db)):
    data = katagorireview.cekNodeProduction(db, namaKatagori)
    # print(data.dict())
    print(vars(data))

    return {"message": "hello world"}
