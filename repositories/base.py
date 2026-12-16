from models import db


class BaseRepository:
    """Generic SQLAlchemy Repository encapsulating persistence operations."""

    def __init__(self, model):
        self.model = model

    def get_by_id(self, entity_id: int):
        return db.session.get(self.model, entity_id)

    def add(self, entity):
        db.session.add(entity)
        return entity

    def delete(self, entity):
        db.session.delete(entity)

    def flush(self):
        db.session.flush()

    def commit(self):
        db.session.commit()
