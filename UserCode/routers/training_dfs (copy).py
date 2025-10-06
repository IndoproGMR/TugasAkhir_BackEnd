from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsSchemas.stat_review import katagori_review
from .baseRouter import *
import time
from UserCode.globalFunction import algoritma_DFS
from typing import Dict, Any, List
from datetime import datetime
from UserCode.modelsData.modelsCRUD import review_Prosesing, katagorireview
from UserCode.globalFunction.DFS_matrix import (
    akurasi_fixed,
    confusion_Matrix_fixed,
    data_Summary
)

router = APIRouter(
    prefix="/admin/local/Matrix",
    tags=["Data Matrix"],
)


@router.get("/DFS_matrix")
def dfs_matrix(db: Session = Depends(get_db)):
    """
    Endpoint untuk menjalankan DFS matrix evaluation dengan metrics yang diperbaiki
    """
    try:
        start_time = time.time()

        # Fetch validated reviews
        data_review = review_Prosesing.review_status_all(db, terValidasi=True)
        if not data_review:
            return {
                "status": "warning",
                "message": "No validated reviews found in database",
                "data_summary": {"total_input": 0, "sukses": 0, "gagal": 0},
                "timestamp": datetime.now().isoformat(),
            }

        # Convert to katagori_review objects (proper pydantic models)
        review_valid = []
        for review in data_review:
            if review.get("id") and review.get("katagoriCode"):
                try:
                    review_obj = katagori_review(
                        id=str(review["id"]), katagoriCode=review["katagoriCode"]
                    )
                    review_valid.append(review_obj)
                except Exception as e:
                    print(f"Error creating katagori_review object: {e}")
                    continue

        if not review_valid:
            return {
                "status": "error",
                "message": "No valid review data could be processed",
                "timestamp": datetime.now().isoformat(),
            }

        print(f"Processing {len(review_valid)} validated reviews...")

        # Run DFS algorithm
        try:
            # Fixed the syntax error in original code
            algorithm_result = algoritma_DFS.start_DFS(db, data_review)

            # Handle different return formats from algoritma_DFS
            if isinstance(algorithm_result, tuple) and len(algorithm_result) >= 2:
                update_data, time_elapsed = algorithm_result[0], algorithm_result[-1]
            else:
                update_data = algorithm_result
                time_elapsed = time.time() - start_time

        except Exception as e:
            return {
                "status": "error",
                "message": f"DFS algorithm failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
            }

        # Convert update_data to proper format if needed
        if update_data and len(update_data) > 0:
            # Ensure update_data is list of katagori_review objects
            processed_predictions = []
            for item in update_data:
                if isinstance(item, dict):
                    if item.get("id") and item.get("katagoriCode"):
                        pred_obj = katagori_review(
                            id=str(item["id"]), katagoriCode=item["katagoriCode"]
                        )
                        processed_predictions.append(pred_obj)
                elif hasattr(item, "katagoriCode"):
                    processed_predictions.append(item)

            update_data = processed_predictions

        # Validate data alignment
        if len(review_valid) != len(update_data):
            return {
                "status": "error",
                "message": f"Data length mismatch: {len(review_valid)} validation vs {len(update_data)} predictions",
                "timestamp": datetime.now().isoformat(),
            }

        # Calculate metrics using FIXED functions
        try:
            hasil_summary = data_Summary(review_valid, update_data)
            # debugProses(hasil_summary)

            hasil_akurasi = akurasi_fixed(
                review_valid, update_data
            )  # Using fixed function

            # # debugProses(hasil_akurasi)

            # hasil_akurasi = akurasi_multiclass(review_valid, update_data)

            hasil_confusionMatrix = confusion_Matrix_fixed(
                review_valid, update_data
            )  # Using fixed function
            # debugProses(hasil_confusionMatrix)

        except Exception as e:
            return {
                "status": "error",
                "message": f"Metrics calculation failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
            }

        # Calculate total processing time
        total_time_elapsed = time.time() - start_time

        # Build response
        response = {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "processing_info": {
                "total_reviews": len(review_valid),
                "algorithm_time": (
                    round(time_elapsed, 4)
                    if isinstance(time_elapsed, (int, float))
                    else "N/A"
                ),
                "total_time": round(total_time_elapsed, 4),
            },
            "data_summary": hasil_summary,
            "accuracy_metrics": hasil_akurasi,
            "confusion_matrix": hasil_confusionMatrix,
            "legacy_format": {
                "banyak_data": f"{hasil_summary['total_input']} Review diproses",
                "yang_berhasil": f"{hasil_summary['sukses']} Terkategorikan",
                "yang_gagal": f"{hasil_summary['gagal']} Gagal",
                "waktu_yang_diperlukan": round(total_time_elapsed, 4),
            },
        }

        # Add warnings based on performance
        warnings = []

        # Check accuracy metrics
        if hasil_akurasi.get("accuracy_total", 0) < 70:
            warnings.append(
                f"Low overall accuracy: {hasil_akurasi.get('accuracy_total', 0)}%. Consider algorithm tuning."
            )

        if hasil_akurasi.get("precision", 0) < 70:
            warnings.append(
                f"Low precision: {hasil_akurasi.get('precision', 0)}%. Many false positives detected."
            )

        if hasil_akurasi.get("recall", 0) < 70:
            warnings.append(
                f"Low recall: {hasil_akurasi.get('recall', 0)}%. Many categories missed."
            )

        # Check for high failure rate
        failure_rate = (
            (hasil_summary["gagal"] / hasil_summary["total_input"]) * 100
            if hasil_summary["total_input"] > 0
            else 0
        )
        if failure_rate > 30:
            warnings.append(
                f"High failure rate: {failure_rate:.1f}% of reviews unclassified (Z_Z_0)."
            )

        if warnings:
            response["warnings"] = warnings

        return response

    except Exception as e:
        # Comprehensive error handling
        return {
            "status": "error",
            "message": f"Unexpected error in DFS matrix calculation: {str(e)}",
            "timestamp": datetime.now().isoformat(),
            "error_type": type(e).__name__,
        }


