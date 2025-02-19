from hashlib import sha256
from fastapi import Depends
from sqlalchemy.orm import Session

from .baseRouter import *

from UserCode.globalFunction import req_dataTokopedia
from UserCode.modelsData.modelsSchemas import new_input
from UserCode.modelsData.modelsTable import review_rating
from UserCode.modelsData.modelsCRUD import dariUser


router = APIRouter(
    # prefix="/",
    tags=["test"],
)

@router.get("/server/get/katagori")
def givekatagori():
    return {"katagori":["katagori1","katagori2","katagori3"]}

@router.get("/server/get/save/katagori1")
def katagori1():
    
    return {"nodes":{"start":{"id":"start","name":"$$START$$","x":100,"y":100,"connections":["node_1738327142527"]},"end":{"id":"end","name":"$$END$$","x":836,"y":676,"connections":[]},"node_1738324846952":{"id":"node_1738324846952","name":"cfcev","x":237,"y":385,"connections":["node_1738327124691"]},"node_1738327124691":{"id":"node_1738327124691","name":"asege","x":548,"y":436,"connections":["end"]},"node_1738327132343":{"id":"node_1738327132343","name":"rve","x":456,"y":284,"connections":["node_1738327124691"]},"node_1738327142527":{"id":"node_1738327142527","name":"tret","x":222,"y":206,"connections":["node_1738324846952","node_1738327132343"]}},"limitWord":9}

# @router.get("/test/reqIndex")
# async def test_reqIndex(link: str):
    # response = req_dataTokopedia.requests_indexBarang(link)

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

    # return {"message": response}

#
# @router.post("/test/reqTopic")
# async def test_reqTopic(produkID: str):
#     data = req_dataTokopedia.requests_RatingNTopics(produkID)
#     debugProses(data)
#     # print(data)
#     return {"message": "asd"}
#
#
# @router.post("/test/reqReview")
# async def test_reqReview(produkID: str):
#     data = req_dataTokopedia.requests_ReviewBarang(produkID, 50)
#     debugProses(list(data))
#
#     # print(data)
#     return {"message": data}
