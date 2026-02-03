import requests
from APP.config.log import LogProses, debugProses
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from UserCode.globalFunction import algoritma_DFS
from UserCode.globalFunction.algoritma_WDM import (
    algoritma_WDM_produk,
    algoritma_WDM_Review,
    hitung_rata_rata,
)
from UserCode.modelsData.modelsCRUD import katagorireview, review_Prosesing

from .baseRouter import cache_manager, get_db

router = APIRouter(  # noqa: F405
    prefix="/admin/local/prosesing",
    tags=["Steaming"],
)

headers = {
    "accept": "application/json",
    "Content-Type": "application/json",
}


# link_server = GetEnv("link_server").str()  # noqa: F405
# link_server

cachekey = "link_server"


async def setinitulr():
    await cache_manager.add(cachekey, "kosong")  # pyright: ignore[reportGeneralTypeIssues]


@router.get("/pingStemmingServer")
async def pingSteamingServer(seturl: str | None = None):
    if seturl:
        await cache_manager.add(cachekey, seturl)  # pyright: ignore[reportGeneralTypeIssues]

    debugProses(await cache_manager.get(cachekey))  # pyright: ignore[reportGeneralTypeIssues]
    # respond = requests.get(f"{link_server}/ping").json()
    # return {"test": respond}
    # return
    try:
        respond = requests.get(f"{str(await cache_manager.get(cachekey))}/ping").json()  # pyright: ignore[reportGeneralTypeIssues]
        LogProses(f"Server Steaming: {respond.get('status')}")  # noqa: F405
        return {"message": str(respond.get("status"))}
    except Exception as e:
        LogProses(f"error dalam ping: {e}")  # noqa: F405
        return {"message": f"ping gagal:{e}"}
        # return {"message": str(respond.get("status"))}

    # LogProses(f"Server Steaming: {respond.get('status')}")  # noqa: F405


@router.get("/StemmingReview")
async def kirim_dan_dapatkan_review_steaming_dari_Server(db: Session = Depends(get_db)):  # noqa: F405
    uuid_cache = await cache_manager.get("steamingReview")  # noqa: F405  # pyright: ignore[reportGeneralTypeIssues]

    # kirim new Task ke SteamingReview
    if uuid_cache is None:
        try:
            # dapatkan review
            reviews_0 = review_Prosesing.review_status_0(db)

            if reviews_0 == []:
                await pengkatagorisasikan_Review(db)
                return {"message": "review kosong"}

            # if len(reviews_0) < 50:
            #     return {"message": "data belum cukup untuk di proses"}

            # kirim review ke server steaming
            respone_UUID = requests.post(
                f"{await cache_manager.get(cachekey)}/paraphrase",  # pyright: ignore[reportGeneralTypeIssues]
                json=reviews_0,
                headers=headers,
            ).json()

            # simpan respone_UUID
            data_UUID = respone_UUID.get("uuid")
            await cache_manager.add("steamingReview", f"{data_UUID}", ttl=600)  # noqa: F405  # pyright: ignore[reportGeneralTypeIssues]

            return {"message": f"New Task : {data_UUID}"}
        except Exception as e:
            debugProses(str(e))  # noqa: F405
            # return HTTPException(status_code=500, detail=str(e))  # noqa: F405, F821
            raise HTTPException(status_code=500, detail=str(e))  # noqa: F405, F821
    # ambil data dari steamingReview
    else:
        try:
            # panggil last task mengunakan uuid di cache
            respone_steaming = requests.get(
                f"{await cache_manager.get(cachekey)}/status/{uuid_cache}",  # pyright: ignore[reportGeneralTypeIssues]
                headers=headers,
            ).json()

            LogProses(respone_steaming)

            # ubah data
            respon_status = respone_steaming["status"]
            respon_data = respone_steaming["data"]

            # berhasil steaming
            if respon_status == "completed":
                await review_Prosesing.review_update_steaming(
                    db, data_review=respon_data
                )

                await cache_manager.delete("steamingReview")  # type: ignore  # noqa: F405

                # respon_pengkatagorian = requests.get(
                #     f"http://localhost:8000/admin/local/prosesing/katagoriReview",
                #     timeout=10,
                # )

                await pengkatagorisasikan_Review(db)

                return {"message": "Data berhasil disimpan", "uuid": uuid_cache}

            # gagal steaming
            elif respon_status == "failed":
                return {"message": "steaming gagal: {}"}

            # panding steaming
            else:
                raise Exception(f"status steaming: {respon_status}")
        except Exception as e:
            debugProses(str(e))  # noqa: F405
            raise HTTPException(status_code=500, detail=str(e))  # noqa: F405, F821


