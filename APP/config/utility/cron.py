import time
from apscheduler.schedulers.background import BackgroundScheduler

import requests

from APP.config.log import LogProses

# Inisialisasi scheduler
scheduler = BackgroundScheduler()

link_utama = "http://localhost:8000/api/v1/local"


def safe_post(url):
    try:
        response = requests.post(f"{link_utama}/{url}", timeout=10)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        LogProses(f"Error saat mengakses {url}: {e}")
        # return {"message": -1}


# setiap 1 menit sekali
def req_CekIndex():
    respond = safe_post("cekIndex")
    if respond.get("message") == 0:
        req_CekTopic()

    # respond = requests.post(f"{link_utama}/cekIndex").json()
    # {"message":0}
    # bila respond 0 maka akan lanjut ke cekTopic
    LogProses(str(respond))


# setelah req_CekIndex 1 menit kemudian menjalankan cek topic
def req_CekTopic():
    respond = safe_post("cekTopic")
    if respond.get("message") == 0:
        req_CekReview_123()

    # respond = requests.post(f"{link_utama}/cekTopic").json()
    # {"message":0}
    # bila respond 0 maka akan lanjut ke cekReview_123
    LogProses(str(respond))


def req_CekReview_123():
    respond = safe_post("cekReview_123")
    if respond.get("message") == 0:
        req_CekReview_45()

    # respond = requests.post(f"{link_utama}/cekReview_123").json()
    # {"message":0}
    # bila respond 0 maka akan lanjut ke cekReview_45
    LogProses(str(respond))


def req_CekReview_45():
    respond = safe_post("cekReview_45")
    # req_CekSteaming()

    # respond = requests.post(f"{link_utama}/cekReview_45").json()
    LogProses(str(respond))


def req_CekSteaming():
    respond = requests.get(
        "http://localhost:8000/admin/local/prosesing/SteamingReview"
    ).json()
    LogProses(str(respond))



# Jadwalkan tugas setiap 10 detik (atau sesuaikan dengan kebutuhan)

# scheduler.add_job(req_CekIndex, "interval", seconds=60)
# scheduler.add_job(req_CekSteaming, "interval", seconds=180)

# scheduler.add_job(req_CekTopic, "interval", seconds=60)
# scheduler.add_job(req_CekReview_123, "interval", seconds=60)
# scheduler.add_job(req_CekReview_45, "interval", seconds=60)
