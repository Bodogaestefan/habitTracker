"""Business logic layer. Routes call services; services call repositories.

This is where rules live that don't belong in either the DB layer or the
HTTP layer — e.g. "you can't log the same habit twice on the same day",
or streak calculation.
"""
from datetime import date, timedelta

from fastapi import HTTPException, status

from app import models, schemas
from app.repository import HabitRepository


class HabitService:
    def __init__(self, repo: HabitRepository):
        self.repo = repo

    def create_habit(self, data: schemas.HabitCreate) -> models.Habit:
        return self.repo.create(data)

    def get_habit_or_404(self, habit_id: int) -> models.Habit:
        habit = self.repo.get(habit_id)
        if habit is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Habit {habit_id} not found",
            )
        return habit

    def list_habits(self) -> list[models.Habit]:
        return self.repo.list_all()
    def reset_streak(self, habit_id: int) -> None:
        self.get_habit_or_404(habit_id)
        self.repo.delete_logs(habit_id)

    def delete_habit(self, habit_id: int) -> None:
        habit = self.get_habit_or_404(habit_id)
        self.repo.delete(habit)

    def log_completion(
        self, habit_id: int, data: schemas.HabitLogCreate
    ) -> models.HabitLog:
        self.get_habit_or_404(habit_id)

        existing = self.repo.get_log_for_date(habit_id, data.completed_on)
        if existing is not None:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This habit was already logged for that date",
            )
        return self.repo.add_log(habit_id, data)

    def current_streak(self, habit_id: int) -> int:
        """Count consecutive days (ending today or yesterday) the habit was logged."""
        logs = self.repo.list_logs(habit_id)
        completed_dates = {log.completed_on for log in logs}
        if not completed_dates:
            return 0

        streak = 0
        cursor = date.today()

        # Allow the streak to still count if today just hasn't been logged yet.
        if cursor not in completed_dates:
            cursor -= timedelta(days=1)

        while cursor in completed_dates:
            streak += 1
            cursor -= timedelta(days=1)

        return streak
