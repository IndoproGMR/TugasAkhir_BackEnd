from typing import Any

from pydantic import BaseModel


class rawKatagori(BaseModel):
    katagoriReview: str
    node: Any
    katagoriCode: str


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
