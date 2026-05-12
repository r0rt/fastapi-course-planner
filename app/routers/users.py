"""Users profile (protected)."""

from typing import Annotated

from fastapi import APIRouter, Depends

from app.deps import get_current_user
from app.models import User
from app.schemas import UserRead

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserRead)
def read_me(user: Annotated[User, Depends(get_current_user)]) -> User:
    """Return the authenticated user's profile."""
    return user
