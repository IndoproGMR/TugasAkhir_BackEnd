from operator import or_
from typing import List

# from APP.config.log import debugProses
from sqlalchemy import and_
from UserCode.modelsData.modelsSchemas import new_input
from UserCode.modelsData.modelsTable import dataSurvai, review_rating

# from UserCode.modelsData.modelsTable.dataSurvai import SurvaiRaw
from .baseCrud import Session


def simpanCookieToken(db: Session, cookieToken: str):
    dataCookie = (
        db.query(review_rating.cookieToken_table)
        .filter(review_rating.cookieToken_table.base64Cookie == cookieToken)
        .first()
    )

    if not dataCookie:
        dataCookie = review_rating.cookieToken_table(base64Cookie=cookieToken)
        db.add(dataCookie)
    try:
        db.commit()
    except Exception as e:
        raise e


def simpanLinkTokopedia(db: Session, link: str, link_hash: str):
    linkDB = (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.link_akses == link_hash)
        .first()
    )
    if linkDB:
        return "sudah ada"

    dataLink = review_rating.index_review_table(produk_link=link, link_akses=link_hash)

    db.add(dataLink)
    db.commit()
    db.refresh(dataLink)
    return "sudah disimpan"


def simpanIndex(db: Session, link_hash: str, dataIndex: new_input.inToIndexTable):
    linkDB = (
        db.query(review_rating.index_review_table)
        .with_for_update()
        .filter(review_rating.index_review_table.link_akses == link_hash)
        .one()
    )

    if linkDB:
        linkDB.produk_id = dataIndex.id_produk  # type: ignore[assignment]
        linkDB.produk_idToko = dataIndex.id_toko  # type: ignore[assignment]

        linkDB.produk_name = dataIndex.produk_name  # type: ignore[assignment]
        linkDB.produk_toko = dataIndex.produk_toko  # type: ignore[assignment]

        linkDB.produk_harga = dataIndex.produk_harga  # type: ignore[assignment]
        linkDB.produk_status = 1  # type: ignore[assignment]
        linkDB.thumbnail = dataIndex.thumbnail  # type: ignore[assignment]

        db.commit()
        # db.refresh(linkDB)

        return "berhasil di simpan"


def cekIndex(db: Session, status_flag: int):
    data = (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.produk_status == status_flag)
        .with_for_update()
        .order_by(review_rating.index_review_table.req_create.asc())
        .first()
    )
    return data


def simpanTopic(db: Session, id_produk: str, dataTopic: new_input.inToTopicTable):
    # debugProses(dataTopic)

    # return ""

    existing_topic = (
        db.query(review_rating.topic_table)
        .filter(review_rating.topic_table.produk_id == id_produk)
        .with_for_update()
        .first()
    )

    if existing_topic:
        # Update data yang ada
        existing_topic.produk_rating = dataTopic.produk_rating  # type: ignore[assignment]
        existing_topic.totalRating_valid = dataTopic.totalRating_valid  # type: ignore[assignment]
        existing_topic.totalRating_full = dataTopic.totalRating_full  # type: ignore[assignment]
        existing_topic.ratingRate = dataTopic.ratingRate  # type: ignore[assignment]
        existing_topic.topic_Barang = dataTopic.topic_Barang  # type: ignore[assignment]
        # debugProses(existing_topic)
    else:
        # Tambahkan data baru
        new_topic = review_rating.topic_table(
            produk_id=id_produk,
            produk_rating=dataTopic.produk_rating,
            totalRating_valid=dataTopic.totalRating_valid,
            totalRating_full=dataTopic.totalRating_full,
            ratingRate=dataTopic.ratingRate,
            topic_Barang=dataTopic.topic_Barang,
        )
        # debugProses(new_topic.ratingRate)
        db.add(new_topic)
    try:
        db.commit()

        # return "Berhasil menyimpan topic"
        # pass
    except Exception as e:
        raise e
    # db.commit()

    # return "gagal menyimpan data"


