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
from UserCode.modelsData.modelsCRUD import katagorireview, review_Prosesing
from UserCode.modelsData.modelsSchemas.stat_review import katagori_review

from .baseRouter import *

router = APIRouter(
    prefix="/admin/local/Matrix",
    tags=["Data Matrix"],
)


@router.get("/DFS_matrix")
def dfs_matrix(db: Session = Depends(get_db)):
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
            algorithm_result = algoritma_DFS.start_DFS(db, data_review)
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

        # Convert update_data to proper format
        if update_data and len(update_data) > 0:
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
    db: Session = Depends(get_db),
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

        review_valid = []
        for review in data_review:
            if review.get("id") and review.get("katagoriCode"):
                review_obj = katagori_review(
                    id=str(review["id"]), katagoriCode=review["katagoriCode"]
                )
                review_valid.append(review_obj)

        if not review_valid:
            return {"status": "error", "message": "No valid review data"}

        # Get predictions
        algorithm_result = algoritma_DFS.start_DFS(db, data_review)
        if isinstance(algorithm_result, tuple):
            update_data, time_elapsed = algorithm_result[0], algorithm_result[-1]
        else:
            update_data = algorithm_result
            time_elapsed = time.time() - start_time

        # Process predictions
        processed_predictions = []
        for item in update_data:
            if isinstance(item, dict) and item.get("id") and item.get("katagoriCode"):
                pred_obj = katagori_review(
                    id=str(item["id"]), katagoriCode=item["katagoriCode"]
                )
                processed_predictions.append(pred_obj)
            elif hasattr(item, "katagoriCode"):
                processed_predictions.append(item)

        if len(review_valid) != len(processed_predictions):
            return {"status": "error", "message": "Data length mismatch"}

        # Get comprehensive report
        comprehensive_report = classification_report_detailed(
            review_valid, processed_predictions
        )

        # Add samples if requested
        if include_samples:
            samples = get_prediction_samples(
                data_review, review_valid, processed_predictions, sample_limit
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
def dfs_matrix_summary(db: Session = Depends(get_db)):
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
    original_data: List[dict],
    true_labels: List[katagori_review],
    predictions: List[katagori_review],
    limit: int,
) -> Dict[str, Any]:
    """
    Helper function to get sample predictions for analysis
    """
    # Create lookup for original data
    data_lookup = {str(item["id"]): item for item in original_data if item.get("id")}

    correct_samples = []
    incorrect_samples = []
    by_category = {}

    for true_label, prediction in zip(true_labels, predictions):
        review_id = str(true_label.id)
        true_code = true_label.katagoriCode
        pred_code = prediction.katagoriCode

        # Get original message content
        original_msg = ""
        if review_id in data_lookup:
            original_msg = data_lookup[review_id].get("msg_steaming", "")

        sample_data = {
            "review_id": review_id,
            "true_category": true_code,
            "predicted_category": pred_code,
            "message_preview": (
                original_msg[:250] + "..." if len(original_msg) > 250 else original_msg
            ),
            "message_length": len(original_msg),
            "is_correct": true_code == pred_code,
        }

        # Collect samples by correctness
        if true_code == pred_code and len(correct_samples) < limit:
            correct_samples.append(sample_data)
        elif true_code != pred_code and len(incorrect_samples) < limit * 2:
            incorrect_samples.append(sample_data)

        # Collect samples by category
        if true_code not in by_category:
            by_category[true_code] = {"correct": [], "incorrect": []}

        if len(by_category[true_code]["correct"]) < 3 and true_code == pred_code:
            by_category[true_code]["correct"].append(sample_data)
        elif len(by_category[true_code]["incorrect"]) < 3 and true_code != pred_code:
            by_category[true_code]["incorrect"].append(sample_data)

    return {
        "correct_predictions": correct_samples,
        "incorrect_predictions": incorrect_samples,
        "by_category": by_category,
        "sample_stats": {
            "correct_samples_collected": len(correct_samples),
            "incorrect_samples_collected": len(incorrect_samples),
            "categories_analyzed": len(by_category),
        },
    }


# @router.get("/DFS_matrix/class_analysis/{class_name}")
# def analyze_specific_class(class_name: str, db: Session = Depends(get_db)):
#     """
#     Detailed analysis for a specific class/category
#     """
#     try:
#         # Fetch and prepare data
#         data_review = review_Prosesing.review_status_all(db, terValidasi=True)
#         if not data_review:
#             return {"status": "error", "message": "No data found"}

