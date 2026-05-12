"""Business endpoint: optimal course selection (0/1 knapsack)."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.algorithms import KnapsackItem, knapsack_01
from app.database import get_db
from app.deps import get_current_user
from app.models import Course, User
from app.schemas import OptimalPlanRequest, OptimalPlanResponse

router = APIRouter(prefix="/plan", tags=["planning"])


@router.post("/optimal-courses", response_model=OptimalPlanResponse)
def optimal_courses(
    body: OptimalPlanRequest,
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(get_current_user)],
) -> OptimalPlanResponse:
    """
    Select a subset of candidate courses maximizing total value without
    exceeding max_credits (0/1 knapsack, dynamic programming).
    """
    if not body.candidates:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="candidates must not be empty",
        )

    items: list[KnapsackItem] = []
    seen: set[int] = set()
    for c in body.candidates:
        if c.course_id in seen:
            continue
        seen.add(c.course_id)
        course = db.get(Course, c.course_id)
        if course is None:
            raise HTTPException(status_code=404, detail=f"Course {c.course_id} not found")
        if course.credits <= 0:
            raise HTTPException(status_code=400, detail=f"Invalid credits for course {c.course_id}")
        value = c.value if c.value is not None else course.default_value
        items.append(KnapsackItem(item_id=course.id, weight=course.credits, value=value))

    selected, total_credits, total_value = knapsack_01(items, body.max_credits)
    return OptimalPlanResponse(
        selected_course_ids=selected,
        total_credits=total_credits,
        total_value=total_value,
        max_credits=body.max_credits,
    )
