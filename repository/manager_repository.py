from config.db_config import db
from model.manager import Manager


class ManagerRepository:
    def get(self, manager_id: int) -> Manager | None:
        manager = db.session.get(Manager, manager_id)
        return manager

    def create(self, manager: Manager) -> Manager | None:
        db.session.add(manager)
        db.session.commit()
        return manager

    def update(self, manager_id: int, data: Manager) -> Manager | None:
        manager = db.session.get(Manager, manager_id)
        data.id = manager_id
        manager = data
        db.session.commit()
        return manager

    def delete(self, manager_id: int) -> bool:
        manager = db.session.get(Manager, manager_id)
        if not manager:
            return False
        db.session.delete(manager)
        db.session.commit()
        return True

