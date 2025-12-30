import json
import re
from typing import List
from urllib.parse import urlparse, urlunparse

import httpx
from fastapi import Depends, HTTPException, WebSocket
from pydantic import BaseModel
from sqlalchemy.orm import Session
from UserCode.globalFunction import algoritma_DFS
from UserCode.modelsData.modelsCRUD.stat_crud import getAksesLinkByID
from UserCode.modelsData.modelsSchemas import feutil

# from requests import auth
from UserCode.modelsData.modelsSchemas.skemaDFS import rawReview

from .baseRouter import *  # noqa: F403

router = APIRouter(  # noqa: F405
    # prefix="/",
    tags=["FE Util"],
)


active_connections: List[WebSocket] = []


async def broadcast(message: str):
    """Mengirim pesan ke semua koneksi aktif."""
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_text(message)
        except Exception as e:
            debugProses(f"Broadcast error: {e}")  # noqa: F405
            disconnected.append(connection)

    # Hapus koneksi yang sudah mati
    for conn in disconnected:
        if conn in active_connections:
            active_connections.remove(conn)


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Endpoint WebSocket untuk chat multi-tab."""
    await websocket.accept()
    active_connections.append(websocket)
    print("New connection accepted")

    try:
        while True:
            data = await websocket.receive_text()
            debugProses(data)  # noqa: F405

            try:
                # Validasi input JSON dengan Pydantic
                chat_data = feutil.chat(**json.loads(data))
                await broadcast(f"{chat_data.nama}: {chat_data.message}")

            except json.JSONDecodeError:
                # Jika bukan JSON, kirim sebagai pesan anon
                await broadcast(f"Anon: {data}")

            except Exception as e:
                print(f"Message handling error: {e}")

    except Exception as e:
        print(f"Connection error: {e}")

    finally:
        if websocket in active_connections:
            active_connections.remove(websocket)
        # await broadcast(f"seseorang disconnected")
        print("Connection closed")


class ResolveIn(BaseModel):
    url: str


def normalize_url(u: str) -> str:
    parsed = urlparse(u)
    parsed = parsed._replace(query="")
    return urlunparse(parsed)


async def getTokopediaRedirect(url: str) -> str:
    """
    Ambil redirect dari shortlink Tokopedia.
    Tidak follow_redirects supaya dapat header "Location".
    """
    async with httpx.AsyncClient(timeout=10.0, follow_redirects=False) as client:
        resp = await client.get(url)

        # Jika ada header redirect
        if "location" in resp.headers:
            return resp.headers["location"]

        # fallback cari link di body HTML
        body = resp.text or ""
        m = re.search(r'href=["\'](https?://[^"\']+)["\']', body)
        if m:
            return m.group(1)

        # fallback terakhir → kembalikan URL yang dipanggil
        return str(resp.url)


@router.post("/proxy")
async def resolve_url(payload: ResolveIn):
    url = payload.url.strip()

    # ------- 1. Validasi domain Tokopedia -------
    if "tokopedia.com" not in url:
        raise HTTPException(
            status_code=400, detail="Link tidak valid, bukan link Tokopedia"
        )

    target = ""

    try:
        parsed = urlparse(url)
        hostname = parsed.hostname or ""

        # ------- 2. Jika sudah www.tokopedia.com → tidak perlu redirect -------
        if hostname.startswith("www.tokopedia.com"):
            target = url

        # ------- 3. Jika short-link (tk.tokopedia.com / t tokopedia dll) → ambil redirect -------
        else:
            target = await getTokopediaRedirect(url)

    except httpx.RequestError as e:
        raise HTTPException(status_code=502, detail=f"Request error: {str(e)}")

    # ------- 4. Normalize URL -------
    try:
        final = normalize_url(target)
    except Exception:
        final = target

    return {"final": final}


class CekDFS(BaseModel):
    id: str
    msg_steaming: str


@router.post("/cekDFS")
def cekDFS(payload: CekDFS, db: Session = Depends(get_db)):  # noqa: F405
    # data = []
    # data.append({"id": payload.id, "msg_steaming": payload.msg_steaming})

    hasil, _, _ = algoritma_DFS.start_DFS(
        db,
        [rawReview(id=payload.id, msg_steaming=payload.msg_steaming, katagoriCode="")],
    )

    return {"data": hasil}


@router.get("/cekAksesLink")
def cekAksesLink(produkID: str, db: Session = Depends(get_db)):  # noqa: F405
    return {"data": getAksesLinkByID(db, produkID)}
