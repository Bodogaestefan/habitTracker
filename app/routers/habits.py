from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.repository import HabitRepository
from app.services import HabitService

router = APIRouter(prefix="/habits", tags=["habits"])


def get_service(db: Session = Depends(get_db)) -> HabitService:
    return HabitService(HabitRepository(db))


def _to_read(habit, service: HabitService) -> schemas.HabitRead:
    read = schemas.HabitRead.model_validate(habit)
    read.current_streak = service.current_streak(habit.id)
    return read

@router.delete("/{habit_id}/logs", status_code=status.HTTP_204_NO_CONTENT)
def reset_streak(habit_id: int, service: HabitService = Depends(get_service)):
    service.reset_streak(habit_id)

@router.post("", response_model=schemas.HabitRead, status_code=status.HTTP_201_CREATED)
def create_habit(data: schemas.HabitCreate, service: HabitService = Depends(get_service)):
    habit = service.create_habit(data)
    return _to_read(habit, service)


@router.get("", response_model=list[schemas.HabitRead])
def list_habits(service: HabitService = Depends(get_service)):
    return [_to_read(h, service) for h in service.list_habits()]


@router.get("/{habit_id}", response_model=schemas.HabitRead)
def get_habit(habit_id: int, service: HabitService = Depends(get_service)):
    habit = service.get_habit_or_404(habit_id)
    return _to_read(habit, service)


@router.delete("/{habit_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_habit(habit_id: int, service: HabitService = Depends(get_service)):
    service.delete_habit(habit_id)


@router.post(
    "/{habit_id}/logs",
    response_model=schemas.HabitLogRead,
    status_code=status.HTTP_201_CREATED,
)
def log_completion(
    habit_id: int,
    data: schemas.HabitLogCreate,
    service: HabitService = Depends(get_service),
):
    return service.log_completion(habit_id, data)


@router.get("/{habit_id}/logs", response_model=list[schemas.HabitLogRead])
def list_logs(habit_id: int, service: HabitService = Depends(get_service)):
    service.get_habit_or_404(habit_id)
    return service.repo.list_logs(habit_id)
