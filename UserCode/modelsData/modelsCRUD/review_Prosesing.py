from APP.config.log import debugProses
from sqlalchemy import asc, func
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsSchemas import stat_review
from UserCode.modelsData.modelsSchemas.skemaDFS import rawReview
from UserCode.modelsData.modelsTable import review_rating
from UserCode.modelsData.modelsTable.dataSurvai import WDMSurvai

# status tahapan
tahap_1_produk = 4
tahap_1_review = 2

tahap_2_produk = 6
tahap_2_review = 4


# mengambil review 1 produk_id dengan status 0
def review_status_0(db: Session):
    data = (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.review_status == "0")
        .limit(100)
        .all()
    )

    # produkID = (
    #     db.query(review_rating.review_table)
    #     .filter(review_rating.review_table.review_status == "0")
    #     .first()
    # )

    # if produkID is None:
    if data is None:
        raise Exception("tidak ada review yang perlu di steaming")

    # data = (
    #     db.query(review_rating.review_table)
    #     .filter(review_rating.review_table.produk_id == produkID.produk_id)
    #     .filter(review_rating.review_table.review_status == 0)
    #     .all()
    # )

    result = []
    for item in data:
        result.append({"id": item.review_id, "msg": item.review_msg})

    # print(result)
    # debugProses(resu)

    return result


# di crud file
async def review_update_steaming(
    db: Session, data_review: list[stat_review.steaming_review]
):
    for data in data_review:
        existing = (
            db.query(review_rating.review_table)
            .filter(review_rating.review_table.review_id == data["id"])  # type: ignore[assignment]
            .first()
        )

        if existing:
            existing.review_msg_steaming = data["msg"]  # type: ignore[assignment]
            existing.review_status = 1  # type: ignore[assignment]
        else:
            continue
        # addUpdate = review_rating.review_table(
        #     review_id=data["id"],
        #     review_msg_steaming=data['msg'],
        #     review_status=1,
        # )
        # db.merge(addUpdate)
    db.commit()
    pass


def review_status_1(db: Session):
    data_raw = (
        db.query(review_rating.review_table)
        .filter(review_rating.review_table.review_status == 1)
        .all()
    )

    data = []
    for review in data_raw:
        data.append(
            {"id": review.review_id, "msg_steaming": review.review_msg_steaming}
        )

    return data


def review_status_all(
    db: Session,
    limit: int = 1000,
    produk_id: str | None = None,
    terValidasi: bool = False,
    # isSteamingCorrenk:bool = False,
) -> list[rawReview]:
    data_db = db.query(review_rating.review_table)

    if produk_id:
        data_raw = (
            data_db.filter(review_rating.review_table.produk_id == produk_id)
            .filter(review_rating.review_table.review_status == 3)
            .all()
        )

    elif terValidasi:
        data_raw = data_db.filter(
            review_rating.review_table.review_status.in_([4, 5]),
            # review_rating.review_table.review_isSteamingValid == 1,
        ).all()

    else:
        data_raw = data_db.limit(limit).all()

    data: list[rawReview] = []

    return [
        rawReview(
            id=review.review_id,  # pyright: ignore[reportArgumentType]
            msg_steaming=review.review_msg_steaming,  # pyright: ignore[reportArgumentType]
            katagoriCode=review.review_tergatagorikan,  # pyright: ignore[reportArgumentType]
        )
        for review in data_raw
    ]

    for review in data_raw:
        data.append(
            {
                "id": review.review_id,
                "msg_steaming": review.review_msg_steaming,
                "katagoriCode": review.review_tergatagorikan,
            }
        )

    return data


async def bulk_update_kategori(db: Session, update_data: list):
    # print(update_data)

    # return
    for item in update_data:
        db.query(review_rating.review_table).filter(
            review_rating.review_table.review_id == item["id"]
        ).update(
            {
                "review_tergatagorikan": item["katagoriCode"],
                "review_status": 2,  # Update status menjadi processed
            }
        )
    db.commit()


async def force_bulk_update_kategori(db: Session, update_data: list):
    # print(update_data)

    # return
    for item in update_data:
        db.query(review_rating.review_table).filter(
            review_rating.review_table.review_id == item["id"]
        ).update(
            {
                "review_tergatagorikan": item["katagoriCode"],
                # "review_status": 2,  # Update status menjadi processed
            }
        )
    db.commit()


