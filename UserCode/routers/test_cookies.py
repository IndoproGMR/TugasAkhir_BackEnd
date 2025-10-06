from fastapi import WebSocket
from .baseRouter import *
import asyncio
import json


router = APIRouter(
    prefix="/test_login",
    tags=["demo"],
)


@router.get("/login")
def login():
    res = redirect_url("https://www.indoprogmr.my.id", status.HTTP_302_FOUND)

    res.set_cookie(
        key="test_main_auth",
        value="sekarang",
        secure=True,
        httponly=True,
        domain=".indoprogmr.my.id",
        samesite="none",
    )

    return res


@router.get("/chat")
def html_chat():
    head = f"""
    <head>
         <title>Chat</title>
    </head>
    """

    form = f"""
      <label>Nama: <input type="text" id="username" /></label>
         <form onsubmit="sendMessage(event)">
             <input type="text" id="messageText" autocomplete="off"/>
             <button>Send</button>
         </form>


    """

    body = f"""
    {form}
    <ul id='messages'></ul>
    """

    scrip = """
    <script>
        var ws = new WebSocket("ws://localhost:8000/test_login/ws");

        ws.onmessage = function(event) {
            var messages = document.getElementById('messages');
            var li = document.createElement('li');
            li.textContent = event.data;
            messages.appendChild(li);
        };

        function sendMessage(event) {
            var username = document.getElementById("username").value || "Anon";
            var message = document.getElementById("messageText").value;
            ws.send(JSON.stringify({ name: username, message: message }));
            document.getElementById("messageText").value = '';
            event.preventDefault();
        }
    </script>
    """

    html = f"""
    <!DOCTYPE html>
    <html>
        {head}
        <h1>WebSocket Chat</h1>
        {body}
{scrip}

    </html>
"""

    # html = """
    # <!DOCTYPE html>
    # <html>
    #     <head>
    #         <title>Chat</title>
    #     </head>
    #     <body>
    #         <h1>WebSocket Chat</h1>
    #         <form action="" onsubmit="sendMessage(event)">
    #             <input type="text" id="messageText" autocomplete="off"/>
    #             <button>Send</button>
    #         </form>
    #         <ul id='messages'>
    #         </ul>
    #         <script>
    #             // var ws = new WebSocket("ws://apiba.indoprogmr.my.id/test_login/ws");
    #             var ws = new WebSocket("ws://localhost:8000/test_login/ws");
    #
    #             ws.onmessage = function(event) {
    #                 var messages = document.getElementById('messages')
    #                 var message = document.createElement('li')
    #                 var content = document.createTextNode(event.data)
    #                 message.appendChild(content)
    #                 messages.appendChild(message)
    #             };
    #             function sendMessage(event) {
    #                 var input = document.getElementById("messageText")
    #                 ws.send(input.value)
    #                 input.value = ''
    #                 event.preventDefault()
    #             }
    #         </script>
    #     </body>
    # </html>
    # """

    return HTMLResponse(html)


active_connections = []  # daftar semua WebSocket yang terkoneksi


async def broadcast(message: str):
    for connection in active_connections:
        try:
            await connection.send_text(message)
        except:
            pass  # kalau koneksi udah mati, abaikan


@router.websocket("/ws")
async def websocket_endpoint2(websocket: WebSocket):
    await websocket.accept()
    active_connections.append(websocket)

    try:
        while True:
            data = await websocket.receive_text()
            try:
                parsed = json.loads(data)
                name = parsed.get("name", "Anon")
                message = parsed.get("message", "")
                await broadcast(f"{name}: {message}")
            except:
                await broadcast(f"Anon: {data}")
    except:
        pass
    finally:
        active_connections.remove(websocket)


# @router.websocket("/ws")
# async def websocket_endpoint1(websocket: WebSocket):
#     await websocket.accept()
#     active_connections.append(websocket)
#
#     try:
#         while True:
#             data = await websocket.receive_text()
#             print(data)
#             # Kirim balik ke semua koneksi (broadcast)
#             await broadcast(f"Message: {data}")
#     except:
#         pass
#     finally:
#         active_connections.remove(websocket)


# @router.websocket("/ws")
# async def websocket_endpoint(websocket: WebSocket):
#     await websocket.accept()
#     max_time = 5
#     time = 0
#
#     while True:
#         time = time + 1
#         if time > max_time:
#             time = 0
#             await websocket.send_text(f"aplikasi jalan")
#             debugProses("jalan")
#
#         data = await websocket.receive_text()
#         await websocket.send_text(f"Message text was: {data}")
#     # return {"message": "hello world"}
