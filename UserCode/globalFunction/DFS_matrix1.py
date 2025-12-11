from typing import List
from APP.config.log import debugProses
from UserCode.modelsData.modelsSchemas.stat_review import katagori_review
from collections import Counter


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
):
    """Summary of prediction results"""
    total_input = len(review_validasi)
    sukses = sum(1 for r in review_prediksi if get_code(r) != "Z_Z_0")
    gagal = sum(1 for r in review_prediksi if get_code(r) == "Z_Z_0")
    return {
        "total_input": total_input,
        "sukses": sukses,
        "gagal": gagal,
    }


def akurasi_fixed(
    review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
):
    """
    Fixed evaluation metrics with correct mathematical definitions

    Assumes binary classification:
    - Positive class: Any category except Z_Z_0
    - Negative class: Z_Z_0 (unknown/unclassified)
    """
    assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"

    total_data = len(review_prediksi)
    if total_data == 0:
        return {
            "total_data": 0,
            "benar": 0,
            "accuracy_total": 0,
            "accuracy": 0,
            "precision": 0,
            "recall": 0,
            "f1_score": 0,
        }

    # Overall accuracy (exact match)
    benar = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        if get_code(v) == get_code(p)
    )

    # Binary classification metrics
    # TP: Correctly predicted positive (non-Z_Z_0 predicted as non-Z_Z_0 AND correct)
    TP = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        # if get_code(v) != "Z_Z_0" and get_code(p) != "Z_Z_0" or get_code(v) == get_code(p)
        # if get_code(v) != "Z_Z_0" and get_code(p) != "Z_Z_0" and get_code(v) == get_code(p)
        if get_code(v) != "Z_Z_0" and get_code(p) != "Z_Z_0"
    )

    # FP: Incorrectly predicted positive (Z_Z_0 predicted as non-Z_Z_0)
    FP = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        if get_code(v) == "Z_Z_0" and get_code(p) != "Z_Z_0"
    )

    # TN: Correctly predicted negative (Z_Z_0 predicted as Z_Z_0)
    TN = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        if get_code(v) == "Z_Z_0" and get_code(p) == "Z_Z_0"
    )

    # FN: Incorrectly predicted negative (non-Z_Z_0 predicted as Z_Z_0)
    FN = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        if get_code(v) != "Z_Z_0" and get_code(p) == "Z_Z_0"
    )

    # Verify: TP + FP + TN + FN should equal total_data
    assert (
        TP + FP + TN + FN == total_data
    ), f"Metric calculation error: {TP + FP + TN + FN} != {total_data}"

    # Calculate metrics
    accuracy_total = benar / total_data
    # accuracy_binary = (TP + TN) / total_data  # This should be same as accuracy_total for binary

    precision = TP / (TP + FP) if (TP + FP) > 0 else 0
    recall = TP / (TP + FN) if (TP + FN) > 0 else 0
    f1 = (
        2 * (precision * recall) / (precision + recall)
        if (precision + recall) > 0
        else 0
    )

    return {
        "total_data": total_data,
        "benar": benar,
        "accuracy_total": round(accuracy_total * 100, 2),
        # "accuracy_binary": round(accuracy_binary * 100, 2),
        "precision": round(precision * 100, 2),
        "recall": round(recall * 100, 2),
        "f1_score": round(f1 * 100, 2),
        "confusion_matrix": {"TP": TP, "FP": FP, "TN": TN, "FN": FN},
    }


def akurasi_multiclass(
    review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
):
    """
    Multiclass evaluation metrics
    Treats each category as separate class
    """
    assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"

    total_data = len(review_prediksi)
    if total_data == 0:
        return {}

    # Get all unique categories
    all_categories = set()
    for v, p in zip(review_validasi, review_prediksi):
        all_categories.add(get_code(v))
        all_categories.add(get_code(p))

    # Overall accuracy
    benar = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        if get_code(v) == get_code(p)
    )
    overall_accuracy = benar / total_data

    # Per-class metrics
    class_metrics = {}
    macro_precision = 0
    macro_recall = 0
    macro_f1 = 0

    for category in all_categories:
        # For this category as positive class
        tp = sum(
            1
            for v, p in zip(review_validasi, review_prediksi)
            if get_code(v) == category and get_code(p) == category
        )
        fp = sum(
            1
            for v, p in zip(review_validasi, review_prediksi)
            if get_code(v) != category and get_code(p) == category
        )
        fn = sum(
            1
            for v, p in zip(review_validasi, review_prediksi)
            if get_code(v) == category and get_code(p) != category
        )
        tn = sum(
            1
            for v, p in zip(review_validasi, review_prediksi)
            if get_code(v) != category and get_code(p) != category
        )

        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = (
            2 * (precision * recall) / (precision + recall)
            if (precision + recall) > 0
            else 0
        )

        class_metrics[category] = {
            "precision": round(precision * 100, 2),
            "recall": round(recall * 100, 2),
            "f1_score": round(f1 * 100, 2),
            "support": tp + fn,  # actual instances of this class
            "confusion": {"TP": tp, "FP": fp, "FN": fn, "TN": tn},
        }

        macro_precision += precision
        macro_recall += recall
        macro_f1 += f1

    # Macro averages
    num_classes = len(all_categories)
    macro_precision /= num_classes
    macro_recall /= num_classes
    macro_f1 /= num_classes

    return {
        "total_data": total_data,
        "benar": benar,
        "overall_accuracy": round(overall_accuracy * 100, 2),
        "macro_precision": round(macro_precision * 100, 2),
        "macro_recall": round(macro_recall * 100, 2),
        "macro_f1": round(macro_f1 * 100, 2),
        "class_metrics": class_metrics,
        "num_classes": num_classes,
    }


