from APP.config.manager.sqlmanager import Base
from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Double,
    Integer,
    SmallInteger,
    String,
    Text,
)
from sqlalchemy.sql import func


class index_review_table(Base):
    __tablename__ = "index_review"

    id = Column(Integer, primary_key=True, autoincrement=True)

    link_akses = Column(Text, index=True)
    # link_akses = Column(String(64), index=True)

    thumbnail = Column(Text)
    # user mengirim link dari tokopedia
    produk_link = Column(Text, index=True)
    # produk_hash = Column(String(64), index=True)

    # produk informasi dari req ke tokopedia
    produk_id = Column(String(255), nullable=True, index=True)
    produk_idToko = Column(String(255), nullable=True, index=True)

    produk_name = Column(Text, nullable=True)
    produk_toko = Column(Text, nullable=True)
    produk_harga = Column(BigInteger, nullable=True)
    produk_rating = Column(Double, nullable=True)

    req_create = Column(DateTime, server_default=func.now())
    req_update = Column(DateTime, onupdate=func.now())

    # apa yang user dapat lihat dari webside
    totalReview = Column(Integer, default=0)
    produk_status = Column(SmallInteger, default=0)
    rekomendasi_text = Column(Text, default="Belum Siap")
    produk_kredibilitas = Column(String(255), default="0")
    dataSurvai = Column(Text, default="{}")


class review_table(Base):
    __tablename__ = "per_review"

    id = Column(Integer, primary_key=True, autoincrement=True)

    produk_id = Column(String(255))
    review_id = Column(Text)

    # Text review
    review_msg = Column(Text, nullable=True)
    review_response = Column(Text, nullable=True)

    review_rating = Column(Double)
    review_badRating = Column(Text)
    review_totalLike = Column(Integer)
    review_hasImgVid = Column(Boolean, default=False)
    review_variantName = Column(Text, nullable=True)

    user_isAnon = Column(Boolean, default=True, index=True)
    user_fullName = Column(Text, nullable=True)
    user_stat_id = Column(String(255), nullable=True)
    user_stat_totalFullReview = Column(Integer, nullable=True)
    user_stat_totalLike = Column(Integer, nullable=True)

    review_create = Column(Integer, index=True)

    # prossing review
    review_tergatagorikan = Column(String(5), default="Z_Z_0")
    review_msg_steaming = Column(Text, nullable=True)
    review_kredibilitas = Column(Integer, default=0)
    review_status = Column(Integer, default=0)
    review_isSteamingValid = Column(Integer, default=0)


class tamp_review_table(Base):
    __tablename__ = "per_review_tamp"

    id = Column(Integer, primary_key=True, autoincrement=True)

    produk_id = Column(String(255))
    review_id = Column(Text)

    # Text review
    review_msg = Column(Text, nullable=True)
    review_response = Column(Text, nullable=True)

    review_rating = Column(Double)
    review_badRating = Column(Text)
    review_totalLike = Column(Integer)
    review_hasImgVid = Column(Boolean, default=False)
    review_variantName = Column(Text, nullable=True)

    user_isAnon = Column(Boolean, default=True, index=True)
    user_fullName = Column(Text, nullable=True)
    user_stat_id = Column(String(255), nullable=True)
    user_stat_totalFullReview = Column(Integer, nullable=True)
    user_stat_totalLike = Column(Integer, nullable=True)

    review_create = Column(Integer, index=True)


class topic_table(Base):
    __tablename__ = "per_topic_produk"

    id = Column(Integer, primary_key=True, autoincrement=True)

    produk_id = Column(String(255))
    produk_rating = Column(Double, nullable=True)

    # valid = yang di simpan oleh tokopedia
    # bisa gabungan antara text dan foto/video
    # full = yang memiliki foto atau video dan text dalam review nya
    totalRating_valid = Column(Integer)
    totalRating_full = Column(Integer)

    ratingRate = Column(Text)

    topic_Barang = Column(Text)

    req_create = Column(DateTime, server_default=func.now())
    req_update = Column(DateTime, onupdate=func.now())


class cookieToken_table(Base):
    __tablename__ = "cookieToken"

    id = Column(Integer, primary_key=True, autoincrement=True)

    recordTime = Column(DateTime, server_default=func.now())
    base64Cookie = Column(Text)

    # maxium penggunaan cookie sekitar 5
    used = Column(SmallInteger, default=0)
    flag = Column(SmallInteger, default=0, index=True)