#         review_valid = [
#             katagori_review(id=str(r["id"]), katagoriCode=r["katagoriCode"])
#             for r in data_review
#             if r.get("id") and r.get("katagoriCode")
#         ]

#         # Get predictions
#         algorithm_result = algoritma_DFS.start_DFS(db, data_review)
#         update_data = (
#             algorithm_result[0]
#             if isinstance(algorithm_result, tuple)
#             else algorithm_result
#         )

#         processed_predictions = []
#         for item in update_data:
#             if isinstance(item, dict):
#                 pred_obj = katagori_review(
#                     id=str(item["id"]), katagoriCode=item["katagoriCode"]
#                 )
#                 processed_predictions.append(pred_obj)
#             else:
#                 processed_predictions.append(item)

#         # Filter data for the specific class
#         class_indices = [
#             i
#             for i, true_label in enumerate(review_valid)
#             if true_label.katagoriCode == class_name
#         ]

#         if not class_indices:
#             return {
#                 "status": "error",
#                 "message": f"Class '{class_name}' not found in validation data",
#             }

#         class_true = [review_valid[i] for i in class_indices]
#         class_pred = [processed_predictions[i] for i in class_indices]
#         class_original = [data_review[i] for i in class_indices]

#         # Calculate metrics for this class
#         from collections import Counter

#         # Basic stats
#         total_instances = len(class_true)
#         correct_predictions = sum(
#             1
#             for t, p in zip(class_true, class_pred)
#             if t.katagoriCode == p.katagoriCode
#         )
#         accuracy = (
#             (correct_predictions / total_instances) * 100 if total_instances > 0 else 0
#         )

#         # Prediction distribution
#         pred_distribution = Counter(p.katagoriCode for p in class_pred)

#         # Common misclassifications
#         misclassifications = [
#             {"predicted_as": p.katagoriCode, "count": 1}
#             for t, p in zip(class_true, class_pred)
#             if t.katagoriCode != p.katagoriCode
#         ]
#         misclass_counter = Counter(m["predicted_as"] for m in misclassifications)

#         # Sample messages
#         correct_samples = []
#         incorrect_samples = []

#         for i, (true_label, pred_label) in enumerate(zip(class_true, class_pred)):
#             original_data = class_original[i]
#             msg_content = original_data.get("msg_steaming", "")

#             sample = {
#                 "review_id": str(true_label.id),
#                 "predicted_category": pred_label.katagoriCode,
#                 "message_preview": (
#                     msg_content[:200] + "..." if len(msg_content) > 200 else msg_content
#                 ),
#                 "message_length": len(msg_content),
#             }

#             if true_label.katagoriCode == pred_label.katagoriCode:
#                 if len(correct_samples) < 5:
#                     correct_samples.append(sample)
#             else:
#                 if len(incorrect_samples) < 10:
#                     incorrect_samples.append(sample)

#         return {
#             "status": "success",
#             "class_name": class_name,
#             "timestamp": datetime.now().isoformat(),
#             "class_performance": {
#                 "total_instances": total_instances,
#                 "correct_predictions": correct_predictions,
#                 "accuracy": round(accuracy, 2),
#                 "error_rate": round(100 - accuracy, 2),
#             },
#             "prediction_distribution": dict(pred_distribution),
#             "common_misclassifications": [
#                 {
#                     "predicted_as": pred_class,
#                     "count": count,
#                     "percentage": round((count / total_instances) * 100, 2),
#                 }
#                 for pred_class, count in misclass_counter.most_common(5)
#             ],
#             "samples": {
#                 "correct_predictions": correct_samples,
#                 "incorrect_predictions": incorrect_samples,
#             },
#         }

#     except Exception as e:
#         return {
#             "status": "error",
#             "message": f"Class analysis failed: {str(e)}",
#             "timestamp": datetime.now().isoformat(),
#         }


# @router.get("/DFS_matrix/performance_comparison")
# def performance_comparison(db: Session = Depends(get_db), min_support: int = 5):
#     """
#     Compare performance across all classes with minimum support threshold
#     """
#     try:
#         # Get comprehensive analysis
#         comprehensive_result = dfs_matrix_comprehensive(db, include_samples=False)

#         if comprehensive_result.get("status") != "success":
#             return comprehensive_result

