# vim:fileencoding=utf-8:foldmethod=marker

# System {{{


from APP.config.dotenvfile import GetEnv  # noqa: F401
from APP.config.log import LogProses, debugProses  # noqa: F401

# from APP.config.util import Gen_Random_sha256, Gen_Random_string, Gen_Random_int
from APP.config.utility import randomGen  # noqa: F401
from APP.config.utility.util import Get_time_now  # noqa: F401

# from pathlib import Path
from fastapi import APIRouter, Request, Response, status  # noqa: F401
from fastapi.exceptions import HTTPException  # noqa: F401
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse  # noqa: F401

# INFO UPDATE PATH

# PATH_UPLOADFILE = Path(GetEnv("Folder.Upload.Path", "uploadFolder"))  # type: ignore
# PATH_TMP = Path("tmp")
# PATH_LOG = Path("log")


def redirect_url(url: str, statusCode=status.HTTP_301_MOVED_PERMANENTLY):
    return RedirectResponse(url, status_code=statusCode)


# }}}


# userCode {{{


# cache

from APP.config.manager import cachemanager  # noqa: E402

cache_manager = cachemanager.create()

# cache_manager.add("asd","asd",)
# cache_manager

# from APP.config.manager import filemanager

# globalFileProses = filemanager.create("tmp")


# DataBase Connections
from APP.config.manager.sqlmanager import SessionLocal, engine  # noqa: E402, F401


# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# }}}
