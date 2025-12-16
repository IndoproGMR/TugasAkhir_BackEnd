# DFS_matrix.py - FIXED VERSION
from collections import Counter, defaultdict
from typing import Any, Dict, List

# import numpy as np
from UserCode.modelsData.modelsSchemas.skemaDFS import hasilDFS
from UserCode.modelsData.modelsSchemas.stat_review import katagori_review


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
    review_validasi: List[katagori_review],
    review_prediksi: list[hasilDFS],
) -> Dict[str, Any]:
    """
    Summary dengan 3 kategori: Sukses, Salah, Gagal
    ID-based evaluation (AMAN untuk DFS)
    """

    # Build lookup
    valid_map = {str(r.id): get_code(r) for r in review_validasi}
    pred_map = {str(r.id): get_code(r) for r in review_prediksi}

    common_ids = set(valid_map) & set(pred_map)

    total_input = len(common_ids)

    sukses = salah = gagal = 0

    for rid in common_ids:
        valid_code = valid_map[rid]
        pred_code = pred_map[rid]

        if valid_code == pred_code:
            sukses += 1
        elif pred_code == "Z_Z_0":
            gagal += 1
        else:
            salah += 1

    total_gagal = salah + gagal

    # kategori valid (exclude Z_Z_0)
    unique_categories = {code for code in valid_map.values() if code != "Z_Z_0"}

    prediction_counts = Counter(pred_map.values())

    return {
        "total_input": total_input,
        "sukses": sukses,
        "salah": salah,
        "gagal": gagal,
        "total_gagal": total_gagal,
        "sukses_rate": round((sukses / total_input) * 100, 2) if total_input else 0,
        "salah_rate": round((salah / total_input) * 100, 2) if total_input else 0,
        "gagal_rate": round((gagal / total_input) * 100, 2) if total_input else 0,
        "unique_categories": len(unique_categories),
        "category_distribution": dict(prediction_counts),
    }


def multiclass_accuracy_fixed(
    review_validasi: List[katagori_review],
    review_prediksi: List[hasilDFS],
    include_zz0: bool = True,
) -> Dict[str, Any]:
    """
    Multiclass classification metrics with ID-aligned evaluation.
    """

    if not review_validasi or not review_prediksi:
        return {"total_data": 0, "error": "No data to evaluate"}

    # ===== ALIGN BY ID (WAJIB) =====
    true_map = {r.id: get_code(r) for r in review_validasi}
    pred_map = {r.id: get_code(r) for r in review_prediksi}

    # print(true_map)
    # print(pred_map)

    common_ids = sorted(set(true_map) & set(pred_map))

    if not common_ids:
        return {"total_data": 0, "error": "No matching IDs"}

    y_true = [true_map[i] for i in common_ids]
    y_pred = [pred_map[i] for i in common_ids]

    total_data = len(common_ids)

    # ===== OVERALL ACCURACY =====
    correct_predictions = sum(1 for t, p in zip(y_true, y_pred) if t == p)
    overall_accuracy = correct_predictions / total_data

    # ===== CLASS LIST =====
    all_classes = set(y_true) | set(y_pred)
    if not include_zz0:
        all_classes.discard("Z_Z_0")
    all_classes = sorted(all_classes)

    # ===== PER-CLASS METRICS =====
    class_metrics = {}

    macro_p = macro_r = macro_f1 = 0.0
    weighted_p = weighted_r = weighted_f1 = 0.0

    for cls in all_classes:
        tp = sum(1 for t, p in zip(y_true, y_pred) if t == cls and p == cls)
        fp = sum(1 for t, p in zip(y_true, y_pred) if t != cls and p == cls)
        fn = sum(1 for t, p in zip(y_true, y_pred) if t == cls and p != cls)

        support = tp + fn

        precision = tp / (tp + fp) if (tp + fp) else 0.0
        recall = tp / support if support else 0.0
        f1 = (
            (2 * precision * recall) / (precision + recall)
            if (precision + recall)
            else 0.0
        )

        class_metrics[cls] = {
            "precision": round(precision * 100, 2),
            "recall": round(recall * 100, 2),
            "f1_score": round(f1 * 100, 2),
            "support": support,
            "tp": tp,
            "fp": fp,
            "fn": fn,
        }

        macro_p += precision
        macro_r += recall
        macro_f1 += f1

        weighted_p += precision * support
        weighted_r += recall * support
        weighted_f1 += f1 * support

    num_classes = len(all_classes)
    total_support = sum(m["support"] for m in class_metrics.values())

    # ===== AVERAGES =====
    macro_precision = macro_p / num_classes if num_classes else 0
    macro_recall = macro_r / num_classes if num_classes else 0
    macro_f1 = macro_f1 / num_classes if num_classes else 0

    weighted_precision = weighted_p / total_support if total_support else 0
    weighted_recall = weighted_r / total_support if total_support else 0
    weighted_f1 = weighted_f1 / total_support if total_support else 0

    # ===== MICRO =====
    micro_tp = sum(m["tp"] for m in class_metrics.values())
    micro_fp = sum(m["fp"] for m in class_metrics.values())
    micro_fn = sum(m["fn"] for m in class_metrics.values())

    micro_precision = micro_tp / (micro_tp + micro_fp) if (micro_tp + micro_fp) else 0
    micro_recall = micro_tp / (micro_tp + micro_fn) if (micro_tp + micro_fn) else 0
    micro_f1 = (
        (2 * micro_precision * micro_recall) / (micro_precision + micro_recall)
        if (micro_precision + micro_recall)
        else 0
    )

    # ===== Z_Z_0 ANALYSIS =====
    z_z_0_analysis = {
        "total_predicted_as_z_z_0": y_pred.count("Z_Z_0"),
        "total_actual_z_z_0": y_true.count("Z_Z_0"),
        "correctly_predicted_z_z_0": sum(
            1 for t, p in zip(y_true, y_pred) if t == "Z_Z_0" and p == "Z_Z_0"
        ),
        "false_z_z_0": sum(
            1 for t, p in zip(y_true, y_pred) if t != "Z_Z_0" and p == "Z_Z_0"
        ),
        "missed_z_z_0": sum(
            1 for t, p in zip(y_true, y_pred) if t == "Z_Z_0" and p != "Z_Z_0"
        ),
    }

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