# WDM REVIEW
async def semua_reviewUntukWDM(
    db: Session, tahap: int
) -> tuple[list[stat_review.reviewWDMScema], str]:
    if tahap == 1:
        status_lama_review = tahap_1_review
        status_lama_produk = tahap_1_produk
    elif tahap == 2:
        status_lama_review = tahap_2_review
        status_lama_produk = tahap_2_produk
    else:
        raise ValueError(f"Tahap tidak sesuai: {tahap}")

    status_baru_review = status_lama_review + 1
    # status_baru_produk = status_lama_produk + 1

    data_produk = db.query(review_rating.index_review_table)
    data_review = db.query(review_rating.review_table)

    data_review_raw = []

    data_produkid = data_produk.filter(
        review_rating.index_review_table.produk_status == status_lama_produk
    ).first()

    debugProses(data_produkid)

    if data_produkid:
        data_review_raw = data_review.filter(
            review_rating.review_table.review_status.in_(
                [status_lama_review, status_baru_review]
            ),
            review_rating.review_table.produk_id == str(data_produkid.produk_id),
        ).all()
    else:
        raise ValueError("data produk tidak ada")

    data: list[stat_review.reviewWDMScema] = []
    if not data_review_raw:
        data.append(
            stat_review.reviewWDMScema(
                id="0",
                review_create=1,
                review_tergatagorikan="Z_Z_0",
                user_isAnon=True,
                review_hasImgVid=False,
            )
        )

    for isidata in data_review_raw:
        data.append(
            stat_review.reviewWDMScema(
                id=str(isidata.review_id),
                review_create=int(isidata.review_create),  # pyright: ignore[reportArgumentType]
                review_tergatagorikan=str(isidata.review_tergatagorikan),
                user_isAnon=bool(isidata.user_isAnon),
                review_hasImgVid=bool(isidata.review_hasImgVid),
            )
        )

    return data, str(data_produkid.produk_id)


def cek_force(db: Session, data_produkid: str):
    data = (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.produk_status.in_([5, 7]))
        .filter(review_rating.index_review_table.produk_id == data_produkid)
        .first()
    )

    return data is not None


def getAllForForceWDM(db: Session) -> list[str]:
    data = (
        db.query(review_rating.index_review_table.produk_id)
        .filter(review_rating.index_review_table.produk_status.in_([5, 7]))
        .all()
    )
    return [row[0] for row in data]


# WDM REVIEW
async def force_reviewUntukWDM(
    db: Session, data_produkid: str
) -> list[stat_review.reviewWDMScema]:
    data_review = db.query(review_rating.review_table)

    data_review_raw = []

    # debugProses(data_produkid)

    if data_produkid:
        data_review_raw = data_review.filter(
            review_rating.review_table.produk_id == data_produkid,
        ).all()
    else:
        raise ValueError("data produk tidak ada")

    data = []
    if not data_review_raw:
        data.append(
            stat_review.reviewWDMScema(
                id="0",
                review_create=1,
                review_tergatagorikan="Z_Z_0",
                user_isAnon=True,
                review_hasImgVid=False,
            )
        )

    for isidata in data_review_raw:
        data.append(
            stat_review.reviewWDMScema(
                id=str(isidata.review_id),
                review_create=int(isidata.review_create),  # pyright: ignore[reportArgumentType]
                review_tergatagorikan=str(isidata.review_tergatagorikan),
                user_isAnon=bool(isidata.user_isAnon),
                review_hasImgVid=bool(isidata.review_hasImgVid),
            )
        )

    return data


async def update_SkorKredibilitas_Review(db: Session, data: list, tahap: int):
    if tahap == 1:
        status_lama = tahap_1_review  # otomatis setelah dfs
    elif tahap == 2:
        status_lama = tahap_2_review  # setelah validasi
    else:
        raise ValueError(f"Tahap tidak sesuai: {tahap}")

    status_baru = status_lama + 1

    for item in data:
        print(item)
        review_id = item["id"]
        skor = item["skor"]

        review = (
            db.query(review_rating.review_table)
            .filter(
                review_rating.review_table.review_status.in_(
                    [status_lama, status_baru]
                ),
                review_rating.review_table.review_id == review_id,
            )
            .first()
        )

        if review:
            review.review_kredibilitas = skor
            review.review_status = status_baru  # type: ignore[assignment]

    db.commit()


async def force_update_SkorKredibilitas_Review(db: Session, data: list):
    for item in data:
        review_id = item["id"]
        skor = item["skor"]

        review = (
            db.query(review_rating.review_table)
            .filter(
                review_rating.review_table.review_id == review_id,
            )
            .first()
        )

        if review:
            review.review_kredibilitas = skor

    db.commit()


# WDM PRODUK
async def semua_produkUntukWDM(db: Session, tahap: int, produk_id: str):
    # if tahap == 1:
    #     status_lama = tahap_1_produk
    # elif tahap == 2:
    #     status_lama = tahap_2_produk
    # else:
    #     raise ValueError(f"Tahap tidak sesuai: {tahap}")

    # status_baru = status_lama + 1

    data_topic = (
        db.query(review_rating.topic_table)
        .filter(review_rating.topic_table.produk_id == produk_id)
        .first()
    )
    if data_topic is None:
        return None  # atau raise error

    return data_topic.ratingRate


