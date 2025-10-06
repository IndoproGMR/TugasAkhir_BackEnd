from typing import List
from fastapi import WebSocket, Response, Form
from requests import auth
from .baseRouter import *
import json
from UserCode.modelsData.modelsSchemas import feutil


router = APIRouter(
    # prefix="/",
    tags=["FE Util"],
)


@router.get("/auth/login")
def login_page():

    # input username tanpa password

    html = """
    <html>
    <head>
        <title>Login</title>
    </head>
    <body>
        <h2>Login</h2>
        <form method="post" action="/auth/login">
            <input type="text" name="username" placeholder="Masukkan username" required />
            <button type="submit">Login</button>
        </form>
    </body>
    </html>
    """

    return HTMLResponse(html)


@router.post("/auth/login")
def login_logic(username: str = Form(...)):

    redirect_link = f"https://www.indoprogmr.my.id/popup-close?user={username}"

    res = redirect_url(redirect_link, status.HTTP_302_FOUND)

    res.set_cookie(
        key="auth_token",
        value="random-jwt-or-session-id",
        httponly=True,
        secure=True,
        samesite="none",
        domain=".indoprogmr.my.id",
    )

    res.set_cookie(
        key="username",
        value=username,
        httponly=False,
        domain=".indoprogmr.my.id",
        samesite="none",
        secure=True,
    )

    return res


# # from fastapi import Request
#
# @router.get("/auth/me")
# def get_me(request: Request):
#     username = request.cookies.get("username")
#     if username:
#         return {"username": username}
#     return {"username": "Anon"}

active_connections: List[WebSocket] = []


async def broadcast(message: str):
    """Mengirim pesan ke semua koneksi aktif."""
    disconnected = []
    for connection in active_connections:
        try:
            await connection.send_text(message)
        except Exception as e:
            debugProses(f"Broadcast error: {e}")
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
            debugProses(data)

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


# @router.get("/chat")
# def chat():
#     html = """
#
# <!DOCTYPE html>
# <html>
# <head>
#     <title>WebSocket Chat</title>
# </head>
# <body>
#     <input id="nama" placeholder="Nama">
#     <input id="message" placeholder="Pesan">
#     <button onclick="sendMessage()">Kirim</button>
#
#     <div id="chatbox"></div>
#
#     <script>
#         const ws = new WebSocket("ws://localhost:8000/ws");
#         ws.onmessage = event => {
#             const chatbox = document.getElementById("chatbox");
#             chatbox.innerHTML += `<div>${event.data}</div>`;
#         };
#
#         function sendMessage() {
#             const nama = document.getElementById("nama").value || "Anon";
#             const message = document.getElementById("message").value;
#             ws.send(JSON.stringify({ nama, message }));
#         }
#     </script>
# </body>
# </html>
#     """
#     return HTMLResponse(html)

# return {"message": "hello world"}
