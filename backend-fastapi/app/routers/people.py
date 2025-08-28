from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.common import ErrorBody
from app.schemas.people import PersonDetail
from app.services import people as people_service

router = APIRouter(prefix="/people", tags=["People"])

ERRORS = {
    400: {"model": ErrorBody},
    404: {"model": ErrorBody},
    500: {"model": ErrorBody},
}


@router.get("/{nconst}", response_model=PersonDetail, responses=ERRORS)
def get_person(
    nconst: str,
    sort: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> PersonDetail:
    return people_service.get_person(db, nconst, sort)
