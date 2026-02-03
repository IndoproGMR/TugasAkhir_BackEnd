from pydantic import BaseModel


class chat(BaseModel):
    nama: str
    message: str


class ResolveIn(BaseModel):
    url: str


class CekDFS(BaseModel):
    id: str
    msg_steaming: str
