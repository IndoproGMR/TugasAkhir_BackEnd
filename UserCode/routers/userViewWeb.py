from .baseRouter import *
from APP.config.View import view

router = APIRouter(
    # prefix="/",
    tags=["UI-HTML"],
)


@router.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return view(request, "index.html")


@router.get("/nodeEditor", response_class=HTMLResponse)
async def method_html(request: Request):
    return view(request, "NodeEditor4.html")
