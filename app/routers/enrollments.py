"""CRUD for enrollments (current user scope)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Course, Enrollment, User
from app.schemas import EnrollmentCreate, EnrollmentRead, EnrollmentUpdate

router = APIRouter(prefix="/enrollments", tags=["enrollments"])


@router.get("/me", response_model=list[EnrollmentRead])
def list_my_enrollments(
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[Enrollment]:
    """Protected: list enrollments for the authenticated user."""
    return list(db.scalars(select(Enrollment).where(Enrollment.user_id == user.id)))


@router.post("/me", response_model=EnrollmentRead, status_code=status.HTTP_201_CREATED)
def create_my_enrollment(
    body: EnrollmentCreate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> Enrollment:
    """Protected: enroll current user in a course."""
    course = db.get(Course, body.course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    exists = db.scalar(
        select(Enrollment).where(
            Enrollment.user_id == user.id,
            Enrollment.course_id == body.course_id,
        )
    )
    if exists:
        raise HTTPException(status_code=400, detail="Already enrolled")
    row = Enrollment(user_id=user.id, course_id=body.course_id, status=body.status)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.get("/me/{enrollment_id}", response_model=EnrollmentRead)
def get_my_enrollment(
    enrollment_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> Enrollment:
    row = db.get(Enrollment, enrollment_id)
    if row is None or row.user_id != user.id:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    return row


@router.put("/me/{enrollment_id}", response_model=EnrollmentRead)
def update_my_enrollment(
    enrollment_id: int,
    body: EnrollmentUpdate,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> Enrollment:
    row = db.get(Enrollment, enrollment_id)
    if row is None or row.user_id != user.id:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    if body.status is not None:
        row.status = body.status
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


@router.delete("/me/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_my_enrollment(
    enrollment_id: int,
    db: Annotated[Session, Depends(get_db)],
    user: Annotated[User, Depends(get_current_user)],
) -> None:
    row = db.get(Enrollment, enrollment_id)
    if row is None or row.user_id != user.id:
        raise HTTPException(status_code=404, detail="Enrollment not found")
    db.delete(row)
    db.commit()