def multiclass_confusion_matrix(
    review_validasi: List[katagori_review],
    review_prediksi: list[hasilDFS],
) -> Dict[str, Any]:
    """
    ID-based multiclass confusion matrix (DFS-safe)
    """

    valid_map = {str(r.id): get_code(r) for r in review_validasi}
    pred_map = {str(r.id): get_code(r) for r in review_prediksi}

    common_ids = sorted(set(valid_map) & set(pred_map))

    y_true = [valid_map[i] for i in common_ids]
    y_pred = [pred_map[i] for i in common_ids]

    all_labels = sorted(set(y_true + y_pred))

    confusion = defaultdict(lambda: defaultdict(int))
    for t, p in zip(y_true, y_pred):
        confusion[t][p] += 1

    matrix = {t: {p: confusion[t].get(p, 0) for p in all_labels} for t in all_labels}

    row_sums = {t: sum(matrix[t].values()) for t in all_labels}
    col_sums = {p: sum(matrix[t][p] for t in all_labels) for p in all_labels}

    normalized = {}
    for t in all_labels:
        normalized[t] = {}
        for p in all_labels:
            normalized[t][p] = (
                round((matrix[t][p] / row_sums[t]) * 100, 2) if row_sums[t] > 0 else 0.0
            )

    z_z_0_issues = {}
    if "Z_Z_0" in all_labels:
        z_z_0_issues["classes_often_misclassified_as_z_z_0"] = sorted(
            [
                {
                    "class": t,
                    "count": matrix[t].get("Z_Z_0", 0),
                    "percentage": normalized[t].get("Z_Z_0", 0),
                }
                for t in all_labels
                if t != "Z_Z_0" and matrix[t].get("Z_Z_0", 0) > 0
            ],
            key=lambda x: x["count"],
            reverse=True,
        )

    return {
        "confusion_matrix": matrix,
        "normalized_matrix": normalized,
        "labels": all_labels,
        "row_sums": row_sums,
        "column_sums": col_sums,
        "total_predictions": len(common_ids),
        "diagonal_sum": sum(matrix[l][l] for l in all_labels),  # noqa: E741
        "z_z_0_issues": z_z_0_issues,
    }


# def classification_report_detailed(
#     review_validasi: List[katagori_review], review_prediksi: List[hasilDFS]
# ) -> Dict[str, Any]:
#     """
#     Comprehensive classification report combining all metrics
#     """
#     # Get basic metrics
#     accuracy_metrics = multiclass_accuracy_fixed(review_validasi, review_prediksi)
#     confusion_metrics = multiclass_confusion_matrix(review_validasi, review_prediksi)
#     summary_metrics = data_Summary(review_validasi, review_prediksi)

#     # Additional analysis
#     y_true = [get_code(r) for r in review_validasi]
#     y_pred = [get_code(r) for r in review_prediksi]

