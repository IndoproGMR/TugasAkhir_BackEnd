import time
from datetime import datetime
from typing import Any, Dict, List

from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.globalFunction import algoritma_DFS

# Import the new fixed functions
from UserCode.globalFunction.DFS_matrix import (
    akurasi_fixed_binary,  # Old binary version
    classification_report_detailed,
    data_Summary,
    multiclass_accuracy_fixed,  # New multiclass version
    multiclass_confusion_matrix,
)
from UserCode.modelsData.modelsCRUD import review_Prosesing
from UserCode.modelsData.modelsSchemas.skemaDFS import hasilDFS, rawReview
from UserCode.modelsData.modelsSchemas.stat_review import katagori_review

from .baseRouter import *  # noqa: F403

router = APIRouter(  # noqa: F405
    prefix="/admin/local/Matrix",
    tags=["Data Matrix"],
)


@router.get("/DFS_matrix")
def dfs_matrix(db: Session = Depends(get_db)):  # noqa: F405
    """
    Endpoint untuk menjalankan DFS matrix evaluation dengan multiclass metrics
    """
    try:
        start_time = time.time()

        # Fetch validated reviews
        data_review = review_Prosesing.review_status_all(db, terValidasi=True)
        if not data_review:
            return {
                "status": "warning",
                "message": "No validated reviews found in database",
                "data_summary": {"total_input": 0, "sukses": 0, "salah": 0, "gagal": 0},
                "timestamp": datetime.now().isoformat(),
            }

        # Convert to katagori_review objects

        review_valid: list[katagori_review] = []
        review_valid = [
            katagori_review(id=str(review.id), katagoriCode=str(review.katagoriCode))
            for review in data_review
        ]

        if not review_valid:
            return {
                "status": "error",
                "message": "No valid review data could be processed",
                "timestamp": datetime.now().isoformat(),
            }

        print(f"Processing {len(review_valid)} validated reviews...")

        # Run DFS algorithm
        try:
            # algorithm_result = algoritma_DFS.start_DFS(db, data_review)
            update_data, remain_data, time_elapsed = algoritma_DFS.start_DFS(
                db, data_review
            )
            # print(algorithm_result)
            # return algorithm_result
        except Exception as e:
            return {
                "status": "error",
                "message": f"DFS algorithm failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
            }

        # Calculate metrics using NEW multiclass functions
        try:
            hasil_summary = data_Summary(review_valid, update_data)
            hasil_multiclass = multiclass_accuracy_fixed(review_valid, update_data)
            hasil_confusionMatrix = multiclass_confusion_matrix(
                review_valid, update_data
            )

            # Keep binary metrics for backward compatibility
            hasil_binary = akurasi_fixed_binary(review_valid, update_data)

        except Exception as e:
            return {
                "status": "error",
                "message": f"Metrics calculation failed: {str(e)}",
                "timestamp": datetime.now().isoformat(),
            }

        # Calculate total processing time
        total_time_elapsed = time.time() - start_time

        # Build comprehensive response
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
            # Main multiclass metrics
            "multiclass_metrics": hasil_multiclass,
            "confusion_matrix": hasil_confusionMatrix,
            # Binary metrics for compatibility
            "binary_metrics": hasil_binary,
            # Legacy format for backward compatibility
            "legacy_format": {
                "banyak_data": f"{hasil_summary['total_input']} Review diproses",
                "yang_berhasil": f"{hasil_summary['sukses']} Terkategorikan",
                "yang_gagal": f"{hasil_summary['gagal']} Gagal",
                "waktu_yang_diperlukan": round(total_time_elapsed, 4),
            },
        }

        # Generate warnings based on multiclass performance
        warnings = []

        # Check overall accuracy
        if hasil_multiclass.get("overall_accuracy", 0) < 70:
            warnings.append(
                f"Low overall accuracy: {hasil_multiclass.get('overall_accuracy', 0)}%. "
                "Consider algorithm tuning or data quality review."
            )

        # Check macro averages
        if hasil_multiclass.get("macro_f1", 0) < 60:
            warnings.append(
                f"Low macro F1-score: {hasil_multiclass.get('macro_f1', 0)}%. "
                "Some classes are performing poorly."
            )

        # Check for class imbalance issues
        if (
            hasil_multiclass.get("weighted_f1", 0) - hasil_multiclass.get("macro_f1", 0)
            > 20
        ):
            warnings.append(
                "Significant difference between macro and weighted F1 suggests class imbalance issues."
            )

        # Check Z_Z_0 rate
        z_z_0_rate = hasil_multiclass.get("z_z_0_analysis", {}).get(
            "unclassified_rate", 0
        )
        if z_z_0_rate > 30:
            warnings.append(
                f"High unclassified rate: {z_z_0_rate}% of reviews could not be categorized."
            )

        # Check for classes with very low performance
        poor_classes = [
            cls
            for cls, metrics in hasil_multiclass.get("class_metrics", {}).items()
            if metrics.get("f1_score", 0) < 50 and metrics.get("support", 0) > 5
        ]
        if poor_classes:
            warnings.append(
                f"Classes with poor performance (F1 < 50%): {', '.join(poor_classes[:5])}"
            )

        if warnings:
            response["warnings"] = warnings

        return response

    except Exception as e:
        return {
            "status": "error",
            "message": f"Unexpected error in DFS matrix calculation: {str(e)}",
            "timestamp": datetime.now().isoformat(),
            "error_type": type(e).__name__,
        }


