"""Pydantic request/response schemas — separate from ORM models on purpose,
so the API contract can evolve independently of the database schema."""
from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class HabitBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=500)


class HabitCreate(HabitBase):
    pass


class HabitRead(HabitBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: datetime
    current_streak: int = 0


class HabitLogCreate(BaseModel):
    completed_on: date
    notes: str | None = Field(default=None, max_length=300)


class HabitLogRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    habit_id: int
    completed_on: date
    notes: str | None = None
