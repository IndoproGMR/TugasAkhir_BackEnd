from .baseCrud import *

from UserCode.modelsData.modelsTable import review_rating
from UserCode.modelsData.modelsSchemas import new_input


def simpanCookieToken(db: Session, cookieToken: str):
    dataCookie = review_rating.cookieToken_table(base64Cookie=cookieToken)
    db.add(dataCookie)
    db.commit()
    db.refresh(dataCookie)
    return "cookie Tersimpan"


def simpanLinkTokopedia(db: Session, link: str, link_hash: str):
    linkDB = (
        db.query(review_rating.index_review_table)
        .with_for_update()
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
        linkDB.produk_id = dataIndex.id_produk
        linkDB.produk_idToko = dataIndex.id_toko

        linkDB.produk_name = dataIndex.produk_name
        linkDB.produk_toko = dataIndex.produk_toko

        linkDB.produk_harga = dataIndex.produk_harga
        linkDB.produk_status = 1

        db.commit()
        db.refresh(linkDB)

        return "berhasil di simpan"


def cekIndex(db: Session):
    data = (
        db.query(review_rating.index_review_table)
        .filter(review_rating.index_review_table.produk_status == 0)
        .with_for_update()
        .order_by(review_rating.index_review_table.req_create.asc())
        .first()
    )
    return data