@router.get("/DFS_matrix/detailed")
def dfs_matrix_detailed(
    db: Session = Depends(get_db), include_samples: bool = False, sample_limit: int = 10
):
    """
    Endpoint untuk detailed analysis dengan multiclass metrics dan review samples

    Args:
        include_samples: Whether to include sample correct/incorrect predictions
        sample_limit: Maximum number of samples to return per category
    """
    try:
        # Import multiclass function
        from UserCode.globalFunction.DFS_matrix import (
            akurasi_multiclass,
            detailed_confusion_matrix,
        )

        # Get basic results first
        basic_result = dfs_matrix(db)

        if basic_result.get("status") != "success":
            return basic_result

        # Fetch data again for detailed analysis
        data_review = review_Prosesing.review_status_all(db, terValidasi=True)
        review_valid = []
        for review in data_review:
            if review.get("id") and review.get("katagoriCode"):
                review_obj = katagori_review(
                    id=str(review["id"]), katagoriCode=review["katagoriCode"]
                )
                review_valid.append(review_obj)

        # Get predictions
        algorithm_result = algoritma_DFS.start_DFS(db, data_review)
        if isinstance(algorithm_result, tuple):
            update_data = algorithm_result[0]
        else:
            update_data = algorithm_result

        # Convert predictions
        processed_predictions = []
        for item in update_data:
            if isinstance(item, dict):
                pred_obj = katagori_review(
                    id=str(item["id"]), katagoriCode=item["katagoriCode"]
                )
                processed_predictions.append(pred_obj)
            else:
                processed_predictions.append(item)

        # Calculate detailed metrics
        multiclass_metrics = akurasi_multiclass(review_valid, processed_predictions)
        detailed_cm = detailed_confusion_matrix(review_valid, processed_predictions)

        # ===== DETAILED CATEGORY-WISE ANALYSIS =====
        category_performance = {}
        sample_correct = []
        sample_incorrect = []

        # Create lookup dictionary for original data with message content
        original_data_lookup = {
            str(r["id"]): {
                "katagoriCode": r["katagoriCode"],
                "msg_steaming": r.get("msg_steaming", ""),
                "full_data": r,
            }
            for r in data_review
            if r.get("id") and r.get("katagoriCode")
        }

        # Filter out Z_Z_0 categorizations for detailed analysis
        categorized_predictions = [
            r for r in processed_predictions if r.katagoriCode != "Z_Z_0"
        ]

        # Category-wise analysis
        for pred_review in categorized_predictions:
            review_id = str(pred_review.id)
            predicted_code = pred_review.katagoriCode

            if review_id not in original_data_lookup:
                continue

            original_code = original_data_lookup[review_id]["katagoriCode"]
            message_content = original_data_lookup[review_id]["msg_steaming"]

            # Initialize category performance tracking
            if original_code not in category_performance:
                category_performance[original_code] = {
                    "total": 0,
                    "correct": 0,
                    "accuracy": 0.0,
                    "predictions": {},  # Track what this category was predicted as
                }

            category_performance[original_code]["total"] += 1

            # Track prediction distribution
            if predicted_code not in category_performance[original_code]["predictions"]:
                category_performance[original_code]["predictions"][predicted_code] = 0
            category_performance[original_code]["predictions"][predicted_code] += 1

            is_correct = predicted_code == original_code
            if is_correct:
                category_performance[original_code]["correct"] += 1

            # Collect samples if requested
            if include_samples:
                sample_data = {
                    "review_id": review_id,
                    "original_category": original_code,
                    "predicted_category": predicted_code,
                    "message_preview": (
                        message_content[:200] + "..."
                        if len(message_content) > 200
                        else message_content
                    ),
                    "message_length": len(message_content),
                    "is_correct": is_correct,
                }

                if is_correct and len(sample_correct) < sample_limit:
                    sample_correct.append(sample_data)
                elif (
                    not is_correct and len(sample_incorrect) < sample_limit * 2
                ):  # More incorrect samples
                    sample_incorrect.append(sample_data)

        # Finalize category accuracy calculations
        for category, stats in category_performance.items():
            total = stats["total"]
            correct = stats["correct"]
            stats["accuracy"] = round((correct / total * 100), 2) if total > 0 else 0.0

            # Add percentage distribution of predictions
            stats["prediction_distribution"] = {
                pred_cat: {
                    "count": count,
                    "percentage": round((count / total * 100), 2) if total > 0 else 0.0,
                }
                for pred_cat, count in stats["predictions"].items()
            }

        # ===== PERFORMANCE INSIGHTS =====
        performance_insights = {
            "best_performing_categories": [],
            "worst_performing_categories": [],
            "most_confused_pairs": [],
            "z_z_0_analysis": {
                "total_unclassified": len(
                    [r for r in processed_predictions if r.katagoriCode == "Z_Z_0"]
                ),
                "unclassified_rate": 0.0,
            },
        }

        # Sort categories by performance
        sorted_categories = sorted(
            category_performance.items(), key=lambda x: x[1]["accuracy"], reverse=True
        )

        if sorted_categories:
            # Best performing (top 3)
            performance_insights["best_performing_categories"] = [
                {
                    "category": cat,
                    "accuracy": stats["accuracy"],
                    "total_reviews": stats["total"],
                }
                for cat, stats in sorted_categories[:3]
                if stats["accuracy"] > 0
            ]

            # Worst performing (bottom 3)
            performance_insights["worst_performing_categories"] = [
                {
                    "category": cat,
                    "accuracy": stats["accuracy"],
                    "total_reviews": stats["total"],
                }
                for cat, stats in sorted_categories[-3:]
                if stats["accuracy"] < 100
            ]

        # Calculate Z_Z_0 rate
        total_predictions = len(processed_predictions)
        if total_predictions > 0:
            performance_insights["z_z_0_analysis"]["unclassified_rate"] = round(
                (
                    performance_insights["z_z_0_analysis"]["total_unclassified"]
                    / total_predictions
                    * 100
                ),
                2,
            )

        # Find most confused category pairs
        confusion_pairs = {}
        for category, stats in category_performance.items():
            for pred_cat, distribution in stats["prediction_distribution"].items():
                if (
                    pred_cat != category and distribution["count"] > 1
                ):  # Significant confusion
                    pair_key = tuple(sorted([category, pred_cat]))
                    if pair_key not in confusion_pairs:
                        confusion_pairs[pair_key] = 0
                    confusion_pairs[pair_key] += distribution["count"]

        performance_insights["most_confused_pairs"] = [
            {
                "categories": list(pair),
                "confusion_count": count,
                "description": f"{pair[0]} ↔ {pair[1]}: {count} confusions",
            }
            for pair, count in sorted(
                confusion_pairs.items(), key=lambda x: x[1], reverse=True
            )[:5]
        ]

        # Combine with basic results
        detailed_result = basic_result.copy()
        detailed_result["multiclass_metrics"] = multiclass_metrics
        detailed_result["detailed_confusion_matrix"] = detailed_cm
        detailed_result["category_analysis"] = category_performance
        detailed_result["performance_insights"] = performance_insights

        if include_samples:
            detailed_result["samples"] = {
                "correct_predictions": sample_correct,
                "incorrect_predictions": sample_incorrect,
                "sample_stats": {
                    "correct_samples": len(sample_correct),
                    "incorrect_samples": len(sample_incorrect),
                    "total_categorized": len(categorized_predictions),
                },
            }

        # Add analysis summary
        detailed_result["analysis_summary"] = {
            "total_categories_analyzed": len(category_performance),
            "avg_category_accuracy": (
                round(
                    sum(stats["accuracy"] for stats in category_performance.values())
                    / len(category_performance),
                    2,
                )
                if category_performance
                else 0.0
            ),
            "categories_with_perfect_accuracy": len(
                [
                    cat
                    for cat, stats in category_performance.items()
                    if stats["accuracy"] == 100.0
                ]
            ),
            "categories_with_zero_accuracy": len(
                [
                    cat
                    for cat, stats in category_performance.items()
                    if stats["accuracy"] == 0.0
                ]
            ),
        }

        return detailed_result

    except Exception as e:
        return {
            "status": "error",
            "message": f"Detailed analysis failed: {str(e)}",
            "timestamp": datetime.now().isoformat(),
        }


