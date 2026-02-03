from sqlalchemy import desc
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsTable import review_rating


def latest_reviews(db: Session, jumlah: int = 10):
    data = (
        db.query(review_rating.index_review_table)
        .order_by(desc(review_rating.index_review_table.req_create))
        .limit(jumlah)
        .all()
    )

    return data


def count_total(db: Session) -> tuple[int, int]:
    review = db.query(review_rating.review_table).count()
    produk = db.query(review_rating.index_review_table).count()
    return review, produk


def count_Done(db: Session) -> tuple[tuple[int, int], int]:
    reviewOProduk = (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.review_status == 4)
        .count()
    )
    reviewWProduk = (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.review_status == 5)
        .count()
    )
    produk = (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.produk_status == 7)
        .count()
    )

    return (reviewWProduk, reviewOProduk), produk


def count_Produk_NeedScraping(db: Session):
    return (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.produk_status.in_([0, 1, 2, 3]))
        .count()
    )


def count_review_NeedStemming(db: Session):
    return (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.review_status == 0)
        .count()
    )


def count_review_NeedValidasi(db: Session):
    return (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.review_status == 3)
        .count()
    )


def count_NeedValidasi(db: Session) -> tuple[int, int]:
    review = (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.review_status == 3)
        .count()
    )
    produk = (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.produk_status == 5)
        .count()
    )

    return review, produk


def count_NeedHitungWDM(db: Session):
    return (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.produk_status == 4)
        .count()
    )


def dataProduk(db: Session, kodeAkses: str):
    data = (
        db.query(review_rating.index_review_table, review_rating.topic_table)
        .filter(review_rating.index_review_table.link_akses == kodeAkses)
        .join(
            review_rating.topic_table,
            review_rating.index_review_table.produk_id
            == review_rating.topic_table.produk_id,
        )
        .first()
    )

    if data is None:
        return {
            "link_akses": "-",
            "thumbnail": "http://localhost:8000/asset/img/test_img.png",
            "produk_link": "#",
            "produk_name": "-",
            "produk_toko": "-",
            "produk_harga": "?",
            "produk_rating": "0",
            "rekomendasi_text": "z0",
            "req_update": "0",
            "totalRating_valid": "0",
            "totalRating_full": "0",
            "kredibitasProduk": "0",
            "produk_id": "0",
            "tervalidasi": "0",
            "dataSurvai": "{}",
        }, str(0)

    index_data, topic_data = data

    result = {
        "link_akses": str(index_data.link_akses),
        "thumbnail": str(index_data.thumbnail),
        "produk_link": str(index_data.produk_link),
        "produk_name": str(index_data.produk_name),
        "produk_toko": str(index_data.produk_toko),
        "produk_harga": str(index_data.produk_harga),
        "produk_rating": str(index_data.produk_rating),
        "rekomendasi_text": str(index_data.rekomendasi_text),
        "req_update": str(
            index_data.req_update.isoformat() if index_data.req_update else None
        ),
        "totalRating_valid": str(topic_data.totalRating_valid),
        "totalRating_full": str(topic_data.totalRating_full),
        "kredibitasProduk": str(index_data.produk_kredibilitas),
        "produk_id": str(index_data.produk_id),
        "tervalidasi": str(1 if index_data.produk_status == 7 else 0),
        "dataSurvai": str(index_data.dataSurvai),
    }

    return result, str(index_data.produk_id)


def dataProduk_review(db: Session, produkId: str):
    data = (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.produk_id == produkId)
        .order_by(review_rating.review_table.review_create.desc())
        .all()
    )

    result = []
    for item in data:
        result.append(
            {
                "review_msg": str(item.review_msg or ""),
                "review_msg_steaming": str(item.review_msg_steaming or ""),
                "review_response": str(item.review_response or ""),
                "review_rating": str(item.review_rating or "0"),
                "review_totalLike": str(item.review_totalLike or "0"),
                "user_isAnon": str(item.user_isAnon),  # True/False jadi "True"/"False"
                "user_fullName": str(item.user_fullName or ""),
                "review_create": str(item.review_create),  # Jika timestamp (int)
                "review_tergatagorikan": str(item.review_tergatagorikan or ""),
                "review_skor": str(item.review_kredibilitas),
                "review_id": str(item.review_id),
            }
        )

    return result


def dataProduk_review45(db: Session, produkId: str):
    data = (
        db.query(review_rating.tamp_review_table)
        .filter(review_rating.tamp_review_table.produk_id == produkId)
        .order_by(review_rating.tamp_review_table.review_create.desc())
        .all()
    )

    result = []
    for item in data:
        result.append(
            {
                "review_msg": str(item.review_msg or ""),
                "review_response": str(item.review_response or ""),
                "review_rating": str(item.review_rating or "0"),
                "review_totalLike": str(item.review_totalLike or "0"),
                "user_isAnon": str(item.user_isAnon),  # True/False jadi "True"/"False"
                "user_fullName": str(item.user_fullName or ""),
                "review_create": str(item.review_create),  # Jika timestamp (int)
                "review_id": str(item.review_id),
            }
        )

    return result


def dataReviewByID(db: Session, reviewID: str) -> review_rating.review_table:
    return (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.review_id == reviewID)
        .first()
    )


def getAksesLinkByID(db: Session, produkID: str) -> str | None:
    return (
        db.query(review_rating.index_review_table.link_akses)
        .filter(review_rating.index_review_table.produk_id == produkID)
        .scalar()
    )
