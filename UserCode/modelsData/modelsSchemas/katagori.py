from pydantic import BaseModel


class initKatagori(BaseModel):
    katagoriReview: str
    jsonSave: str
    jsonCompiled: str
    katagoriCode: str
    bobot: int
    diskripsi: str


class saveDraf(BaseModel):
    katagoriReview: str
    jsonSave: str


class updateNode(saveDraf):
    jsonCompiled: str