@router.get("/DFS_matrix/summary")
def dfs_matrix_summary(db: Session = Depends(get_db)):
    """
    Quick summary endpoint tanpa detailed metrics
    """
    try:
        # Fetch data
        data_review = review_Prosesing.review_status_all(db, terValidasi=True)
        if not data_review:
            return {
                "status": "warning",
                "message": "No data found",
                "summary": {"total": 0, "success": 0, "failed": 0},
            }

        # Quick processing
        review_valid = [
            katagori_review(id=str(r["id"]), katagoriCode=r["katagoriCode"])
            for r in data_review
            if r.get("id") and r.get("katagoriCode")
        ]

        algorithm_result = algoritma_DFS.start_DFS(db, data_review)
        update_data = (
            algorithm_result[0]
            if isinstance(algorithm_result, tuple)
            else algorithm_result
        )

        # Quick summary only
        hasil_summary = data_Summary(review_valid, update_data)

        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "summary": hasil_summary,
            "quick_stats": {
                "success_rate": (
                    round(
                        (hasil_summary["sukses"] / hasil_summary["total_input"]) * 100,
                        2,
                    )
                    if hasil_summary["total_input"] > 0
                    else 0
                ),
                "failure_rate": (
                    round(
                        (hasil_summary["gagal"] / hasil_summary["total_input"]) * 100, 2
                    )
                    if hasil_summary["total_input"] > 0
                    else 0
                ),
            },
        }

    except Exception as e:
        return {
            "status": "error",
            "message": f"Summary calculation failed: {str(e)}",
            "timestamp": datetime.now().isoformat(),
        }
