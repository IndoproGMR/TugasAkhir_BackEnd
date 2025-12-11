# DFS_matrix.py - FIXED VERSION
from typing import List, Dict, Any
from collections import Counter, defaultdict
from UserCode.modelsData.modelsSchemas.stat_review import katagori_review
import numpy as np


def get_code(r):
    """Helper function to extract category code from katagori_review model"""
    if isinstance(r, katagori_review):
        return r.katagoriCode
    elif hasattr(r, "katagoriCode"):
        return r.katagoriCode
    elif isinstance(r, dict):
        return r["katagoriCode"]
    else:
        raise ValueError(f"Invalid review object type: {type(r)}")


def data_Summary(
    review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
) -> Dict[str, Any]:
    """
    Summary dengan 3 kategori: Sukses, Salah, Gagal
    - Sukses: valid == prediksi (termasuk Z_Z_0 == Z_Z_0)
    - Salah: valid != prediksi DAN prediksi bukan Z_Z_0
    - Gagal: valid != prediksi DAN prediksi adalah Z_Z_0 (padahal valid bukan Z_Z_0)
    - Total: Salah + Gagal
    """
    total_input = len(review_validasi)

    sukses = 0
    salah = 0
    gagal = 0
    total_gagal = 0

    for valid, pred in zip(review_validasi, review_prediksi):
        valid_code = get_code(valid)
        pred_code = get_code(pred)

        if valid_code == pred_code:
            # Prediksi tepat
            sukses += 1
        elif pred_code == "Z_Z_0":
            # Prediksi menghasilkan Z_Z_0 padahal seharusnya ada kategori
            gagal += 1
        else:
            # Prediksi salah tapi ada kategorinya
            salah += 1

    # Verifikasi total
    assert sukses + salah + gagal == total_input, "Total tidak sesuai!"
    total_gagal = salah + gagal

    # Get unique categories (exclude Z_Z_0)
    unique_categories = set(get_code(r) for r in review_validasi + review_prediksi)
    unique_categories.discard("Z_Z_0")

    # Category distribution
    prediction_counts = Counter(get_code(r) for r in review_prediksi)

    return {
        "total_input": total_input,
        "sukses": sukses,
        "salah": salah,
        "gagal": gagal,
        "total_gagal": total_gagal,
        "sukses_rate": round((sukses / total_input) * 100, 2) if total_input > 0 else 0,
        "salah_rate": round((salah / total_input) * 100, 2) if total_input > 0 else 0,
        "gagal_rate": round((gagal / total_input) * 100, 2) if total_input > 0 else 0,
        "unique_categories": len(unique_categories),
        "category_distribution": dict(prediction_counts),
    }


