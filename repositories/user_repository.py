from datetime import date, datetime, timedelta
from models import db, User, Goal, WeightLog
from repositories.base import BaseRepository


class UserRepository(BaseRepository):
    def __init__(self):
        super().__init__(User)

    def get_by_email(self, email: str):
        return User.query.filter_by(email=email.strip().lower()).first()

    def create_user_with_default_goal(self, name: str, email: str, password: str, role: str = "user") -> User:
        user = User(name=name, email=email.strip().lower(), role=role)
        user.set_password(password)
        self.add(user)
        self.flush()
        db.session.add(Goal(user_id=user.id, target_calories=2200, weekly_workouts=4))
        self.commit()
        return user

    def reset_login_failures(self, user: User) -> None:
        user.failed_login_attempts = 0
        user.locked_until = None
        self.commit()

    def record_failed_login(self, user: User, max_attempts: int = 5, lockout_minutes: int = 15) -> bool:
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        locked = False
        if user.failed_login_attempts >= max_attempts:
            user.locked_until = datetime.utcnow() + timedelta(minutes=lockout_minutes)
            locked = True
        self.commit()
        return locked

    def update_profile(self, user: User, name: str, age, height, weight, gender: str) -> None:
        if name:
            user.name = name
        if age and 12 <= age <= 110:
            user.age = age
        if height and 80 <= height <= 260:
            user.height_cm = height
        if weight and 25 <= weight <= 350:
            user.weight_kg = weight
            db.session.add(WeightLog(user_id=user.id, weight_kg=weight))
        if gender:
            user.gender = gender
        self.commit()

    def add_goal(self, user_id: int, target_calories: int, target_weight, weekly_workouts: int) -> Goal:
        goal = Goal(
            user_id=user_id,
            target_calories=target_calories,
            target_weight=target_weight,
            weekly_workouts=weekly_workouts or 4,
            start_date=date.today(),
        )
        db.session.add(goal)
        self.commit()
        return goal
