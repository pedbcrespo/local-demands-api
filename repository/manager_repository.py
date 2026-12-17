from config.db_config import db
from model.manager import Manager


class ManagerRepository:
    def get(self, manager_id: int) -> Manager | None:
        manager = db.session.get(Manager, manager_id)
        return manager

    def get_by_association_id(self, association_id: int) -> list[Manager] | []:
        manager_list = db.session.query(Manager).filter_by(association_id=association_id).all()
        return manager_list if manager_list else []
    
    def create(self, manager: Manager) -> Manager | None:
        db.session.add(manager)
        db.session.commit()
        return manager

    def finish_management(self, manager: Manager) -> Manager | None:
        manager.final_date = db.func.current_timestamp()
        db.session.commit()
        return manager

    def delete(self, manager_id: int) -> bool:
        manager = self.get(manager_id)
        if not manager:
            return False
        db.session.delete(manager)
        db.session.commit()
        return True

