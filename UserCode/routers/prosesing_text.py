import re
import time
from datetime import datetime

# from fastapi import APIRouter, Depends, HTTPException
from typing import Any, Dict, List

import requests
from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.globalFunction import algoritma_DFS
from UserCode.globalFunction.algoritma_WDM import (
    algoritma_WDM_produk,
    algoritma_WDM_Review,
    hitung_rata_rata,
)
from UserCode.modelsData.modelsCRUD import katagorireview, review_Prosesing

# from .baseRouter import APIRouter,GetEnv,LogProses,cache_manager
from .baseRouter import *

router = APIRouter(
    prefix="/admin/local/prosesing",
    tags=["Steaming"],
)

headers = {
    "accept": "application/json",
    "Content-Type": "application/json",
}


link_server = GetEnv("link_server").str()


@router.get("/pingSteamingServer")
def pingSteamingServer():
    respond = requests.get(f"{link_server}/ping").json()
    LogProses(f"Server Steaming: {respond.get('status')}")

    return {"message": str(respond.get("status"))}


@router.get("/SteamingReview")
async def kirim_dan_dapatkan_review_steaming_dari_Server(db: Session = Depends(get_db)):
    uuid_cache = await cache_manager.get("steamingReview")  # type: ignore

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
                f"{link_server}/paraphrase", json=reviews_0, headers=headers
            ).json()

            # simpan respone_UUID
            data_UUID = respone_UUID.get("uuid")
            await cache_manager.add("steamingReview", f"{data_UUID}")  # type: ignore

            return {"message": f"New Task : {data_UUID}"}
        except Exception as e:
            debugProses(str(e))
            raise HTTPException(status_code=500, detail=str(e))
    # ambil data dari steamingReview
    else:
        try:
            # panggil last task mengunakan uuid di cache
            respone_steaming = requests.get(
                f"{link_server}/status/{uuid_cache}", headers=headers
            ).json()
            # ubah data
            respon_status = respone_steaming["status"]
            respon_data = respone_steaming["data"]

            # berhasil steaming
            if respon_status == "completed":
                await review_Prosesing.review_update_steaming(
                    db, data_review=respon_data
                )

                await cache_manager.delete("steamingReview")  # type: ignore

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
            debugProses(str(e))
            raise HTTPException(status_code=500, detail=str(e))

    return {"message": 0}


