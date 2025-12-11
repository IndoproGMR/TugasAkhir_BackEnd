import json

from APP.config.log import debugProses
from numpy.ma.core import prod
from UserCode.modelsData.modelsSchemas import new_input


def IndexReq(response) -> new_input.inToIndexTable:
    # debugProses(str(response))
    productInfo = response[0]["data"]["productrevGetMiniProductInfo"]
    # print(productInfo)

    id_produk = productInfo["product"]["id"]
    id_toko = productInfo["shop"]["id"]

    produk_name = productInfo["product"]["name"]
    produk_toko = productInfo["shop"]["name"]

    produk_harga = productInfo["product"]["originalPrice"]

    thumbnail = productInfo["product"]["thumbnailURL"]

    # debugProses(
    #     str(
    #         f"""
    #         data yang di proses
    #             {id_produk}
    #             {id_toko}
    #             {produk_name}
    #             {produk_toko}
    #             {produk_harga}
    #             {thumbnail}
    #     """
    #     )
    # )

    if productInfo["campaign"]["isActive"]:
        produk_harga = productInfo["campaign"]["discountedPrice"]

    return new_input.inToIndexTable(
        id_produk=id_produk,
        id_toko=id_toko,
        produk_name=produk_name,
        produk_toko=produk_toko,
        produk_harga=produk_harga,
        thumbnail=thumbnail,
    )


def RatingNTopicsReq(response) -> new_input.inToTopicTable:
    # Ekstrak data yang relevan
    data_rating = response[0]["data"]["productrevGetProductRatingAndTopics"]["rating"]
    data_topics = response[0]["data"]["productrevGetProductRatingAndTopics"]["topics"]

    # Format rating detail menjadi JSON string
    ratingRate = [
        {"rate": detail["rate"], "totalReviews": detail["totalReviews"]}
        for detail in data_rating["detail"]
    ]

    # Format topics menjadi JSON string
    topic_Barang = [
        {
            topic["key"]: {
                "rating": int(topic["rating"] * 10),  # Skala 10
                "count": topic["reviewCount"],
            }
        }
        for topic in data_topics
    ]

    # debugProses(
    #     str(
    #         f"""
    #     data_topics
    #             {response}
    #             {data_rating}
    #             {data_topics}
    #             {ratingRate}
    #             {topic_Barang}
    #     """
    #     )
    # )

    # Konversi data ke dalam bentuk schema
    return new_input.inToTopicTable(
        produk_rating=float(data_rating["ratingScore"]),
        ratingRate=json.dumps(ratingRate),
        totalRating_valid=data_rating["totalRatingTextAndImage"],
        totalRating_full=data_rating["totalRatingWithImage"],
        topic_Barang=json.dumps(topic_Barang),
    )


def ReviewBarangReq(response, id_produk) -> list[new_input.inToReviewTable]:
    # debugProses(str(response))
    response = json.dumps(response)

    # response = dummy_review()

    response = response.replace("\n", " ")
    response = json.loads(response)

    # Ekstrak data review
    reviews = response[0]["data"]["productrevGetProductReviewList"]["list"]
    # debugProses(str(reviews))

    # Map data review ke dalam format schema
    result: list[new_input.inToReviewTable] = []
    for review in reviews:
        hasImgVid = bool(
            review.get("imageAttachments") or review.get("videoAttachments")
        )
        result.append(
            new_input.inToReviewTable(
                produk_id=id_produk,
                review_id=review["id"],
                review_msg=review.get("message", ""),
                review_response=(
                    review["reviewResponse"]["message"]
                    if review.get("reviewResponse")
                    else ""
                ),
                review_rating=review["productRating"],
                review_badRating=review.get("badRatingReasonFmt", ""),
                review_totalLike=review["likeDislike"]["totalLike"],
                review_hasImgVid=hasImgVid,
                review_variantName=review.get("variantName", ""),
                user_isAnon=review["isAnonymous"],
                user_fullName=review["user"][
                    "fullName"
                ],  # hanya null tidak dapat mengammbil name
                user_stat_id=review["user"]["userID"],
                user_stat_totalFullReview=0,  # Placeholder jika data tidak ada
                user_stat_totalLike=review["likeDislike"]["totalLike"],
                review_create=review["reviewCreateTime"],
            )
        )
    return result
