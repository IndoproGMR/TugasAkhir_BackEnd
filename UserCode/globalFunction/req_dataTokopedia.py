import json
import requests

from APP.config.log import debugProses
from UserCode.globalFunction.prosesing_raw import (
    RatingNTopicsReq,
    ReviewBarangReq,
    IndexReq,
)
from UserCode.globalFunction.dummyJson import dummy_index, dummy_review, dummy_topic
from UserCode.modelsData.modelsSchemas import new_input


def __getXVersion():
    return "73a9429"


def __getHeadersData():
    headers = {
        "sec-ch-ua-platform": '"Windows"',
        # "X-Version": __getXVersion(),
        "Referer": "https://www.tokopedia.com/",
        "sec-ch-ua": '"Not/A)Brand";v="8", "Chromium";v="126", "Google Chrome";v="126"',
        "x-price-center": "false",
        "sec-ch-ua-mobile": "?0",
        "X-Source": "tokopedia-lite",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64; ) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0.6478.61 Chrome/126.0.6478.61 Not/A)Brand/8  Safari/537.36",
        "accept": "*/*",
        "DNT": "1",
        "content-type": "application/json",
        "X-Tkpd-Lite-Service": "zeus",
    }

    return headers


def requests_indexBarang(productLink: str):
    json_data = [
        {
            "operationName": "getMiniProductInfo",
            "variables": {
                "productURL": productLink,
                "userLocation": {
                    "addressID": "",
                    "districtID": "2274",
                    "postalCode": "",
                    "latlon": "",
                },
            },
            "query": 'query getMiniProductInfo($productURL: String!, $userLocation: productrevUserLocation) {\n  productrevGetMiniProductInfo(productID: "", productURL: $productURL, userLocation: $userLocation) {\n    product {\n      id\n      name\n      thumbnailURL\n      originalPrice: price\n      status\n      stock\n      priceFmt\n      __typename\n    }\n    campaign {\n      isActive\n      discountPercentage\n      discountedPrice\n      __typename\n    }\n    shop {\n      id\n      name\n      badgeURL\n      isTokoNow\n      __typename\n    }\n    totalSoldFmt\n    totalDiscussion\n    hasVariant\n    hasCashback\n    buttonState\n    categoryTree {\n      id\n      name\n      title\n      breadcrumbURL\n      isAdult\n      __typename\n    }\n    __typename\n  }\n}\n',
        },
    ]

    response = requests.post(
        "https://gql.tokopedia.com/graphql/getMiniProductInfo",
        headers=__getHeadersData(),
        json=json_data,
    ).json()
    # response = str(response)
    # response = dummy_index()
    # debugProses(str(response))

    # response = response.replace("\n", " ")
    # response = json.loads(response)
    return IndexReq(response)


def requests_RatingNTopics(id_produk: str):
    json_data = [
        {
            "operationName": "productRatingAndTopics",
            "variables": {
                "productID": f"{id_produk}",
            },
            "query": "query productRatingAndTopics($productID: String!) {\n  productrevGetProductRatingAndTopics(productID: $productID) {\n    productID\n    rating {\n      positivePercentageFmt\n      ratingScore\n      totalRating\n      totalRatingWithImage\n      totalRatingTextAndImage\n      detail {\n        rate\n        totalReviews\n        formattedTotalReviews\n        percentageFloat\n        __typename\n      }\n      __typename\n    }\n    topics {\n      rating\n      ratingFmt\n      formatted\n      key\n      reviewCount\n      reviewCountFmt\n      show\n      __typename\n    }\n    availableFilters {\n      withAttachment\n      rating\n      topics\n      helpfulness\n      __typename\n    }\n    __typename\n  }\n}\n",
        },
    ]

    response = requests.post(
        "https://gql.tokopedia.com/graphql/productRatingAndTopics",
        headers=__getHeadersData(),
        json=json_data,
    ).json()

    # response = dummy_topic()

    return RatingNTopicsReq(response)