def updateIndex_Step2(db: Session, id_produk: str, dataIndex: new_input.inToTopicTable):
    dataID = (
        db.query(review_rating.index_review_table)
        .with_for_update()
        .filter(
            and_(
                review_rating.index_review_table.produk_id == id_produk,
                review_rating.index_review_table.produk_status == 1,
            )
        )
        .one()
    )

    if dataID:
        dataID.produk_rating = dataIndex.produk_rating  # type: ignore[assignment]
        dataID.totalReview = dataIndex.totalRating_valid  # type: ignore[assignment]
        dataID.produk_status = 2  # type: ignore[assignment]
        db.commit()
        db.refresh(dataID)

        return "berhasil update index"
    return "tidak ada index yang harus di update"


def simpanReviewBarang(db: Session, reviews: List[new_input.inToReviewTable]):
    # debugProses(reviews)
    for review in reviews:
        # debugProses(review.review_rating)
        existing_review = (
            db.query(review_rating.review_table)
            .filter(review_rating.review_table.review_id == review.review_id)
            .first()
        )

        if existing_review:
            # Update data review jika sudah ada
            existing_review.review_msg = review.review_msg  # type: ignore[assignment]
            existing_review.review_response = review.review_response  # type: ignore[assignment]
            existing_review.review_rating = review.review_rating  # type: ignore[assignment]
            existing_review.review_badRating = review.review_badRating  # type: ignore[assignment]
            existing_review.review_totalLike = review.review_totalLike  # type: ignore[assignment]
            existing_review.review_hasImgVid = review.review_hasImgVid  # type: ignore[assignment]
            existing_review.review_variantName = review.review_variantName  # type: ignore[assignment]
            existing_review.user_isAnon = review.user_isAnon  # type: ignore[assignment]
            existing_review.user_fullName = review.user_fullName  # type: ignore[assignment]
            existing_review.user_stat_id = review.user_stat_id  # type: ignore[assignment]
            existing_review.user_stat_totalFullReview = review.user_stat_totalFullReview  # type: ignore[assignment]
            existing_review.user_stat_totalLike = review.user_stat_totalLike  # type: ignore[assignment]
            existing_review.review_create = review.review_create  # type: ignore[assignment]
        else:
            # Tambahkan data review baru
            new_review = review_rating.review_table(
                produk_id=review.produk_id,
                review_id=review.review_id,
                review_msg=review.review_msg,
                review_response=review.review_response,
                review_rating=review.review_rating,
                review_badRating=review.review_badRating,
                review_totalLike=review.review_totalLike,
                review_hasImgVid=review.review_hasImgVid,
                review_variantName=review.review_variantName,
                user_isAnon=review.user_isAnon,
                user_fullName=review.user_fullName,
                user_stat_id=review.user_stat_id,
                user_stat_totalFullReview=review.user_stat_totalFullReview,
                user_stat_totalLike=review.user_stat_totalLike,
                review_create=review.review_create,
            )
            # debugProses(new_review.review_id)
            db.add(new_review)
    try:
        db.commit()

        # return "Berhasil menyimpan semua review"
    except Exception as e:
        raise e
        # return "gagal menyimpan semua review"
    # db.commit()


def updateIndex_Step3(db: Session, id_produk: str):
    dataID = (
        db.query(review_rating.index_review_table)
        .with_for_update()
        .filter(
            and_(
                review_rating.index_review_table.produk_id == id_produk,
                review_rating.index_review_table.produk_status == 2,
            )
        )
        .one()
    )

    if dataID:
        dataID.produk_status = 3  # type: ignore[assignment]
        try:
            db.commit()
            db.refresh(dataID)
            # return "berhasil update index"
        except Exception as e:
            raise e

        # return "tidak ada index yang harus di update"


