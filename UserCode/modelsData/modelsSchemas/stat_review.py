from pydantic import BaseModel


class produk_componnet(BaseModel):
    link_akses: str
    thumbnail: str

    produk_link: str
    produk_name: str
    produk_toko: str
    produk_harga: str

    rekomendasi_text: str
    req_update: str
    produk_rating: str


class produk_DataIndex(BaseModel):
    # index_review_table
    thumbnail: str

    produk_link: str
    produk_name: str

    produk_toko: str
    produk_harga: str
    produk_rating: str

    rekomendasi_text: str
    req_update: str
    dataSurvai: str

    # topic_table
    totalRating_valid: str
    totalRating_full: str


class produk_Review(BaseModel):
    review_msg: str
    review_response: str
    review_rating: str
    review_totalLike: str

    user_isAnon: str
    user_fullName: str
    review_create: str
    review_tergatagorikan: str


class steaming_review(BaseModel):
    id: str
    msg: str


class validasi_Review(BaseModel):
    review_id: str
    isSteamingValid: bool
    klasifikasi_code: str


class revalidasi_Review(BaseModel):
    review_id: str
    klasifikasi_code: str


class DataSurvai(BaseModel):
    dataSurvai: str


class update_survai_produk(DataSurvai):
    produk_id: str


class validasi_Produk(BaseModel):
    produk_id: str


class katagori_review(BaseModel):
    id: str
    katagoriCode: str


class reviewWDMScema(BaseModel):
    id: str
    review_create: int
    review_tergatagorikan: str
    user_isAnon: bool
    review_hasImgVid: bool