@router.get("/DFS_matrix/comprehensive")
def dfs_matrix_comprehensive(
    db: Session = Depends(get_db),  # noqa: F405
    include_samples: bool = False,
    sample_limit: int = 1000,
):
    """
    Comprehensive multiclass analysis with detailed insights
    """
    try:
        start_time = time.time()

        # Fetch and prepare data (same as basic endpoint)
        data_review = review_Prosesing.review_status_all(db, terValidasi=True)
        if not data_review:
            return {
                "status": "warning",
                "message": "No validated reviews found in database",
            }

        review_valid: list[katagori_review] = []
        review_valid = [
            katagori_review(id=str(review.id), katagoriCode=str(review.katagoriCode))
            for review in data_review
        ]

        # return review_valid

        if not review_valid:
            return {"status": "error", "message": "No valid review data"}

        # Get predictions
        update_data, remain_data, time_elapsed = algoritma_DFS.start_DFS(
            db, data_review
        )
        # return update_data

        # Get comprehensive report
        comprehensive_report = classification_report_detailed(review_valid, update_data)

        # return comprehensive_report

        # Add samples if requested
        if include_samples:
            samples = get_prediction_samples(
                data_review, review_valid, update_data, sample_limit
            )
            comprehensive_report["samples"] = samples

        # Add processing info
        comprehensive_report["processing_info"] = {
            "total_reviews": len(review_valid),
            "algorithm_time": (
                round(time_elapsed, 4)
                if isinstance(time_elapsed, (int, float))
                else "N/A"
            ),
            "total_time": round(time.time() - start_time, 4),
        }

        comprehensive_report["status"] = "success"
        comprehensive_report["timestamp"] = datetime.now().isoformat()

        return comprehensive_report

    except Exception as e:
        return {
            "status": "error",
            "message": f"Comprehensive analysis failed: {str(e)}",
            "timestamp": datetime.now().isoformat(),
        }


