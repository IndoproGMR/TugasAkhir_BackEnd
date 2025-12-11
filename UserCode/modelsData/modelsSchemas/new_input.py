from pydantic import BaseModel


class baseLink(BaseModel):
    link: str


class dariUser(baseLink):
    token: str


class inToIndexTable(BaseModel):
    id_produk: str
    id_toko: str

    thumbnail: str

    produk_name: str
    produk_toko: str
    produk_harga: int


class inToTopicTable(BaseModel):
    # ratingScore
    produk_rating: float

    # gabungan dari 5 detail rating review ke dalam json [{"rate":5,"totalReview":100},{"rate":4,"totalReview":90}]
    ratingRate: str

    # totalRatingTextAndImage
    totalRating_valid: int
    # totalRatingWithImage
    totalRating_full: int

    # gabungan dari 5 topic dan 2 data [{"KualitasBarang":{"rating":49,"count":60},...}]
    # untuk rating dikali 10 jadi tidak jadi 4,9 tapi jadi 49
    topic_Barang: str


class inToReviewTable(BaseModel):
    produk_id: str
    review_id: str

    # Text review
    review_msg: str
    review_response: str

    review_rating: int
    review_badRating: str
    review_totalLike: int
    review_hasImgVid: bool
    review_variantName: str

    user_isAnon: bool
    user_fullName: str
    user_stat_id: str
    user_stat_totalFullReview: int
    user_stat_totalLike: int

    # DateTime
    review_create: str


class inToDataSurvai(BaseModel):
    visitorID: str
    produk_link: str
    dataSurvai: str