def requests_ReviewBarang(id_produk: str, totalReviews: int = 50):
    if totalReviews > 50:
        totalReviews = 50

    json_data = [
        {
            "operationName": "productReviewList",
            "variables": {
                "productID": f"{id_produk}",
                "page": 1,
                "limit": totalReviews,
                "sortBy": "informative_score desc",
                "filterBy": "rating=1,2,3",
            },
            "query": "query productReviewList($productID: String!, $page: Int!, $limit: Int!, $sortBy: String, $filterBy: String) {\n  productrevGetProductReviewList(productID: $productID, page: $page, limit: $limit, sortBy: $sortBy, filterBy: $filterBy) {\n    productID\n    list {\n      id: feedbackID\n      variantName\n      message\n      productRating\n      reviewCreateTime\n      reviewCreateTimestamp\n      isReportable\n      isAnonymous\n      imageAttachments {\n        attachmentID\n        imageThumbnailUrl\n        imageUrl\n        __typename\n      }\n      videoAttachments {\n        attachmentID\n        videoUrl\n        __typename\n      }\n      reviewResponse {\n        message\n        createTime\n        __typename\n      }\n      user {\n        userID\n        fullName\n        image\n        url\n        __typename\n      }\n      likeDislike {\n        totalLike\n        likeStatus\n        __typename\n      }\n      stats {\n        key\n        formatted\n        count\n        __typename\n      }\n      badRatingReasonFmt\n      __typename\n    }\n    shop {\n      shopID\n      name\n      url\n      image\n      __typename\n    }\n    hasNext\n    totalReviews\n    __typename\n  }\n}\n",
        },
    ]

    response = requests.post(
        "https://gql.tokopedia.com/graphql/productReviewList",
        headers=__getHeadersData(),
        json=json_data,
    ).json()

    # response = json.dumps(response)
    #
    # response = dummy_review()
    #
    # response = response.replace("\n", " ")
    # response = json.loads(response)
    #

    return ReviewBarangReq(response, id_produk)


def requests_ReviewBarang_temp(id_produk: str, totalReviews: int = 50):
    if totalReviews > 50:
        totalReviews = 50

    json_data = [
        {
            "operationName": "productReviewList",
            "variables": {
                "productID": f"{id_produk}",
                "page": 1,
                "limit": totalReviews,
                "sortBy": "informative_score desc",
                "filterBy": "rating=4,5",
            },
            "query": "query productReviewList($productID: String!, $page: Int!, $limit: Int!, $sortBy: String, $filterBy: String) {\n  productrevGetProductReviewList(productID: $productID, page: $page, limit: $limit, sortBy: $sortBy, filterBy: $filterBy) {\n    productID\n    list {\n      id: feedbackID\n      variantName\n      message\n      productRating\n      reviewCreateTime\n      reviewCreateTimestamp\n      isReportable\n      isAnonymous\n      imageAttachments {\n        attachmentID\n        imageThumbnailUrl\n        imageUrl\n        __typename\n      }\n      videoAttachments {\n        attachmentID\n        videoUrl\n        __typename\n      }\n      reviewResponse {\n        message\n        createTime\n        __typename\n      }\n      user {\n        userID\n        fullName\n        image\n        url\n        __typename\n      }\n      likeDislike {\n        totalLike\n        likeStatus\n        __typename\n      }\n      stats {\n        key\n        formatted\n        count\n        __typename\n      }\n      badRatingReasonFmt\n      __typename\n    }\n    shop {\n      shopID\n      name\n      url\n      image\n      __typename\n    }\n    hasNext\n    totalReviews\n    __typename\n  }\n}\n",
        },
    ]

    response = requests.post(
        "https://gql.tokopedia.com/graphql/productReviewList",
        headers=__getHeadersData(),
        json=json_data,
    ).json()

    # response = json.dumps(response)
    #
    # response = dummy_review()
    #
    # response = response.replace("\n", " ")
    # response = json.loads(response)
    #

    return ReviewBarangReq(response, id_produk)