def multiclass_accuracy_fixed(
    review_validasi: List[katagori_review],
    review_prediksi: List[katagori_review],
    include_zz0: bool = True,
    # include_zz0: bool = False,
) -> Dict[str, Any]:
    """
    Fixed multiclass classification metrics with proper handling of Z_Z_0

    Calculates:
    - Overall accuracy (exact match including Z_Z_0)
    - Per-class precision, recall, F1 (excluding Z_Z_0 as a class)
    - Macro and weighted averages
    - Support for each class
    - Detailed Z_Z_0 analysis
    """
    assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"

    total_data = len(review_prediksi)
    if total_data == 0:
        return {"total_data": 0, "error": "No data to evaluate"}

    # Get true and predicted labels
    y_true = [get_code(r) for r in review_validasi]
    y_pred = [get_code(r) for r in review_prediksi]

    # Overall accuracy (exact match)
    correct_predictions = sum(1 for true, pred in zip(y_true, y_pred) if true == pred)
    overall_accuracy = correct_predictions / total_data

    # pilih kelas untuk per-class metrics
    if include_zz0:
        all_classes = sorted(set(y_true + y_pred))
    else:
        # Get all unique classes EXCLUDING Z_Z_0 for metric calculation
        all_classes = sorted(set(y_true + y_pred) - {"Z_Z_0"})

    # Per-class metrics (EXCLUDING Z_Z_0)
    class_metrics = {}

    macro_precision_sum = 0
    macro_recall_sum = 0
    macro_f1_sum = 0

    weighted_precision_sum = 0
    weighted_recall_sum = 0
    weighted_f1_sum = 0

    for class_label in all_classes:
        # Calculate TP, FP, FN for this class
        tp = sum(
            1
            for true, pred in zip(y_true, y_pred)
            if true == class_label and pred == class_label
        )
        fp = sum(
            1
            for true, pred in zip(y_true, y_pred)
            if true != class_label and pred == class_label
        )
        fn = sum(
            1
            for true, pred in zip(y_true, y_pred)
            if true == class_label and pred != class_label
        )
        tn = sum(
            1
            for true, pred in zip(y_true, y_pred)
            if true != class_label and pred != class_label
        )

        # Support (actual instances of this class in validation data)
        support = tp + fn

        # Calculate metrics for this class
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (
            (2 * precision * recall) / (precision + recall)
            if (precision + recall) > 0
            else 0.0
        )

        class_metrics[class_label] = {
            "precision": round(precision * 100, 2),
            "recall": round(recall * 100, 2),
            "f1_score": round(f1 * 100, 2),
            "support": support,
            "tp": tp,
            "fp": fp,
            "fn": fn,
        }

        # Add to macro averages
        macro_precision_sum += precision
        macro_recall_sum += recall
        macro_f1_sum += f1

        # Add to weighted averages (weighted by support)
        weighted_precision_sum += precision * support
        weighted_recall_sum += recall * support
        weighted_f1_sum += f1 * support

    # Calculate macro averages
    num_classes = len(all_classes)
    macro_precision = macro_precision_sum / num_classes if num_classes > 0 else 0.0
    macro_recall = macro_recall_sum / num_classes if num_classes > 0 else 0.0
    macro_f1 = macro_f1_sum / num_classes if num_classes > 0 else 0.0

    # Calculate weighted averages
    total_support = sum(class_metrics[cls]["support"] for cls in all_classes)
    weighted_precision = (
        weighted_precision_sum / total_support if total_support > 0 else 0.0
    )
    weighted_recall = weighted_recall_sum / total_support if total_support > 0 else 0.0
    weighted_f1 = weighted_f1_sum / total_support if total_support > 0 else 0.0

    # micro-average (global TP/FP/FN across classes)
    micro_tp = sum(m["tp"] for m in class_metrics.values())
    micro_fp = sum(m["fp"] for m in class_metrics.values())
    micro_fn = sum(m["fn"] for m in class_metrics.values())
    micro_precision = (
        micro_tp / (micro_tp + micro_fp) if (micro_tp + micro_fp) > 0 else 0.0
    )
    micro_recall = (
        micro_tp / (micro_tp + micro_fn) if (micro_tp + micro_fn) > 0 else 0.0
    )
    micro_f1 = (
        (2 * micro_precision * micro_recall) / (micro_precision + micro_recall)
        if (micro_precision + micro_recall) > 0
        else 0.0
    )

    # Detailed Z_Z_0 analysis
    z_z_0_analysis = {
        "total_predicted_as_z_z_0": sum(1 for pred in y_pred if pred == "Z_Z_0"),
        "total_actual_z_z_0": sum(1 for true in y_true if true == "Z_Z_0"),
        "correctly_predicted_z_z_0": sum(
            1
            for true, pred in zip(y_true, y_pred)
            if true == "Z_Z_0" and pred == "Z_Z_0"
        ),
        "false_z_z_0": sum(
            1
            for true, pred in zip(y_true, y_pred)
            if true != "Z_Z_0" and pred == "Z_Z_0"
        ),  # GAGAL
        "missed_z_z_0": sum(
            1
            for true, pred in zip(y_true, y_pred)
            if true == "Z_Z_0" and pred != "Z_Z_0"
        ),
    }

    z_z_0_analysis["z_z_0_prediction_rate"] = (
        round((z_z_0_analysis["total_predicted_as_z_z_0"] / total_data) * 100, 2)
        if total_data > 0
        else 0
    )

    z_z_0_analysis["false_z_z_0_rate"] = (
        round((z_z_0_analysis["false_z_z_0"] / total_data) * 100, 2)
        if total_data > 0
        else 0
    )

    return {
        "total_data": total_data,
        "correct_predictions": correct_predictions,
        "overall_accuracy": round(overall_accuracy * 100, 2),
        "macro_precision": round(macro_precision * 100, 2),
        "macro_recall": round(macro_recall * 100, 2),
        "macro_f1": round(macro_f1 * 100, 2),
        "weighted_precision": round(weighted_precision * 100, 2),
        "weighted_recall": round(weighted_recall * 100, 2),
        "weighted_f1": round(weighted_f1 * 100, 2),
        "micro_precision": round(micro_precision * 100, 2),
        "micro_recall": round(micro_recall * 100, 2),
        "micro_f1": round(micro_f1 * 100, 2),
        "class_metrics": class_metrics,
        "num_classes": num_classes,
        "class_list": all_classes,
        "z_z_0_analysis": z_z_0_analysis,
    }

    # return {
    #     "total_data": total_data,
    #     "correct_predictions": correct_predictions,
    #     "overall_accuracy": round(overall_accuracy * 100, 2),
    #     # Macro averages (unweighted) - EXCLUDING Z_Z_0
    #     "macro_precision": round(macro_precision * 100, 2),
    #     "macro_recall": round(macro_recall * 100, 2),
    #     "macro_f1": round(macro_f1 * 100, 2),
    #     # Weighted averages - EXCLUDING Z_Z_0
    #     "weighted_precision": round(weighted_precision * 100, 2),
    #     "weighted_recall": round(weighted_recall * 100, 2),
    #     "weighted_f1": round(weighted_f1 * 100, 2),
    #     # Per-class details (EXCLUDING Z_Z_0)
    #     "class_metrics": class_metrics,
    #     "num_classes": num_classes,
    #     "class_list": all_classes,
    #     # Z_Z_0 specific analysis
    #     "z_z_0_analysis": z_z_0_analysis,
    # }