def simpanReviewBarang_temp(db: Session, reviews: List[new_input.inToReviewTable]):
    # debugProses(reviews)
    for review in reviews:
        # debugProses(review.review_rating)
        existing_review = (
            db.query(review_rating.tamp_review_table)
            .filter(review_rating.tamp_review_table.review_id == review.review_id)
            .first()
        )

        if existing_review:
            # Update data review jika sudah ada
            existing_review.review_msg = review.review_msg  # type: ignore[assignment]
            existing_review.review_response = review.review_response  # type: ignore[assignment]
            existing_review.review_rating = review.review_rating  # type: ignore[assignment]
            existing_review.review_badRating = review.review_badRating  # type: ignore[assignment]
            existing_review.review_totalLike = review.review_totalLike  # type: ignore[assignment]
            existing_review.review_hasImgVid = review.review_hasImgVid  # type: ignore[assignment]
            existing_review.review_variantName = review.review_variantName  # type: ignore[assignment]
            existing_review.user_isAnon = review.user_isAnon  # type: ignore[assignment]
            existing_review.user_fullName = review.user_fullName  # type: ignore[assignment]
            existing_review.user_stat_id = review.user_stat_id  # type: ignore[assignment]
            existing_review.user_stat_totalFullReview = review.user_stat_totalFullReview  # type: ignore[assignment]
            existing_review.user_stat_totalLike = review.user_stat_totalLike  # type: ignore[assignment]
            existing_review.review_create = review.review_create  # type: ignore[assignment]
        else:
            # Tambahkan data review baru
            new_review = review_rating.tamp_review_table(
                produk_id=review.produk_id,
                review_id=review.review_id,
                review_msg=review.review_msg,
                review_response=review.review_response,
                review_rating=review.review_rating,
                review_badRating=review.review_badRating,
                review_totalLike=review.review_totalLike,
                review_hasImgVid=review.review_hasImgVid,
                review_variantName=review.review_variantName,
                user_isAnon=review.user_isAnon,
                user_fullName=review.user_fullName,
                user_stat_id=review.user_stat_id,
                user_stat_totalFullReview=review.user_stat_totalFullReview,
                user_stat_totalLike=review.user_stat_totalLike,
                review_create=review.review_create,
            )
            # debugProses(new_review.review_id)
            db.add(new_review)
    try:
        db.commit()

        # return "Berhasil menyimpan semua review"
    except Exception as e:
        raise e
        # return "gagal menyimpan semua review"
    # db.commit()


def updateIndex_Step4(db: Session, id_produk: str):
    dataID = (
        db.query(review_rating.index_review_table)
        .with_for_update()
        .filter(
            and_(
                review_rating.index_review_table.produk_id == id_produk,
                or_(
                    review_rating.index_review_table.produk_status == 3,
                    review_rating.index_review_table.produk_status == 2,
                ),
            )
        )
        .one()
    )

    if dataID:
        dataID.produk_status = 4  # type: ignore[assignment]

        try:
            db.commit()
            db.refresh(dataID)
            # return "berhasil update index"
        except Exception as e:
            raise e
            # return "tidak ada index yang harus di update"


def simpanSurvai(db: Session, data: new_input.inToDataSurvai):
    dataraw = db.query(dataSurvai.SurvaiRaw)

    dataraw = dataSurvai.SurvaiRaw(
        visitorID=data.visitorID,
        produk_link=data.produk_link,
        dataSurai=data.dataSurvai,
    )

    db.add(dataraw)

    try:
        db.commit()
    except Exception as e:
        raise e


def dataSurvaiByVisitor(db: Session, visitorID: str) -> list[new_input.inToDataSurvai]:
    dataSurvairaw = (
        db.query(dataSurvai.SurvaiRaw)
        .filter(dataSurvai.SurvaiRaw.visitorID == visitorID)
        .all()
    )

    return [
        new_input.inToDataSurvai(
            visitorID=row.visitorID,  # type: ignore
            produk_link=row.produk_link,  # type: ignore
            dataSurvai=row.dataSurai,  # type: ignore
        )
        for row in dataSurvairaw
    ]