@router.get("/katagoriReview")
async def pengkatagorisasikan_Review(db: Session = Depends(get_db)):  # noqa: F405
    # Ambil data review dengan status 1
    data_review = review_Prosesing.review_status_1(db)

    # Ambil semua data kategori beserta node dan kodenya
    data_katagori = katagorireview.semuaNodeKatari(db)
    # print(json.dumps(data_katagori, indent=2))

    # Siapkan list untuk menyimpan hasil update
    update_data = []

    # Inisialisasi daftar review yang belum terproses
    remaining_reviews = data_review.copy()

    # Proses setiap kategori secara berurutan
    for katagori in data_katagori:
        # print(katagori)

        new_remaining = []
        # katagori_code = katagori["katagoriCode"]
        # root_node = katagori["node"]
        katagori_code = katagori.katagoriCode
        root_node = katagori.node

        # Proses setiap review dalam kategori saat ini
        for review in remaining_reviews:
            # Lakukan analisis DFS untuk review dan node kategori
            # result = algoritma_DFS.analyze_review(
            #     review["msg_steaming"], root_node, katagori["katagoriReview"]
            # )
            result = algoritma_DFS.analyze_review(
                review["msg_steaming"], root_node, katagori.katagoriReview
            )

            if result["Valid path"]:
                # Jika valid, tambahkan ke list update
                update_data.append({"id": review["id"], "katagoriCode": katagori_code})
            else:
                # Jika tidak valid, proses di kategori berikutnya
                new_remaining.append(review)

        # Update daftar review yang belum terproses
        remaining_reviews = new_remaining

        # Hentikan jika semua review sudah terproses
        if not remaining_reviews:
            break

    # Handle review yang tidak masuk kategori apapun
    for review in remaining_reviews:
        update_data.append(
            {"id": review["id"], "katagoriCode": "Z_Z_0"}  # Default kategori
        )

    # Update database dengan hasil yang valid
    if update_data:
        await review_Prosesing.bulk_update_kategori(db, update_data)

    # response = requests.post(
    #     f"http://localhost:8000/admin/local/prosesing/Proses_WDM/1", timeout=10
    # )

    await ProsesWDM(1, db)

    # print(update_data)
    return {
        "message": f"Proses selesai. {len(update_data)} review diproses. "
        f"({len(update_data) - len(remaining_reviews)} terkategorikan, "
        f"{len(remaining_reviews)} default ke Z_Z_0)"
    }


@router.post("/Proses_WDM/{tahap}")
async def ProsesWDM(tahap: int, db: Session = Depends(get_db)):  # noqa: F405
    tahap = tahap

    if tahap not in [1, 2]:
        return {"message": "tahap salah"}

    data_bobot_review = []

    try:
        # hitung skor per Review
        data_review, produk_id = await review_Prosesing.semua_reviewUntukWDM(db, tahap)

        debugProses(f"produk_id: {produk_id}")  # noqa: F405

        # return
        _, data_katagori = katagorireview.semuaKatagori(db)
        data_bobot_review = await algoritma_WDM_Review(data_review, data_katagori)
        await review_Prosesing.update_SkorKredibilitas_Review(
            db, data_bobot_review, tahap
        )

        # hitung skor produk
        data_topic = await review_Prosesing.semua_produkUntukWDM(db, tahap, produk_id)
        rata2bobot = await hitung_rata_rata(data_bobot_review)

        # kirim count klasifikasi ke dalam algoritma_WDM_produk (A_A_1:10 itu arti nya banyak yang bilang kalo produk mudah rusak)
        data_bobot_produk, text_rekomendasi = await algoritma_WDM_produk(
            data_topic, rata2bobot, data_katagori, data_review
        )
        await review_Prosesing.update_SkorKredibilitas_Produk(
            db, tahap, produk_id, data_bobot_produk, text_rekomendasi
        )

        debugProses(data_bobot_produk)  # noqa: F405
        return {"message": "berhasil menyimpan data"}
    except Exception as e:
        debugProses(e)  # noqa: F405
        return {"message": "gagal menyimpan data"}


