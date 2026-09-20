from fastapi import FastAPI

from app.database import Base, engine
from app.routers import habits

# In a bigger project this would be handled by Alembic migrations instead.
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Habit Tracker API",
    description="A small API for tracking daily habits and streaks.",
    version="0.1.0",
)

app.include_router(habits.router)


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
