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

    # print(data1)
    # print(data2)

    return {"message": [{"data1": data1}, {"data2": data2}], "link": link_Hash}


@router.post("/local/cekIndex")
def cekIndex_local(db: Session = Depends(get_db)):
    data = dariUser.cekIndex(db)

    if not data:
        return {"message": "Tidak ada yang perlu di proses"}

    # id_produk, id_toko, produk_name, produk_toko, produk_harga, response = (
    # req_dataTokopedia.requests_indexBarang(data.produk_link)
    # )

    datastep1 = new_input.inToIndexTable

    datastep1.id_produk = "123"
    datastep1.id_toko = "456"
    datastep1.produk_harga = 10000
    datastep1.produk_name = "asd"
    datastep1.produk_toko = "qwe"

    # data2 = dariUser.simpanIndex(db, data.link_akses, datastep1)

    # print(data.id)
    return {"message": data}


@router.post("/local/cekTopic")
def cekTopic_local(db: Session = Depends(get_db)):

    return {"message": "hello world"}


@router.post("/local/cekReview")
def cekReview_local(db: Session = Depends(get_db)):

    return {"message": "hello world"}


@router.get("/test/reqIndex")
async def test_reqIndex(link: str):
    id_produk, id_toko, produk_name, produk_toko, produk_harga, response = (
        req_dataTokopedia.requests_indexBarang(link)
    )

    aaaa = f"""
id_produk:{id_produk}
id_toko: {id_toko}
produk_name: {produk_name}
produk_toko: {produk_toko}
produk_harga: {produk_harga}

response: {response.json()}
"""

    print(aaaa)

    return {"message": response.json()}


@router.post("/test/reqTopic")
async def test_reqTopic(produkID: str):
    data = req_dataTokopedia.requests_RatingNTopics(produkID).json()
    print(data)
    return {"message": data}


@router.post("/test/reqReview")
async def test_reqReview(produkID: str):
    data = req_dataTokopedia.requests_ReviewBarang(produkID, 50).json()
    print(data)
    return {"message": data}