@router.get("/katagoriReview")
async def pengkatagorisasikan_Review(db: Session = Depends(get_db)):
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
        katagori_code = katagori["katagoriCode"]
        root_node = katagori["node"]

        # Proses setiap review dalam kategori saat ini
        for review in remaining_reviews:
            # Lakukan analisis DFS untuk review dan node kategori
            result = algoritma_DFS.analyze_review(
                review["msg_steaming"], root_node, katagori["katagoriReview"]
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
async def ProsesWDM(tahap: int, db: Session = Depends(get_db)):
    tahap = tahap

    if tahap not in [1, 2]:
        return {"message": "tahap salah"}

    data_bobot_review = []

    try:
        # hitung skor per Review
        data_review, produk_id = await review_Prosesing.semua_reviewUntukWDM(db, tahap)

        debugProses(f"produk_id: {produk_id}")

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

        debugProses(data_bobot_produk)
        return {"message": "berhasil menyimpan data"}
    except Exception as e:
        debugProses(e)
        return {"message": "gagal menyimpan data"}


@router.post("/Proses_WDM/force/{produk_id}")
async def ProsesWDMForce(produk_id: str, db: Session = Depends(get_db)):
    debugProses(f"WDM Force jalan: {produk_id}")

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

        debugProses(
            f"produk_id: {produk_id}\ndata_bobot_produk: {data_bobot_produk}\ntext_rekomendasi: {text_rekomendasi}"
        )

        # Update
        await review_Prosesing.force_update_SkorKredibilitas_Produk(
            db, produk_id, data_bobot_produk, text_rekomendasi
        )

        # debugProses(data_bobot_produk)
        # debugProses(text_rekomendasi)
        return {"message": "berhasil menyimpan data"}
    except Exception as e:
        debugProses(e)
        return {"message": "gagal menyimpan data"}


@router.get("/katagoriReview/force/{produk_id}")
async def pengkatagorisasikan_ReviewForce(
    produk_id: str, db: Session = Depends(get_db)
):
    debugProses(f"DFS force jalan: {produk_id}")
    # cek for force harus sudah selesai validasi
    if not review_Prosesing.cek_force(db, produk_id):
        return {"message": "tidak memenuhi Kriteria"}

    # return

    # Ambil data review dengan produk_id
    data_review = review_Prosesing.review_status_all(db, produk_id=produk_id)

    debugProses(data_review)

    # return

    update_data, remaining_reviews, time_elapsed = algoritma_DFS.start_DFS(
        db, data_review
    )

    # debugProses(update_data)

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


# @router.get("/Test_DFS")
# def TEST_pengkatagorisasikan_Review(db: Session = Depends(get_db)):
#     # Ambil data review
#     data_review = review_Prosesing.review_status_all(db, 2000)

#     update_data, remaining_reviews, time_elapsed = algoritma_DFS.start_DFS(
#         db, data_review
#     )

#     return {
#         "banyak data": f"{len(update_data)} Review diproses",
#         "yang berhasil": f"{len(update_data) - len(remaining_reviews)} Terkategorikan",
#         "yang gagal": f"{len(remaining_reviews)} Default ke Z_Z_0",
#         "waktu yang diperlukan": round(time_elapsed, 4),
#     }


# @router.get("/Test_DFS_Akurasi")
# def Test_DFS_Akurasi(db: Session = Depends(get_db)):

# Ambil data review
# data_review = review_Prosesing.review_status_all(db, terValidasi=True)
# debugProses(data_review)
# contoh output data_review
# {"id":123,"msg_steaming":"asd","katagoriCode":"A_A_1"}

# uji DFS
# update_data, remaining_reviews, time_elapsed = algoritma_DFS.start_DFS(
#     db, data_review
# )

# debugProses(update_data)
# contoh output update_data
# {"id":123,"katagoriCode":"asd"}

# debugProses(remaining_reviews)
# contoh output remaining_reviews
# {"id":123,"msg_steaming":"asd","katagoriCode":"asd"}


# output banyak review yang di proses (len(data_review))

# output data ori dari db terkategorikan akan di bandingkan dengan hasil DFS
# contoh
# update_data.terkategorikan == data_review.terkategorikan (saya sama ada sekitar 10 dari 20 berdasarkan id nya)

# output berapa banyak review yang dfs berhasil katagori
# len(update_data) - len(remaining_reviews)


# return {
#     "banyak data": f"{len(update_data)} Review diproses",
#     "yang berhasil": f"{len(update_data) - len(remaining_reviews)} Terkategorikan",
#     "yang gagal": f"{len(remaining_reviews)} Default ke Z_Z_0",
#     "waktu yang diperlukan": round(time_elapsed, 4),
# }


# @router.get("/Test_WDM_Review")
# def testwdm(db: Session = Depends(get_db)):
#     tahap = 1
#     data_bobot_review = []
#
#     try:
#         # hitung skor per Review
#         data_review, produk_id = review_Prosesing.semua_reviewUntukWDM(db, tahap)
#         _, data_katagori = katagorireview.semuaKatagori(db)
#         data_bobot_review = algoritma_WDM_Review(data_review, data_katagori)
#         review_Prosesing.update_SkorKredibilitas_Review(db, data_bobot_review, tahap)
#
#         # hitung skor produk
#         data_topic = review_Prosesing.semua_produkUntukWDM(db, tahap, produk_id)
#         rata2bobot = hitung_rata_rata(data_bobot_review)
#         data_bobot_produk, text_rekomendasi = algoritma_WDM_produk(
#             data_topic, rata2bobot
#         )
#         review_Prosesing.update_SkorKredibilitas_Produk(
#             db, tahap, produk_id, data_bobot_produk, text_rekomendasi
#         )
#
#         debugProses(data_bobot_produk)
#         return {
#         "message":"berhasil menyimpan data"
#     }
#     except Exception as e:
#         debugProses(e)
#         return {
#         "message":"gagal menyimpan data"
#     }


# @router.get("/Test_DFS_Akurasi")
# def test_dfs_accuracy(db: Session = Depends(get_db)) -> Dict[str, Any]:
#     """
#     Test DFS algorithm accuracy for review categorization.

#     Returns:
#         Dict containing performance metrics and accuracy statistics
#     """
#     try:
#         start_time = time.time()

#         # Fetch validated review data
#         data_review = review_Prosesing.review_status_all(db, terValidasi=True)

#         # Validate input data
#         if not data_review:
#             return {
#                 "status": "warning",
#                 "message": "No validated reviews found in database",
#                 "banyak_data": 0,
#                 "yang_berhasil": 0,
#                 "yang_gagal": 0,
#                 "waktu_yang_diperlukan": 0,
#                 "accuracy_percentage": 0.0,
#             }

#         # Store original categories for accuracy comparison
#         original_categories = {
#             review["id"]: review.get("katagoriCode")
#             for review in data_review
#             if review.get("id") and review.get("katagoriCode")
#         }

#         # Run DFS algorithm
#         update_data, remaining_reviews, time_elapsed = algoritma_DFS.start_DFS(
#             db, data_review
#         )

#         # Filter out failed categorizations (Z_Z_0) from update_data
#         successfully_categorized_data = [
#             review for review in update_data if review.get("katagoriCode") != "Z_Z_0"
#         ]

#         failed_categorizations_z_z_0 = [
#             review for review in update_data if review.get("katagoriCode") == "Z_Z_0"
#         ]

#         # Calculate metrics
#         total_processed = len(update_data)
#         successfully_categorized = len(successfully_categorized_data)
#         failed_categorization = len(failed_categorizations_z_z_0)

#         # Calculate accuracy by comparing with original categories
#         # Only consider successfully categorized reviews (not Z_Z_0)
#         correct_predictions = 0
#         total_comparisons = 0

#         for updated_review in successfully_categorized_data:
#             review_id = updated_review.get("id")
#             predicted_category = updated_review.get("katagoriCode")

#             if review_id in original_categories:
#                 original_category = original_categories[review_id]
#                 total_comparisons += 1

#                 if predicted_category == original_category:
#                     correct_predictions += 1

#         # Calculate confusion matrix and related metrics
#         matrix_metrics = calculate_confusion_matrix_metrics( # type: ignore
#             original_categories,
#             successfully_categorized_data,
#             failed_categorizations_z_z_0,
#         )
#         # Calculate accuracy percentage
#         accuracy_percentage = (
#             (correct_predictions / total_comparisons * 100)
#             if total_comparisons > 0
#             else 0.0
#         )

#         # Prepare detailed response
#         response = {
#             "status": "success",
#             "timestamp": datetime.now().isoformat(),
#             "data_summary": {
#                 "total_input_reviews": len(data_review),
#                 "total_processed": total_processed,
#                 "successfully_categorized": successfully_categorized,
#                 "failed_with_Z_Z_0": len(failed_categorizations_z_z_0),
#                 "total_failed": failed_categorization,
#             },
#             "accuracy_metrics": {
#                 "total_comparisons": total_comparisons,
#                 "correct_predictions": correct_predictions,
#                 "accuracy_percentage": round(accuracy_percentage, 2),
#                 "error_rate": round(100 - accuracy_percentage, 2),
#             },
#             "performance": {
#                 "execution_time_seconds": round(time_elapsed, 4),
#                 "processing_rate_per_second": (
#                     round(total_processed / time_elapsed, 2) if time_elapsed > 0 else 0
#                 ),
#             },
#             "legacy_format": {
#                 "banyak_data": f"{total_processed} Review diproses",
#                 "yang_berhasil": f"{successfully_categorized} Terkategorikan",
#                 "yang_gagal": f"{failed_categorization} Gagal (Z_Z_0: {len(failed_categorizations_z_z_0)})",
#                 "waktu_yang_diperlukan": round(time_elapsed, 4),
#             },
#         }

#         # Add warnings for low performance
#         if accuracy_percentage < 70:
#             response["warnings"] = [
#                 f"Low accuracy detected: {accuracy_percentage}%. Consider algorithm tuning."
#             ]

#         if time_elapsed > 10:  # If processing takes more than 10 seconds
#             response["warnings"] = response.get("warnings", []) + [
#                 f"Slow processing time: {time_elapsed}s. Consider optimization."
#             ]

#         return response

#     except Exception as e:
#         end_time = time.time()
#         return {
#             "status": "error",
#             "message": f"DFS accuracy test failed: {str(e)}",
#             "timestamp": datetime.now().isoformat(),
#             "execution_time": round(end_time - start_time, 4), # type: ignore
#         }


# @router.get("/Test_DFS_Akurasi/detailed")
# def test_dfs_accuracy_detailed(
#     db: Session = Depends(get_db), include_samples: bool = False
# ) -> Dict[str, Any]:
#     """
#     Detailed DFS accuracy test with optional sample data.

#     Args:
#         include_samples: Whether to include sample correct/incorrect predictions

#     Returns:
#         Detailed analysis including category-wise performance
#     """
#     try:
#         # Get basic accuracy results
#         basic_results = test_dfs_accuracy(db)

#         if basic_results.get("status") != "success":
#             return basic_results

#         # Fetch data again for detailed analysis
#         data_review = review_Prosesing.review_status_all(db, terValidasi=True)
#         update_data, remaining_reviews, _ = algoritma_DFS.start_DFS(db, data_review)

#         # Filter out Z_Z_0 categorizations
#         successfully_categorized_data = [
#             review for review in update_data if review.get("katagoriCode") != "Z_Z_0"
#         ]

#         # Category-wise analysis
#         category_performance = {}
#         sample_correct = []
#         sample_incorrect = []

#         original_categories = {
#             review["id"]: review.get("katagoriCode")
#             for review in data_review
#             if review.get("id") and review.get("katagoriCode")
#         }

#         for updated_review in successfully_categorized_data:
#             review_id = updated_review.get("id")
#             predicted_category = updated_review.get("katagoriCode")

#             if review_id in original_categories:
#                 original_category = original_categories[review_id]

#                 # Initialize category tracking
#                 if original_category not in category_performance:
#                     category_performance[original_category] = {
#                         "total": 0,
#                         "correct": 0,
#                         "accuracy": 0.0,
#                     }

#                 category_performance[original_category]["total"] += 1

#                 is_correct = predicted_category == original_category
#                 if is_correct:
#                     category_performance[original_category]["correct"] += 1

#                 # Collect samples if requested
#                 if include_samples:
#                     sample_data = {
#                         "review_id": review_id,
#                         "original_category": original_category,
#                         "predicted_category": predicted_category,
#                         "message_preview": next(
#                             (
#                                 r.get("msg_steaming", "")
#                                 for r in data_review
#                                 if r.get("id") == review_id
#                             ),
#                             "",
#                         ),
#                     }

#                     if is_correct and len(sample_correct) < 5:
#                         sample_correct.append(sample_data)
#                     elif not is_correct and len(sample_incorrect) < 150:
#                         sample_incorrect.append(sample_data)

#         # Calculate category-wise accuracy
#         for category in category_performance:
#             total = category_performance[category]["total"]
#             correct = category_performance[category]["correct"]
#             category_performance[category]["accuracy"] = (
#                 round((correct / total * 100), 2) if total > 0 else 0.0
#             )

#         # Add detailed analysis to basic results
#         detailed_results = basic_results.copy()
#         detailed_results["category_analysis"] = category_performance

#         if include_samples:
#             detailed_results["samples"] = {
#                 "correct_predictions": sample_correct,
#                 "incorrect_predictions": sample_incorrect,
#             }

#         return detailed_results

#     except Exception as e:
#         return {
#             "status": "error",
#             "message": f"Detailed DFS accuracy test failed: {str(e)}",
#             "timestamp": datetime.now().isoformat(),
#         }