def confusion_Matrix_fixed(
    review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
):
    """
    Fixed confusion matrix calculation
    """
    assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"

    # Binary confusion matrix (Z_Z_0 vs non-Z_Z_0)
    TP = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        # if get_code(v) != "Z_Z_0" and get_code(p) != "Z_Z_0" and get_code(v) == get_code(p)
        if get_code(v) != "Z_Z_0" and get_code(p) != "Z_Z_0"
    )

    FP = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        if get_code(v) == "Z_Z_0" and get_code(p) != "Z_Z_0"
    )

    TN = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        if get_code(v) == "Z_Z_0" and get_code(p) == "Z_Z_0"
    )

    FN = sum(
        1
        for v, p in zip(review_validasi, review_prediksi)
        if get_code(v) != "Z_Z_0" and get_code(p) == "Z_Z_0"
    )

    return {
        "true_positive": TP,
        "false_positive": FP,
        "true_negative": TN,
        "false_negative": FN,
        "total": TP + FP + TN + FN,
    }


def detailed_confusion_matrix(
    review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
):
    """
    Detailed multiclass confusion matrix
    """
    assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"

    # Create confusion matrix
    confusion_counts = Counter()

    for v, p in zip(review_validasi, review_prediksi):
        true_label = get_code(v)
        pred_label = get_code(p)
        confusion_counts[(true_label, pred_label)] += 1

    # Get all unique labels
    all_labels = set()
    for true_label, pred_label in confusion_counts.keys():
        all_labels.add(true_label)
        all_labels.add(pred_label)

    all_labels = sorted(list(all_labels))

    # Create matrix
    matrix = {}
    for true_label in all_labels:
        matrix[true_label] = {}
        for pred_label in all_labels:
            matrix[true_label][pred_label] = confusion_counts.get(
                (true_label, pred_label), 0
            )

    return {
        "matrix": matrix,
        "labels": all_labels,
        "total_predictions": len(review_prediksi),
    }


# def data_Summary(
#     review_validasi: List[katagori_review], review_prediksi: List[katagori_review]
# ):
#     total_input = len(review_validasi)
#     sukses = sum(1 for r in review_prediksi if get_code(r) != "Z_Z_0")
#     gagal = sum(1 for r in review_prediksi if get_code(r) == "Z_Z_0")
#
#     return {
#         "total_input": total_input,
#         "sukses": sukses,
#         "gagal": gagal,
#     }
#
#
# def akurasi(review_validasi: List, review_prediksi: List):
#     assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"
#
#     total_data = len(review_prediksi)
#
#     # data yang di gunakan itu (review_validasi.katagoriCode == review_prediksi.katagoriCode)
#     benar = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) == get_code(p)
#     )
#
#     # accuracy = benar / total_data if total_data else 0
#
#     # hitung TP, FP, FN, TN
#
#     # bila semua selain Z_Z_0 ada
#     TP = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) != "Z_Z_0" and get_code(p) != "Z_Z_0"
#     )
#
#     # bila review_validasi Z_Z_0 tapi tidak di review_prediksi
#     FP = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) == "Z_Z_0" and get_code(p) != "Z_Z_0"
#     )
#
#     # bila semua Z_Z_0 ada
#     TN = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) == "Z_Z_0" and get_code(p) == "Z_Z_0"
#     )
#
#     # bila review_prediksi Z_Z_0 tapi tidak di review_validasi
#     FN = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) != "Z_Z_0" and get_code(p) == "Z_Z_0"
#     )
#
#     accuracy_total = benar / total_data if total_data else 0
#     accuracy = (TP + TN) / (TP + FP + FN + TN) if (TP + FP) else 0
#     precision = TP / (TP + FP) if (TP + FP) else 0
#     recall = TP / (TP + FN) if (TP + FN) else 0
#     f1 = (
#         2 * ((precision * recall) / (precision + recall)) if (precision + recall) else 0
#     )
#
#     return {
#         "total_data": total_data,
#         "benar": benar,
#         "accuracy_total": round(accuracy_total * 100, 2),
#         "accuracy": round(accuracy * 100, 2),
#         "precision": round(precision * 100, 2),
#         "recall": round(recall * 100, 2),
#         "f1_score": round(f1 * 100, 2),
#     }
#
#
# def confusion_Matrix(review_validasi: List, review_prediksi: List):
#     assert len(review_validasi) == len(review_prediksi), "Jumlah data tidak sama"
#
#     # bila semua selain Z_Z_0 ada
#     TP = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) != "Z_Z_0" and get_code(p) != "Z_Z_0"
#     )
#
#     # bila review_validasi Z_Z_0 tapi tidak di review_prediksi
#     FP = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) == "Z_Z_0" and get_code(p) != "Z_Z_0"
#     )
#
#     # bila semua Z_Z_0 ada
#     TN = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) == "Z_Z_0" and get_code(p) == "Z_Z_0"
#     )
#
#     # bila review_prediksi Z_Z_0 tapi tidak di review_validasi
#     FN = sum(
#         1
#         for v, p in zip(review_validasi, review_prediksi)
#         if get_code(v) != "Z_Z_0" and get_code(p) == "Z_Z_0"
#     )
#
#     return {
#         "true_positive": TP,
#         "false_positive": FP,
#         "true_negative": TN,
#         "false_negative": FN,
#     }
