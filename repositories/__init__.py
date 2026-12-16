"""Repository Pattern layer (Bonus 1C) decoupling SQLAlchemy queries from Flask controllers."""
from repositories.user_repository import UserRepository
from repositories.workout_repository import WorkoutRepository
from repositories.meal_repository import MealRepository
from repositories.routine_repository import RoutineRepository
from repositories.wellness_repository import WellnessRepository

__all__ = [
    "UserRepository",
    "WorkoutRepository",
    "MealRepository",
    "RoutineRepository",
    "WellnessRepository",
]
