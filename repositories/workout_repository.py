from models import db, Workout, Exercise
from repositories.base import BaseRepository


class WorkoutRepository(BaseRepository):
    def __init__(self):
        super().__init__(Workout)

    def get_for_user(self, workout_id: int, user_id: int):
        workout = self.get_by_id(workout_id)
        if workout and workout.user_id == user_id:
            return workout
        return None

    def list_for_user(self, user_id: int):
        return Workout.query.filter_by(user_id=user_id).order_by(Workout.date.desc()).all()

    def list_active_exercises(self, keyword: str = "", muscle_group: str = ""):
        query = Exercise.query.filter_by(is_archived=False)
        if keyword:
            query = query.filter(Exercise.name.ilike(f"%{keyword}%"))
        if muscle_group:
            query = query.filter_by(muscle_group=muscle_group)
        return query.order_by(Exercise.muscle_group.asc(), Exercise.name.asc()).all()

    def list_muscle_groups(self) -> list[str]:
        return [
            row[0]
            for row in db.session.query(Exercise.muscle_group)
            .filter_by(is_archived=False)
            .distinct()
            .order_by(Exercise.muscle_group.asc())
            .all()
        ]
