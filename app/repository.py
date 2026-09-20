"""Repository layer: the only place that talks to the database directly.

Keeping DB access behind this interface means the service layer can be unit
tested against a fake repository with no database at all.
"""
from datetime import date

from sqlalchemy.orm import Session

from app import models, schemas


class HabitRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: schemas.HabitCreate) -> models.Habit:
        habit = models.Habit(name=data.name, description=data.description)
        self.db.add(habit)
        self.db.commit()
        self.db.refresh(habit)
        return habit

    def get(self, habit_id: int) -> models.Habit | None:
        return self.db.get(models.Habit, habit_id)

    def list_all(self) -> list[models.Habit]:
        return self.db.query(models.Habit).order_by(models.Habit.id).all()

    def delete(self, habit: models.Habit) -> None:
        self.db.delete(habit)
        self.db.commit()

    def delete_logs(self, habit_id: int) -> None:
        self.db.query(models.HabitLog).filter(
            models.HabitLog.habit_id == habit_id
        ).delete()
        self.db.commit()

    def add_log(self, habit_id: int, data: schemas.HabitLogCreate) -> models.HabitLog:
        log = models.HabitLog(
            habit_id=habit_id, completed_on=data.completed_on, notes=data.notes
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def get_log_for_date(self, habit_id: int, on: date) -> models.HabitLog | None:
        return (
            self.db.query(models.HabitLog)
            .filter(models.HabitLog.habit_id == habit_id, models.HabitLog.completed_on == on)
            .first()
        )

    def list_logs(self, habit_id: int) -> list[models.HabitLog]:
        return (
            self.db.query(models.HabitLog)
            .filter(models.HabitLog.habit_id == habit_id)
            .order_by(models.HabitLog.completed_on.desc())
            .all()
        )