#         class_metrics = comprehensive_result.get("accuracy_metrics", {}).get(
#             "class_metrics", {}
#         )

#         # Filter classes by minimum support
#         filtered_classes = {
#             cls: metrics
#             for cls, metrics in class_metrics.items()
#             if metrics.get("support", 0) >= min_support
#         }

#         if not filtered_classes:
#             return {
#                 "status": "warning",
#                 "message": f"No classes found with minimum support of {min_support}",
#                 "all_classes": list(class_metrics.keys()),
#             }

#         # Sort classes by different metrics
#         performance_rankings = {
#             "by_f1_score": sorted(
#                 filtered_classes.items(), key=lambda x: x[1]["f1_score"], reverse=True
#             ),
#             "by_precision": sorted(
#                 filtered_classes.items(), key=lambda x: x[1]["precision"], reverse=True
#             ),
#             "by_recall": sorted(
#                 filtered_classes.items(), key=lambda x: x[1]["recall"], reverse=True
#             ),
#             "by_support": sorted(
#                 filtered_classes.items(), key=lambda x: x[1]["support"], reverse=True
#             ),
#         }

#         # Performance tiers
#         excellent_classes = [
#             cls
#             for cls, metrics in filtered_classes.items()
#             if metrics["f1_score"] >= 90
#         ]
#         good_classes = [
#             cls
#             for cls, metrics in filtered_classes.items()
#             if 70 <= metrics["f1_score"] < 90
#         ]
#         fair_classes = [
#             cls
#             for cls, metrics in filtered_classes.items()
#             if 50 <= metrics["f1_score"] < 70
#         ]
#         poor_classes = [
#             cls for cls, metrics in filtered_classes.items() if metrics["f1_score"] < 50
#         ]

#         # Calculate overall statistics
#         total_support = sum(metrics["support"] for metrics in filtered_classes.values())
#         avg_f1 = sum(
#             metrics["f1_score"] for metrics in filtered_classes.values()
#         ) / len(filtered_classes)

#         return {
#             "status": "success",
#             "timestamp": datetime.now().isoformat(),
#             "filter_criteria": {"min_support": min_support},
#             "summary_stats": {
#                 "total_classes_analyzed": len(filtered_classes),
#                 "total_support": total_support,
#                 "average_f1_score": round(avg_f1, 2),
#                 "performance_distribution": {
#                     "excellent (F1 >= 90%)": len(excellent_classes),
#                     "good (F1 70-89%)": len(good_classes),
#                     "fair (F1 50-69%)": len(fair_classes),
#                     "poor (F1 < 50%)": len(poor_classes),
#                 },
#             },
#             "performance_tiers": {
#                 "excellent": excellent_classes,
#                 "good": good_classes,
#                 "fair": fair_classes,
#                 "poor": poor_classes,
#             },
#             "rankings": {
#                 "top_10_by_f1": [
#                     {
#                         "class": cls,
#                         "f1_score": metrics["f1_score"],
#                         "support": metrics["support"],
#                     }
#                     for cls, metrics in performance_rankings["by_f1_score"][:10]
#                 ],
#                 "bottom_10_by_f1": [
#                     {
#                         "class": cls,
#                         "f1_score": metrics["f1_score"],
#                         "support": metrics["support"],
#                     }
#                     for cls, metrics in performance_rankings["by_f1_score"][-10:]
#                 ],
#                 "highest_precision": [
#                     {
#                         "class": cls,
#                         "precision": metrics["precision"],
#                         "support": metrics["support"],
#                     }
#                     for cls, metrics in performance_rankings["by_precision"][:5]
#                 ],
#                 "highest_recall": [
#                     {
#                         "class": cls,
#                         "recall": metrics["recall"],
#                         "support": metrics["support"],
#                     }
#                     for cls, metrics in performance_rankings["by_recall"][:5]
#                 ],
#             },
#             "detailed_metrics": {
#                 cls: {
#                     "precision": metrics["precision"],
#                     "recall": metrics["recall"],
#                     "f1_score": metrics["f1_score"],
#                     "support": metrics["support"],
#                 }
#                 for cls, metrics in filtered_classes.items()
#             },
#         }

#     except Exception as e:
#         return {
#             "status": "error",
#             "message": f"Performance comparison failed: {str(e)}",
#             "timestamp": datetime.now().isoformat(),
#         }