@router.get("/DFS_matrix/summary")
def dfs_matrix_summary(db: Session = Depends(get_db)):  # noqa: F405
    """
    Quick summary endpoint with key multiclass metrics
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
        review_valid: list[katagori_review] = []
        review_valid = [
            katagori_review(id=str(review.id), katagoriCode=str(review.katagoriCode))
            for review in data_review
        ]

        algorithm_result = algoritma_DFS.start_DFS(db, data_review)
        update_data = (
            algorithm_result[0]
            if isinstance(algorithm_result, tuple)
            else algorithm_result
        )

        # Process predictions
        processed_predictions = []
        for item in update_data:
            if isinstance(item, dict):
                pred_obj = katagori_review(
                    id=str(item["id"]), katagoriCode=item["katagoriCode"]
                )
                processed_predictions.append(pred_obj)
            else:
                processed_predictions.append(item)

        # Quick metrics
        summary = data_Summary(review_valid, processed_predictions)
        multiclass_quick = multiclass_accuracy_fixed(
            review_valid, processed_predictions
        )

        return {
            "status": "success",
            "timestamp": datetime.now().isoformat(),
            "summary": summary,
            "quick_metrics": {
                "overall_accuracy": multiclass_quick.get("overall_accuracy", 0),
                "macro_f1": multiclass_quick.get("macro_f1", 0),
                "weighted_f1": multiclass_quick.get("weighted_f1", 0),
                "num_classes": multiclass_quick.get("num_classes", 0),
                "unclassified_rate": multiclass_quick.get("z_z_0_analysis", {}).get(
                    "unclassified_rate", 0
                ),
            },
            "legacy_stats": {
                "success_rate": (
                    round((summary["sukses"] / summary["total_input"]) * 100, 2)
                    if summary["total_input"] > 0
                    else 0
                ),
                "failure_rate": (
                    round((summary["gagal"] / summary["total_input"]) * 100, 2)
                    if summary["total_input"] > 0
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


def get_prediction_samples(
    original_data: List[rawReview],
    true_labels: List[katagori_review],
    predictions: List[hasilDFS],
    limit: int,
) -> Dict[str, Any]:
    """
    Helper function to get sample predictions for analysis
    (ID-aligned, DFS-safe)
    """

    # ===== LOOKUP TABLE =====
    data_lookup = {
        str(item.id): item
        for item in original_data
        if getattr(item, "id", None) is not None
    }

    true_map = {str(t.id): t.katagoriCode for t in true_labels}
    pred_map = {str(p.id): p for p in predictions}

    common_ids = list(set(true_map) & set(pred_map))

    correct_samples = []
    incorrect_samples = []
    by_category = {}

    for review_id in common_ids:
        true_code = true_map[review_id]
        prediction = pred_map[review_id]
        pred_code = prediction.katagoriCode
        path = prediction.path or []

        original_msg = ""
        if review_id in data_lookup:
            original_msg = data_lookup[review_id].msg_steaming or ""

        sample_data = {
            "review_id": review_id,
            "true_category": true_code,
            "predicted_category": pred_code,
            "message_preview": (
                original_msg[:250] + "..." if len(original_msg) > 250 else original_msg
            ),
            "path": path,
            "message_length": len(original_msg),
            "is_correct": true_code == pred_code,
        }

        # ===== COLLECT SAMPLES =====
        if true_code == pred_code and len(correct_samples) < limit:
            correct_samples.append(sample_data)
        elif true_code != pred_code and len(incorrect_samples) < limit * 2:
            incorrect_samples.append(sample_data)

        # ===== GROUP BY TRUE CATEGORY =====
        if true_code not in by_category:
            by_category[true_code] = {"correct": [], "incorrect": []}

        if true_code == pred_code and len(by_category[true_code]["correct"]) < 3:
            by_category[true_code]["correct"].append(sample_data)
        elif true_code != pred_code and len(by_category[true_code]["incorrect"]) < 3:
            by_category[true_code]["incorrect"].append(sample_data)

    return {
        "correct_predictions": correct_samples,
        "incorrect_predictions": incorrect_samples,
        "by_category": by_category,
        "sample_stats": {
            "correct_samples_collected": len(correct_samples),
            "incorrect_samples_collected": len(incorrect_samples),
            "categories_analyzed": len(by_category),
            "total_common_ids": len(common_ids),
        },
    }
