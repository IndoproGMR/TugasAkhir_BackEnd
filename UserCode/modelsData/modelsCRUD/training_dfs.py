from sqlalchemy.orm import Session
from sqlalchemy import func, case

from APP.config.log import debugProses
from UserCode.modelsData.modelsTable.review_rating import review_table


def statKatagori(db: Session):
    data = {}

    # 1. Hitung jumlah status 3 dan status 4/5
    status_counts = db.query(
        func.sum(case((review_table.review_status == 3, 1), else_=0)).label("status_3"),
        func.sum(case((review_table.review_status.in_([4, 5]), 1), else_=0)).label(
            "status_4_5"
        ),
    ).one()

    data["status_review"] = {
        "belum_validasi": status_counts.status_3,
        "sudah_validasi": status_counts.status_4_5,
    }

    # 2. Hitung banyak review_isSteamingValid (1 = valid, 0 = gagal)
    steaming_counts = (
        db.query(
            func.sum(
                case((review_table.review_isSteamingValid == 1, 1), else_=0)
            ).label("valid"),
            func.sum(
                case((review_table.review_isSteamingValid == 0, 1), else_=0)
            ).label("tidakValid"),
        )
        .filter(review_table.review_status.in_([4, 5]))
        .one()
    )

    data["steaming"] = {
        "valid": steaming_counts.valid,
        "tidakValid": steaming_counts.tidakValid,
    }

    # 3. Hitung per kategori review_tergatagorikan
    kategori_counts = (
        db.query(
            review_table.review_tergatagorikan,
            func.sum(case((review_table.review_status == 3, 1), else_=0)).label(
                "status_3"
            ),
            func.sum(case((review_table.review_status.in_([4, 5]), 1), else_=0)).label(
                "status_4_5"
            ),
        )
        .group_by(review_table.review_tergatagorikan)
        .all()
    )

    data["kategori"] = [
        {
            "kategori": kat.review_tergatagorikan,
            "belum_validasi": kat.status_3,
            "sudah_validasi": kat.status_4_5,
        }
        for kat in kategori_counts
    ]

    return data


def ambilReviewUntukTraining(db: Session):
    # Ambil data dengan status 4/5
    data_raw = (
        db.query(review_table.review_tergatagorikan, review_table.review_msg_steaming)
        .filter(review_table.review_status.in_([4, 5]))
        .filter(review_table.review_tergatagorikan != "Z_Z_0")
        .all()
    )

    kategori_dict = {}

    for kategori, msg in data_raw:
        if kategori not in kategori_dict:
            kategori_dict[kategori] = []
        if msg:  # pastikan tidak None
            kategori_dict[kategori].append(msg)

    # Ubah ke format yang diinginkan
    result = {"data": []}
    for kat, msgs in kategori_dict.items():
        result["data"].append({"katagori": kat, "msg": msgs})

    return result
