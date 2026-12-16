"""Strategy Pattern (Bonus 1D) for BMR / TDEE Calorie Calculations (FR-21)."""
from abc import ABC, abstractmethod

ACTIVITY_MULTIPLIERS = {
    "sedentary": 1.2,
    "light": 1.375,
    "moderate": 1.55,
    "active": 1.725,
    "very_active": 1.9,
}


class CalorieStrategy(ABC):
    name: str = "Base"

    @abstractmethod
    def calculate_bmr(self, weight_kg: float, height_cm: float, age: int, gender: str) -> float:
        """Compute Basal Metabolic Rate (kcal/day)."""


class MifflinStJeorStrategy(CalorieStrategy):
    name = "Mifflin-St Jeor"

    def calculate_bmr(self, weight_kg: float, height_cm: float, age: int, gender: str) -> float:
        base = (10.0 * weight_kg) + (6.25 * height_cm) - (5.0 * age)
        offset = 5.0 if (gender or "").lower() == "male" else -161.0
        return round(base + offset, 1)


class HarrisBenedictStrategy(CalorieStrategy):
    name = "Harris-Benedict"

    def calculate_bmr(self, weight_kg: float, height_cm: float, age: int, gender: str) -> float:
        if (gender or "").lower() == "male":
            return round(88.362 + (13.397 * weight_kg) + (4.799 * height_cm) - (5.677 * age), 1)
        return round(447.593 + (9.247 * weight_kg) + (3.098 * height_cm) - (4.330 * age), 1)


STRATEGY_REGISTRY = {
    "mifflin": MifflinStJeorStrategy,
    "harris": HarrisBenedictStrategy,
}


class CalorieCalculatorContext:
    """Context delegating BMR/TDEE computation to the selected CalorieStrategy."""

    def __init__(self, strategy: CalorieStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: CalorieStrategy) -> None:
        self._strategy = strategy

    def compute(
        self, weight_kg: float, height_cm: float, age: int, gender: str, activity_level: str = "moderate"
    ) -> dict:
        bmr = self._strategy.calculate_bmr(weight_kg, height_cm, age, gender)
        mult = ACTIVITY_MULTIPLIERS.get(activity_level, 1.55)
        tdee = int(round(bmr * mult))
        return {
            "strategy": self._strategy.name,
            "bmr": bmr,
            "tdee": tdee,
            "cut_target": max(1200, tdee - 400),
            "bulk_target": tdee + 300,
        }
