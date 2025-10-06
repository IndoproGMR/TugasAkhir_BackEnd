from pydantic import BaseModel


class chat(BaseModel):
    nama: str
    message: str