# WDM PRODUK
async def force_produkUntukWDM(db: Session, produk_id: str):
    data_topic = (
        db.query(review_rating.topic_table)
        .filter(review_rating.topic_table.produk_id == produk_id)
        .first()
    )
    if data_topic is None:
        return None  # atau raise error

    return data_topic.ratingRate


async def update_SkorKredibilitas_Produk(
    db: Session, tahap: int, produk_id: str, skor: str, rekomendasi_text: str
):
    if tahap == 1:
        status_lama = tahap_1_produk
    elif tahap == 2:
        status_lama = tahap_2_produk
    else:
        raise ValueError(f"Tahap tidak sesuai: {tahap}")

    status_baru = status_lama + 1

    debugProses(skor)
    debugProses(rekomendasi_text)
    debugProses(status_baru)
    # return

    db.query(review_rating.index_review_table).filter(
        review_rating.index_review_table.produk_id == produk_id
    ).update(
        {
            "produk_kredibilitas": skor,
            "rekomendasi_text": rekomendasi_text,
            "produk_status": status_baru,
        }
    )

    db.commit()


async def force_update_SkorKredibilitas_Produk(
    db: Session, produk_id: str, skor: str, rekomendasi_text: str
):
    # return

    db.query(review_rating.index_review_table).filter(
        review_rating.index_review_table.produk_id == produk_id
    ).update(
        {
            "produk_kredibilitas": skor,
            "rekomendasi_text": rekomendasi_text,
        }
    )

    db.commit()


# Validasi
def semua_produkPerluValidasi(db: Session):
    result = (
        db.query(
            review_rating.index_review_table.produk_id,
            review_rating.index_review_table.produk_name,
            func.count(review_rating.review_table.review_id).label("banyakReview"),
        )
        .outerjoin(
            review_rating.review_table,
            (
                review_rating.index_review_table.produk_id
                == review_rating.review_table.produk_id
            )
            & (review_rating.review_table.review_status == 3),
        )
        .filter(review_rating.index_review_table.produk_status == 5)
        .group_by(
            review_rating.index_review_table.produk_id,
            review_rating.index_review_table.produk_name,
        )
        .order_by(
            asc("banyakReview"), review_rating.index_review_table.req_create.desc()
        )
        .all()
    )

    # Bentuk data hasilnya
    data = [
        {
            "produk_id": row.produk_id,
            "produk_name": row.produk_name,
            "banyakReview": row.banyakReview,
        }
        for row in result
    ]

    return data


def semua_reviewPerProdukbyProdukID(db: Session, produk_id: str):
    data_produk = (
        db.query(review_rating.index_review_table)
        .filter(
            (review_rating.index_review_table.produk_status == 5)
            & (review_rating.index_review_table.produk_id == produk_id)
        )
        .order_by(review_rating.index_review_table.req_create.desc())
        .all()
    )

    data = []

    # perProduk
    for isi in data_produk:
        reviewList = []

        # ini untuk semua review bedasarkan id produk
        data_review = (
            db.query(review_rating.review_table)
            .filter(review_rating.review_table.produk_id == isi.produk_id)
            .filter(review_rating.review_table.review_status == 3)
            .order_by(review_rating.review_table.review_create.desc())
            .all()
        )

        for isiReview in data_review:
            reviewList.append(
                {
                    "review_id": isiReview.review_id,
                    "user_isAnon": isiReview.user_isAnon,
                    "user_fullName": isiReview.user_fullName,
                    "review_create": isiReview.review_create,
                    "review_tergatagorikan": isiReview.review_tergatagorikan,
                    "review_respond": isiReview.review_response,
                    "review_msg_steaming": isiReview.review_msg_steaming,
                    "review_msg": isiReview.review_msg,
                }
            )

        # ini untuk data semuanya
        data.append(
            {
                "produk_id": isi.produk_id,
                "produk_name": isi.produk_name,
                "link_akses": isi.link_akses,
                "rekomendasi_text": isi.rekomendasi_text,
                "banyakReview": len(data_review),
                "List_review": reviewList,
            }
        )

    return data