def multiclass_confusion_matrix(
    review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
) -> Dict[str, Any]:
    """
    Create detailed multiclass confusion matrix
    """
    assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"

    y_true = [get_code(r) for r in review_validasi]
    y_pred = [get_code(r) for r in review_prediksi]

    # Get all unique labels (INCLUDING Z_Z_0 for confusion matrix)
    all_labels = sorted(set(y_true + y_pred))

    # Create confusion matrix
    confusion_matrix = defaultdict(lambda: defaultdict(int))

    for true_label, pred_label in zip(y_true, y_pred):
        confusion_matrix[true_label][pred_label] += 1

    # Convert to regular dict with all combinations
    matrix_dict = {}
    for true_label in all_labels:
        matrix_dict[true_label] = {}
        for pred_label in all_labels:
            matrix_dict[true_label][pred_label] = confusion_matrix[true_label][
                pred_label
            ]

    # Calculate row and column sums
    row_sums = {label: sum(matrix_dict[label].values()) for label in all_labels}
    col_sums = {
        label: sum(matrix_dict[row][label] for row in all_labels)
        for label in all_labels
    }

    # Calculate normalized matrix (percentages by row)
    normalized_matrix = {}
    for true_label in all_labels:
        normalized_matrix[true_label] = {}
        row_total = row_sums[true_label]
        for pred_label in all_labels:
            if row_total > 0:
                normalized_matrix[true_label][pred_label] = round(
                    (matrix_dict[true_label][pred_label] / row_total) * 100, 2
                )
            else:
                normalized_matrix[true_label][pred_label] = 0.0

    # Highlight Z_Z_0 issues
    z_z_0_issues = {}
    if "Z_Z_0" in all_labels:
        # Classes that are often predicted as Z_Z_0
        z_z_0_issues["classes_often_misclassified_as_z_z_0"] = [
            {
                "class": label,
                "count": matrix_dict[label].get("Z_Z_0", 0),
                "percentage": normalized_matrix[label].get("Z_Z_0", 0),
            }
            for label in all_labels
            if label != "Z_Z_0" and matrix_dict[label].get("Z_Z_0", 0) > 0
        ]
        z_z_0_issues["classes_often_misclassified_as_z_z_0"].sort(
            key=lambda x: x["count"], reverse=True
        )

    return {
        "confusion_matrix": matrix_dict,
        "normalized_matrix": normalized_matrix,
        "labels": all_labels,
        "row_sums": row_sums,
        "column_sums": col_sums,
        "total_predictions": len(y_pred),
        "diagonal_sum": sum(matrix_dict[label][label] for label in all_labels),
        "z_z_0_issues": z_z_0_issues,
    }