#     # Most confused classes (EXCLUDING Z_Z_0 predictions)
#     confusion_pairs = []
#     matrix = confusion_metrics["confusion_matrix"]

#     for true_label in matrix:
#         if true_label == "Z_Z_0":
#             continue
#         for pred_label in matrix[true_label]:
#             # Exclude correct predictions and Z_Z_0 predictions
#             if (
#                 true_label != pred_label
#                 and pred_label != "Z_Z_0"
#                 and matrix[true_label][pred_label] > 0
#             ):
#                 confusion_pairs.append(
#                     {
#                         "true_class": true_label,
#                         "predicted_as": pred_label,
#                         "count": matrix[true_label][pred_label],
#                         "percentage": confusion_metrics["normalized_matrix"][
#                             true_label
#                         ][pred_label],
#                     }
#                 )

#     # Sort by count descending
#     confusion_pairs.sort(key=lambda x: x["count"], reverse=True)

#     # Class distribution analysis
#     true_distribution = Counter(y_true)
#     pred_distribution = Counter(y_pred)

#     # Performance insights
#     best_classes = sorted(
#         [
#             {
#                 "class": cls,
#                 "f1_score": metrics["f1_score"],
#                 "support": metrics["support"],
#             }
#             for cls, metrics in accuracy_metrics["class_metrics"].items()
#             if metrics["support"] > 0
#         ],
#         key=lambda x: x["f1_score"],
#         reverse=True,
#     )[:5]

#     worst_classes = sorted(
#         [
#             {
#                 "class": cls,
#                 "f1_score": metrics["f1_score"],
#                 "support": metrics["support"],
#             }
#             for cls, metrics in accuracy_metrics["class_metrics"].items()
#             if metrics["support"] > 0
#         ],
#         key=lambda x: x["f1_score"],
#     )[:5]

#     return {
#         "summary": summary_metrics,
#         "accuracy_metrics": accuracy_metrics,
#         "confusion_matrix": confusion_metrics,
#         "most_confused_pairs": confusion_pairs[:10],
#         "class_distribution": {
#             "true_labels": dict(true_distribution),
#             "predicted_labels": dict(pred_distribution),
#         },
#         "performance_insights": {
#             "best_performing_classes": best_classes,
#             "worst_performing_classes": worst_classes,
#         },
#     }


def classification_report_detailed(
    review_validasi: List[katagori_review],
    review_prediksi: List[hasilDFS],
) -> Dict[str, Any]:
    """
    Comprehensive classification report (ID-based, DFS-safe)
    """

    # --- Core metrics (already ID-based internally) ---
    accuracy_metrics = multiclass_accuracy_fixed(review_validasi, review_prediksi)
    confusion_metrics = multiclass_confusion_matrix(review_validasi, review_prediksi)
    summary_metrics = data_Summary(review_validasi, review_prediksi)

    # --- Build ID-based alignment ---
    valid_map = {str(r.id): get_code(r) for r in review_validasi}
    pred_map = {str(r.id): get_code(r) for r in review_prediksi}

    common_ids = sorted(set(valid_map) & set(pred_map))

    y_true = [valid_map[i] for i in common_ids]
    y_pred = [pred_map[i] for i in common_ids]

    # --- Most confused class pairs (excluding Z_Z_0) ---
    confusion_pairs = []
    matrix = confusion_metrics["confusion_matrix"]
    normalized = confusion_metrics["normalized_matrix"]

    for true_label in matrix:
        if true_label == "Z_Z_0":
            continue
        for pred_label in matrix[true_label]:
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
                        "percentage": normalized[true_label][pred_label],
                    }
                )

    confusion_pairs.sort(key=lambda x: x["count"], reverse=True)

    # --- Class distribution (ID-based) ---
    true_distribution = Counter(y_true)
    pred_distribution = Counter(y_pred)

    # --- Performance insights ---
    class_metrics = accuracy_metrics["class_metrics"]

    best_classes = sorted(
        [
            {
                "class": cls,
                "f1_score": metrics["f1_score"],
                "support": metrics["support"],
            }
            for cls, metrics in class_metrics.items()
            if metrics["support"] > 0 and cls != "Z_Z_0"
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
            for cls, metrics in class_metrics.items()
            if metrics["support"] > 0 and cls != "Z_Z_0"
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
    review_validasi: List[katagori_review], review_prediksi: list[hasilDFS]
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
    assert tp + fp + tn + fn == total_data, (
        f"Binary metrics error: {tp + fp + tn + fn} != {total_data}"
    )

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
