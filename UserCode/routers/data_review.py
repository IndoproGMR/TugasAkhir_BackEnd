from fastapi import Depends
from sqlalchemy.orm import Session
from UserCode.modelsData.modelsCRUD import stat_crud

from .baseRouter import *  # noqa: F403

router = APIRouter(  # noqa: F405
    prefix="/api/v1/reviews",
    tags=["Review"],
)


@router.get("/{reviewID}")
def fullReview(reviewID: str, db: Session = Depends(get_db)):  # noqa: F405
    try:
        return {"data": stat_crud.dataReviewByID(db, reviewID)}
    except Exception as e:
        debugProses(str(e))  # noqa: F405
        return {"data": {}}