def classification_report_detailed(
    review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
) -> Dict[str, Any]:
    """
    Comprehensive classification report combining all metrics
    """
    # Get basic metrics
    accuracy_metrics = multiclass_accuracy_fixed(review_validasi, review_prediksi)
    confusion_metrics = multiclass_confusion_matrix(review_validasi, review_prediksi)
    summary_metrics = data_Summary(review_validasi, review_prediksi)

    # Additional analysis
    y_true = [get_code(r) for r in review_validasi]
    y_pred = [get_code(r) for r in review_prediksi]

    # Most confused classes (EXCLUDING Z_Z_0 predictions)
    confusion_pairs = []
    matrix = confusion_metrics["confusion_matrix"]

    for true_label in matrix:
        if true_label == "Z_Z_0":
            continue
        for pred_label in matrix[true_label]:
            # Exclude correct predictions and Z_Z_0 predictions
            if (
                true_label != pred_label
                and pred_label != "Z_Z_0"
                and matrix[true_label][pred_label] > 0
            ):
                confusion_pairs.append(
                    {
                        "true_class": true_label,
                        "predicted_as": pred_label,
                        "count": matrix[true_label][pred_label],
                        "percentage": confusion_metrics["normalized_matrix"][
                            true_label
                        ][pred_label],
                    }
                )

    # Sort by count descending
    confusion_pairs.sort(key=lambda x: x["count"], reverse=True)

    # Class distribution analysis
    true_distribution = Counter(y_true)
    pred_distribution = Counter(y_pred)

    # Performance insights
    best_classes = sorted(
        [
            {
                "class": cls,
                "f1_score": metrics["f1_score"],
                "support": metrics["support"],
            }
            for cls, metrics in accuracy_metrics["class_metrics"].items()
            if metrics["support"] > 0
        ],
        key=lambda x: x["f1_score"],
        reverse=True,
    )[:5]

    worst_classes = sorted(
        [
            {
                "class": cls,
                "f1_score": metrics["f1_score"],
                "support": metrics["support"],
            }
            for cls, metrics in accuracy_metrics["class_metrics"].items()
            if metrics["support"] > 0
        ],
        key=lambda x: x["f1_score"],
    )[:5]

    return {
        "summary": summary_metrics,
        "accuracy_metrics": accuracy_metrics,
        "confusion_matrix": confusion_metrics,
        "most_confused_pairs": confusion_pairs[:10],
        "class_distribution": {
            "true_labels": dict(true_distribution),
            "predicted_labels": dict(pred_distribution),
        },
        "performance_insights": {
            "best_performing_classes": best_classes,
            "worst_performing_classes": worst_classes,
        },
    }


# Binary classification for backward compatibility
def akurasi_fixed_binary(
    review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
) -> Dict[str, Any]:
    """
    Binary classification treating Z_Z_0 as negative class, all others as positive
    Kept for backward compatibility
    """
    assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"

    total_data = len(review_prediksi)
    if total_data == 0:
        return {"total_data": 0, "error": "No data to evaluate"}

    y_true = [get_code(r) for r in review_validasi]
    y_pred = [get_code(r) for r in review_prediksi]

    # Overall accuracy (exact match)
    benar = sum(1 for true, pred in zip(y_true, y_pred) if true == pred)
    overall_accuracy = benar / total_data

    # Binary classification: positive = any non-Z_Z_0, negative = Z_Z_0
    tp = sum(
        1 for true, pred in zip(y_true, y_pred) if true != "Z_Z_0" and pred != "Z_Z_0"
    )
    fp = sum(
        1 for true, pred in zip(y_true, y_pred) if true == "Z_Z_0" and pred != "Z_Z_0"
    )
    tn = sum(
        1 for true, pred in zip(y_true, y_pred) if true == "Z_Z_0" and pred == "Z_Z_0"
    )
    fn = sum(
        1 for true, pred in zip(y_true, y_pred) if true != "Z_Z_0" and pred == "Z_Z_0"
    )

    # Verify totals
    assert (
        tp + fp + tn + fn == total_data
    ), f"Binary metrics error: {tp + fp + tn + fn} != {total_data}"

    # Calculate binary metrics
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    f1 = (
        (2 * precision * recall) / (precision + recall)
        if (precision + recall) > 0
        else 0.0
    )

    return {
        "total_data": total_data,
        "benar": benar,
        "accuracy_total": round(overall_accuracy * 100, 2),
        "precision": round(precision * 100, 2),
        "recall": round(recall * 100, 2),
        "f1_score": round(f1 * 100, 2),
        "confusion_matrix": {"TP": tp, "FP": fp, "TN": tn, "FN": fn},
    }
