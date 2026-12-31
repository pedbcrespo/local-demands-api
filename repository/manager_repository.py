from config.db_config import db
from model.manager import Manager
from repository.base_repository import BaseRepository


class ManagerRepository(BaseRepository):
    def __init__(self):
        super().__init__(Manager)

    def get_by_association_id(self, association_id: int) -> list[Manager]:
        return self.model.query.filter_by(association_id=association_id).all()

    def finish_management(self, manager: Manager) -> Manager | None:
        return self.update(manager.id, {'final_date': db.func.current_timestamp()})

