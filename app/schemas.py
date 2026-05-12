"""Pydantic schemas for API I/O."""

from __future__ import annotations

import datetime as dt

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)
    full_name: str = ""


class UserRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    full_name: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=6)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class CourseBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    credits: int = Field(ge=1, le=30)
    default_value: int = Field(ge=0, le=100, default=5)


class CourseCreate(CourseBase):
    pass


class CourseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    credits: int | None = Field(default=None, ge=1, le=30)
    default_value: int | None = Field(default=None, ge=0, le=100)


class CourseRead(CourseBase):
    model_config = ConfigDict(from_attributes=True)

    id: int


class EnrollmentCreate(BaseModel):
    course_id: int
    status: str = "active"


class EnrollmentUpdate(BaseModel):
    status: str | None = Field(default=None, min_length=1, max_length=32)


class EnrollmentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    course_id: int
    status: str
    created_at: dt.datetime


class CourseCandidate(BaseModel):
    course_id: int
    value: int | None = Field(
        default=None,
        ge=0,
        le=1000,
        description="Optional override; falls back to course.default_value",
    )


class OptimalPlanRequest(BaseModel):
    max_credits: int = Field(ge=1, le=200)
    candidates: list[CourseCandidate]


class OptimalPlanResponse(BaseModel):
    selected_course_ids: list[int]
    total_credits: int
    total_value: int
    max_credits: int
