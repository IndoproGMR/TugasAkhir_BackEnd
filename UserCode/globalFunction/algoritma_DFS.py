import re
import time

from APP.config.log import LogProses, debugProses  # noqa: F401
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import katagorireview
from UserCode.modelsData.modelsSchemas.skemaDFS import hasilDFS, rawReview


def stem_word(word):
    suffixes = ["nya", "lah", "kah", "pun", "ku", "mu"]
    for suffix in suffixes:
        if word.endswith(suffix):
            return word[: -len(suffix)]
    return word


def analyze_review(review_text, node_data, katagori):
    # debugProses(katagori)
    # debugProses(review_text)

    words = [stem_word(word) for word in re.findall(r"\w+", review_text.lower())]
    limit_word = node_data.get("$$LIMITWORD$$", 6)
    # debugProses(limit_word)
    windows = (
        [words[i : i + limit_word] for i in range(len(words) - limit_word + 1)]
        if len(words) >= limit_word
        else [words]
    )
    # print(windows)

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
    # debugProses(all_nodes)
    # logProcesses(window)
    nodes = []
    max_length = max(len(node.split()) for node in all_nodes) if all_nodes else 1
    for i in range(len(window)):
        for l in range(1, max_length + 1):  # noqa: E741
            if i + l > len(window):
                continue
            candidate = " ".join(window[i : i + l])
            # print("in window:", candidate)
            if candidate in all_nodes:
                nodes.append((candidate, i, i + l - 1))
    # print("Nodes In Window:", nodes)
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


def start_DFS(
    db: Session,
    data_review: list[rawReview],
) -> tuple[list[hasilDFS], list[rawReview], float]:
    """
    Menjalankan DFS classification terhadap review berdasarkan urutan kategori.
    Mengembalikan:
    - hasil DFS
    - review yang tidak terklasifikasi
    - waktu eksekusi (detik)
    """

    data_katagori = katagorireview.semuaNodeKatari(db)

    start_time = time.perf_counter()

    results: list[hasilDFS] = []
    remaining_reviews: list[rawReview] = list(data_review)

    for katagori in data_katagori:
        next_remaining: list[rawReview] = []

        katagori_code = katagori.katagoriCode
        root_node = katagori.node

        for review in remaining_reviews:
            result = analyze_review(
                review.msg_steaming,
                root_node,
                katagori.katagoriReview,
            )

            if result.get("Valid path"):
                results.append(
                    hasilDFS(
                        id=review.id,
                        katagoriCode=katagori_code,
                        path=result.get("Path", ""),
                        review=result.get("Review", ""),
                    )
                )
            else:
                next_remaining.append(review)

        remaining_reviews = next_remaining

        if not remaining_reviews:
            break

    # Review yang tidak masuk kategori manapun
    for review in remaining_reviews:
        results.append(
            hasilDFS(
                id=review.id,
                katagoriCode="Z_Z_0",
                path="$$START$$",
                review="",
            )
        )

    elapsed_time = time.perf_counter() - start_time

    return results, remaining_reviews, elapsed_time
