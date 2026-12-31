from config.db_config import db

class BaseRepository:
    def __init__(self, model):
        self.model = model

    def get_all(self) -> list:
        return self.model.query.all()

    def get(self, entity_id: int):
        return db.session.get(self.model, entity_id)

    def create(self, entity) -> object | None:
        db.session.add(entity)
        db.session.commit()
        return entity

    def update(self, entity_id: int, data: dict | object) -> object | None:
        entity = db.session.get(self.model, entity_id)
        if not entity:
            return None

        values = data if isinstance(data, dict) else vars(data)
        for key, value in values.items():
            if key.startswith('_') or key == 'id' or not hasattr(entity, key):
                continue
            setattr(entity, key, value)
        db.session.commit()
        return entity

    def delete(self, entity_id: int) -> bool:
        entity = db.session.get(self.model, entity_id)
        if not entity:
            return False
        db.session.delete(entity)
        db.session.commit()
        return True