@router.post("/Proses_WDM/force/{produk_id}")
async def ProsesWDMForce(produk_id: str, db: Session = Depends(get_db)):  # noqa: F405
    """
    Proses WDM pada produk dan
    """
    debugProses(f"WDM Force jalan: {produk_id}")  # noqa: F405

    data_bobot_review = []

    try:
        # cek for force harus sudah selesai validasi
        if not review_Prosesing.cek_force(db, produk_id):
            return {"message": "tidak memenuhi Kriteria"}

        # hitung skor per Review
        data_review = await review_Prosesing.force_reviewUntukWDM(db, produk_id)

        _, data_katagori = katagorireview.semuaKatagori(db)
        data_bobot_review = await algoritma_WDM_Review(data_review, data_katagori)

        # Update
        await review_Prosesing.force_update_SkorKredibilitas_Review(
            db, data_bobot_review
        )

        # hitung skor produk
        data_topic = await review_Prosesing.force_produkUntukWDM(db, produk_id)
        rata2bobot = await hitung_rata_rata(data_bobot_review)

        # kirim count klasifikasi ke dalam algoritma_WDM_produk (A_A_1:10 itu arti nya banyak yang bilang kalo produk mudah rusak)
        data_bobot_produk, text_rekomendasi = await algoritma_WDM_produk(
            data_topic, rata2bobot, data_katagori, data_review
        )

        debugProses(  # noqa: F405
            f"produk_id: {produk_id}\ndata_bobot_produk: {data_bobot_produk}\ntext_rekomendasi: {text_rekomendasi}"
        )

        # Update
        await review_Prosesing.force_update_SkorKredibilitas_Produk(
            db, produk_id, data_bobot_produk, text_rekomendasi
        )

        return {"message": "berhasil menyimpan data"}
    except Exception as e:
        debugProses(e)  # noqa: F405
        return {"message": "gagal menyimpan data"}


@router.get("/Proses_WDM/force/ALL")
async def ProsesWDMForceALL(db: Session = Depends(get_db)):  # noqa: F405
    try:
        produk_ids = review_Prosesing.getAllForForceWDM(db)

        print(produk_ids)

        if not produk_ids:
            return {"message": "Tidak ada produk untuk diproses"}

        success = 0
        failed = []

        for produk_id in produk_ids:
            try:
                await ProsesWDMForce(produk_id, db)
                success += 1
            except Exception as e:
                failed.append(
                    {
                        "produk_id": produk_id,
                        "error": str(e),
                    }
                )

        return {
            "message": "Force WDM selesai",
            "total": len(produk_ids),
            "success": success,
            "failed": failed,
        }

    except Exception as e:
        return {"error": str(e)}


@router.get("/katagoriReview/force/{produk_id}")
async def pengkatagorisasikan_ReviewForce(
    produk_id: str,
    db: Session = Depends(get_db),  # noqa: F405
):
    """
    Proses katagori Ulang pada review yang balum di validasi
    """
    # debugProses(f"DFS force jalan: {produk_id}")  # noqa: F405
    # cek for force harus sudah selesai validasi
    if not review_Prosesing.cek_force(db, produk_id):
        return {"message": "tidak memenuhi Kriteria"}

    # return

    # Ambil data review dengan produk_id
    data_review = review_Prosesing.review_status_all(db, produk_id=produk_id)

    # debugProses(data_review)  # noqa: F405

    # return

    update_data, remaining_reviews, time_elapsed = algoritma_DFS.start_DFS(
        db, data_review
    )

    # debugProses(update_data)  # noqa: F405

    # return

    # Update database dengan hasil yang valid
    if update_data:
        await review_Prosesing.force_bulk_update_kategori(db, update_data)

    await ProsesWDMForce(produk_id, db)

    return {
        "banyak data": f"{len(update_data)} Review diproses",
        "yang berhasil": f"{len(update_data) - len(remaining_reviews)} Terkategorikan",
        "yang gagal": f"{len(remaining_reviews)} Default ke Z_Z_0",
        "waktu yang diperlukan": round(time_elapsed, 4),
    }
