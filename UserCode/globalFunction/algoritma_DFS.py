import json
import re
import time

from APP.config.log import debugProses
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import katagorireview, review_Prosesing


def stem_word(word):
    suffixes = ["nya", "lah", "kah", "pun", "ku", "mu"]
    for suffix in suffixes:
        if word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def analyze_review(review_text, node_data, katagori):
    words = [stem_word(word) for word in re.findall(r"\w+", review_text.lower())]
    limit_word = node_data.get("$$LIMITWORD$$", 5)
    windows = (
        [words[i : i + limit_word] for i in range(len(words) - limit_word + 1)]
        if len(words) >= limit_word
        else [words]
    )

    all_nodes = [
        key
        for key in node_data.keys()
        if key not in {"$$START$$", "$$END$$", "$$LIMITWORD$$"}
    ]

    for window in windows:
        nodes_in_window = find_nodes_in_window(window, all_nodes)
        full_path = find_full_path(nodes_in_window, node_data, katagori)
        if full_path:
            formatted_path = ["$$START$$"] + full_path + ["$$END$$"]
            return {
                "Review": review_text,
                "Path": " > ".join(formatted_path),
                "Valid path": True,
            }
    return {"Review": review_text, "Path": "$$START$$", "Valid path": False}


def find_nodes_in_window(window, all_nodes):
    nodes = []
    max_length = max(len(node.split()) for node in all_nodes) if all_nodes else 1
    for i in range(len(window)):
        for l in range(1, max_length + 1):
            if i + l > len(window):
                continue
            candidate = " ".join(window[i : i + l])
            if candidate in all_nodes:
                nodes.append((candidate, i, i + l - 1))
    return nodes


def find_full_path(nodes_in_window, node_data, katagori):
    nodes_sorted = sorted(nodes_in_window, key=lambda x: x[1])
    for node in nodes_sorted:
        name, start, end = node
        if name in node_data["$$START$$"]:
            path = dfs(name, end, nodes_sorted, node_data, [name], katagori)
            if path:
                return path
    return None


def dfs(current_node, current_end, nodes_sorted, node_data, path, katagori):
    if current_node == katagori:
        return path
    if katagori in node_data.get(current_node, []):
        return path + [katagori]

    next_pos = current_end + 1
    next_nodes = [n for n in nodes_sorted if n[1] == next_pos]

    for next_node in next_nodes:
        next_name, next_start, next_end = next_node
        if next_name in node_data.get(current_node, []):
            new_path = dfs(
                next_name,
                next_end,
                nodes_sorted,
                node_data,
                path + [next_name],
                katagori,
            )
            if new_path:
                return new_path
    return None


def start_DFS(db: Session, data_review: list):
    # Ambil semua data kategori beserta node dan kodenya
    data_katagori = katagorireview.semuaNodeKatari(db)

    time_Start = time.perf_counter()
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
            result = analyze_review(
                review["msg_steaming"], root_node, katagori["katagoriReview"]
            )

            if result["Valid path"]:
                # Jika valid, tambahkan ke list update
                update_data.append(
                    {
                        "id": review["id"],
                        "katagoriCode": katagori_code,
                        "path": result["Path"],
                    }
                )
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
            {
                "id": review["id"],
                "katagoriCode": "Z_Z_0",
                "path": "$$START$$",
                # "path": review["Path"],
            }  # Default kategori
        )

    time_End = time.perf_counter()

    time_elapsed = time_End - time_Start

    return update_data, remaining_reviews, time_elapsed
