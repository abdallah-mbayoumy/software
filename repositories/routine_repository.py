from models import db, Routine, RoutineExercise, Rating, Report
from repositories.base import BaseRepository


class RoutineRepository(BaseRepository):
    def __init__(self):
        super().__init__(Routine)

    def list_by_author(self, author_id: int):
        return Routine.query.filter_by(author_id=author_id).order_by(Routine.created_at.desc()).all()

    def list_public(self):
        return Routine.query.filter_by(is_public=True).order_by(Routine.created_at.desc()).all()

    def create_with_exercises(self, author_id: int, name: str, is_public: bool, items: list[tuple]) -> Routine:
        routine = Routine(author_id=author_id, name=name, is_public=is_public)
        self.add(routine)
        self.flush()
        for pos, ex_id, sets, reps in items:
            db.session.add(
                RoutineExercise(
                    routine_id=routine.id,
                    exercise_id=ex_id,
                    position=pos,
                    sets=sets,
                    reps=reps,
                )
            )
        self.commit()
        return routine

    def toggle_publish(self, routine: Routine) -> bool:
        routine.is_public = not routine.is_public
        self.commit()
        return routine.is_public

    def clone_to_user(self, source: Routine, new_author_id: int) -> Routine:
        cloned = Routine(author_id=new_author_id, name=f"{source.name} (Cloned)", is_public=False)
        self.add(cloned)
        self.flush()
        for item in sorted(source.exercises, key=lambda x: x.position):
            db.session.add(
                RoutineExercise(
                    routine_id=cloned.id,
                    exercise_id=item.exercise_id,
                    position=item.position,
                    sets=item.sets,
                    reps=item.reps,
                )
            )
        self.commit()
        return cloned

    def upsert_rating(self, user_id: int, routine_id: int, score: int, comment: str) -> bool:
        existing = Rating.query.filter_by(user_id=user_id, routine_id=routine_id).first()
        if existing:
            existing.score = score
            existing.comment = comment
            self.commit()
            return True
        db.session.add(Rating(user_id=user_id, routine_id=routine_id, score=score, comment=comment))
        self.commit()
        return False

    def create_report_if_not_pending(self, reporter_id: int, routine_id: int, reason: str) -> bool:
        duplicate = Report.query.filter_by(
            reporter_id=reporter_id,
            target_type="ROUTINE",
            target_id=routine_id,
            status="PENDING",
        ).first()
        if duplicate:
            return False
        db.session.add(
            Report(
                reporter_id=reporter_id,
                target_type="ROUTINE",
                target_id=routine_id,
                reason=reason[:150],
                status="PENDING",
            )
        )
        self.commit()
        return True
