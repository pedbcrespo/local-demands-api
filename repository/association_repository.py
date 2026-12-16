from config.db_config import db
from model.association import Association


class AssociationRepository:
    def get(self, association_id: int) -> Association | None:
        association = db.session.get(Association, association_id)
        return association

    def create(self, association: Association) -> Association | None:
        db.session.add(association)
        db.session.commit()
        return association

    def delete(self, association_id: int) -> bool:
        association = self.get(association_id)
        if not association:
            return False
        db.session.delete(association)
        db.session.commit()
        return True

