from pydantic import BaseModel


class baseLink(BaseModel):
    link: str


class dariUser(baseLink):
    token: str


class inToIndexTable(BaseModel):
    id_produk: str
    id_toko: str

    produk_name: str
    produk_toko: str
    produk_harga: int


class updateIndexStep2(BaseModel):
    produk_rating: int
    totalReview: int
    produk_status: int
