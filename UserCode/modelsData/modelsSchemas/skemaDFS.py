from pydantic import BaseModel


class rawReview(BaseModel):
    id: str
    msg_steaming: str
    katagoriCode: str


class hasilDFS(BaseModel):
    id: str
    katagoriCode: str
    path: str
    review: str
