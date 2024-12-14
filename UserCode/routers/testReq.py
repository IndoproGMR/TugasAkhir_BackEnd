from hashlib import sha256
from fastapi import Depends
from sqlalchemy.orm import Session

from .baseRouter import *

from UserCode.globalFunction import req_dataTokopedia
from UserCode.modelsData.modelsSchemas import new_input
from UserCode.modelsData.modelsTable import review_rating
from UserCode.modelsData.modelsCRUD import dariUser


router = APIRouter(
    prefix="/test",
    tags=["test"],
)


@router.get("/test/reqIndex")
async def test_reqIndex(link: str):
    response = req_dataTokopedia.requests_indexBarang(link)

    # debugProses(response)

    #     aaaa = f"""
    # id_produk:{id_produk}
    # id_toko: {id_toko}
    # produk_name: {produk_name}
    # produk_toko: {produk_toko}
    # produk_harga: {produk_harga}
    #
    # response: {response.json()}
    # """

    # print(aaaa)

    return {"message": response}


@router.post("/test/reqTopic")
async def test_reqTopic(produkID: str):
    data = req_dataTokopedia.requests_RatingNTopics(produkID)
    debugProses(data)
    # print(data)
    return {"message": "asd"}


@router.post("/test/reqReview")
async def test_reqReview(produkID: str):
    data = req_dataTokopedia.requests_ReviewBarang(produkID, 50)
    debugProses(list(data))

    # print(data)
    return {"message": data}
