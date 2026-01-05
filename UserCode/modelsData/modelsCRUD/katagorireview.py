import json
from typing import List

# from APP.config.log import debugProses
from UserCode.modelsData.modelsSchemas import katagori as katagoriSchema
from UserCode.modelsData.modelsTable import katagori as katagoriTable

from .baseCrud import Session


def katagoriINIT(db: Session, katagoris: List[katagoriSchema.initKatagori]):
    for katagori in katagoris:
        addkatagori = katagoriTable.katagoriReview(
            katagoriReview=katagori.katagoriReview,
            jsonSave=katagori.jsonSave,
            jsonCompiled=katagori.jsonCompiled,
            katagoriCode=katagori.katagoriCode,
            bobot=katagori.bobot,
            diskripsi=katagori.diskripsi,
        )

        db.add(addkatagori)
    try:
        db.commit()
        return "berhasil menyimpan katagori"

    except Exception as e:
        raise e


def semuaKatagori(db: Session):
    data_raw = db.query(katagoriTable.katagoriReview).all()

    data = []
    dataUntukPencarian = []

    for isi in data_raw:
        data.append(
            {
                "katagori": isi.katagoriReview,
                "code": isi.katagoriCode,
                "bobot": isi.bobot,
                "diskripsi": isi.diskripsi,
            }
        )

    for isi in data_raw:
        dataUntukPencarian.append(isi.katagoriReview)

    return dataUntukPencarian, data


# def semuaNodeKatari(db: Session) -> list[katagoriSchema.rawKatagori]:
def semuaNodeKatari(db: Session) -> list[katagoriSchema.rawKatagori]:
    data_raw = db.query(katagoriTable.katagoriReview).all()

    # lama dan berjalan
    # data:list[katagoriSchema.rawKatagori] = []
    # data = []
    # for katagori in data_raw:
    #     data.append(
    #         {
    #             "katagoriReview": katagori.katagoriReview,
    #             "node": json.loads(katagori.jsonCompiled),
    #             "katagoriCode": katagori.katagoriCode,
    #         }
    #     )

    # print(data_raw)

    # return data

    # baru dan ini bermasalah
    return [
        katagoriSchema.rawKatagori(
            katagoriReview=katagori.katagoriReview,  # pyright: ignore[reportArgumentType]
            node=json.loads(katagori.jsonCompiled),  # pyright: ignore[reportArgumentType]
            katagoriCode=katagori.katagoriCode,  # pyright: ignore[reportArgumentType]
        )
        for katagori in data_raw
    ]


def cekNodeProduction(db: Session, namaKatagori: str):
    return (
        db.query(katagoriTable.katagoriReview)
        .filter(katagoriTable.katagoriReview.katagoriReview == namaKatagori)
        .scalar()
    )


def JsonNodeRaw(db: Session, namaKatagori):
    data = (
        db.query(katagoriTable.katagoriReview.jsonSave)
        .filter(katagoriTable.katagoriReview.katagoriReview == namaKatagori)
        .scalar()
    )

    if data:
        return json.loads(data)
    else:
        raise Exception("katagori tidak di temukan")


def update_Draf(db: Session, datakatagori: katagoriSchema.saveDraf):
    # print(datakatagori)

    data_update = (
        db.query(katagoriTable.katagoriReview)
        .filter(
            katagoriTable.katagoriReview.katagoriReview == datakatagori.katagoriReview
        )
        .with_for_update()
        .scalar()
    )

    if data_update:
        try:
            data_update.katagoriReview = datakatagori.katagoriReview
            data_update.jsonSave = datakatagori.jsonSave

            db.commit()
            db.refresh(data_update)

        except Exception as e:
            raise e

        return {}

    else:
        raise Exception("katagori tidak di temukan")


def update_Production(db: Session, datakatagori: katagoriSchema.updateNode):
    # print(datakatagori)

    data_update = (
        db.query(katagoriTable.katagoriReview)
        .filter(
            katagoriTable.katagoriReview.katagoriReview == datakatagori.katagoriReview
        )
        .with_for_update()
        .scalar()
    )

    if data_update:
        try:
            data_update.katagoriReview = datakatagori.katagoriReview
            data_update.jsonSave = datakatagori.jsonSave
            data_update.jsonCompiled = datakatagori.jsonCompiled

            print(vars(data_update))

            db.commit()
            db.refresh(data_update)

        except Exception as e:
            raise e

        return {}

    else:
        raise Exception("katagori tidak di temukan")