def semua_reviewPerProduk(db: Session, banyakProduk: int):
    data_produk = (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.produk_status == 5)
        .order_by(review_rating.index_review_table.req_create.desc())
        .limit(banyakProduk)
        .all()
    )

    data = []

    # perProduk
    for isi in data_produk:
        reviewList = []

        # ini untuk semua review bedasarkan id produk
        data_review = (
            db.query(review_rating.review_table)
            .filter(review_rating.review_table.produk_id == isi.produk_id)
            .filter(review_rating.review_table.review_status == 3)
            .order_by(review_rating.review_table.review_create.desc())
            .all()
        )

        for isiReview in data_review:
            reviewList.append(
                {
                    "review_id": isiReview.review_id,
                    "user_isAnon": isiReview.user_isAnon,
                    "user_fullName": isiReview.user_fullName,
                    "review_create": isiReview.review_create,
                    "review_tergatagorikan": isiReview.review_tergatagorikan,
                    "review_respond": isiReview.review_response,
                    "review_msg_steaming": isiReview.review_msg_steaming,
                    "review_msg": isiReview.review_msg,
                }
            )

        # ini untuk data semuanya
        data.append(
            {
                "produk_id": isi.produk_id,
                "produk_name": isi.produk_name,
                "link_akses": isi.link_akses,
                "rekomendasi_text": isi.rekomendasi_text,
                "banyakReview": len(data_review),
                "List_review": reviewList,
            }
        )

    return data


def update_validasiReview(db: Session, dataInput: stat_review.validasi_Review):
    debugProses(dataInput)
    # sleep(2)

    try:
        db.query(review_rating.review_table).filter(
            review_rating.review_table.review_id == dataInput.review_id
        ).filter(review_rating.review_table.review_status == 3).update(
            {
                "review_tergatagorikan": dataInput.klasifikasi_code,
                "review_isSteamingValid": int(
                    dataInput.isSteamingValid
                ),  # ubah bool menjadi int
                "review_status": 4,  # Update status menjadi processed
            }
        )

        db.commit()
    except Exception as e:
        db.rollback()
        raise e


def update_upsValidasiReview(db: Session, dataInput: stat_review.revalidasi_Review):
    debugProses(dataInput)

    try:
        # dbProduk.query(review_rating.index_review_table).filter(
        #     review_rating.index_review_table.produk_id
        # )

        db.query(review_rating.review_table).filter(
            review_rating.review_table.review_id == dataInput.review_id
        ).filter(review_rating.review_table.review_status == 5).update(
            {
                "review_tergatagorikan": dataInput.klasifikasi_code,
                "review_status": 5,  # Update status menjadi processed
            }
        )

        db.commit()
    except Exception as e:
        db.rollback()
        raise e


def update_validasiProduk(db: Session, dataInput: stat_review.validasi_Produk):
    try:
        # Ambil semua review dengan produk_id tertentu yang BELUM selesai
        unfinished_reviews = (
            db.query(review_rating.review_table)
            .filter(review_rating.review_table.produk_id == dataInput.produk_id)
            .filter(
                review_rating.review_table.review_status.in_([0, 1, 2, 3])
            )  # new,steaming,dfs,wdm 1
            .all()
        )

        debugProses(f"crud unfinished_reviews: {unfinished_reviews}")

        # return

        # Jika semua review sudah divalidasi (tidak ada yang status 2 dan 1)
        if not unfinished_reviews:
            # Update status produk menjadi 5 (misalnya: selesai divalidasi)
            (
                db.query(review_rating.index_review_table)
                .filter(
                    review_rating.index_review_table.produk_id == dataInput.produk_id
                )
                .update({"produk_status": 6})
            )

        db.commit()
    except Exception as e:
        db.rollback()
        raise e


def update_survai(db: Session, dataInput: str, produk_id: str):
    try:
        db.query(review_rating.index_review_table).filter(
            review_rating.index_review_table.produk_id == produk_id
        ).update({"dataSurvai": str(dataInput)})
        db.commit()
    except Exception as e:
        db.rollback()
        raise e


def semua_survaiProduk(db: Session) -> list[review_rating.index_review_table]:
    return (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.dataSurvai != "{}")
        .all()
    )


def getNewWDMEvaluasiSurvai(db: Session) -> WDMSurvai | None:
    return db.query(WDMSurvai).order_by(WDMSurvai.id.desc()).first()


def setNewWDMEvaluasiSurvai(db: Session, dataSurvai: str) -> WDMSurvai:
    try:
        # ambil versi terakhir (opsional, untuk lastVersion)
        last_wdm = db.query(WDMSurvai).order_by(WDMSurvai.id.desc()).first()

        new_wdm = WDMSurvai(
            dataSurvai=str(dataSurvai),
            lastVersion=str(last_wdm.dataSurvai) if last_wdm else "{}",
        )

        db.add(new_wdm)
        db.commit()
        db.refresh(new_wdm)

        return new_wdm

    except Exception as e:
        db.rollback()
        raise e
