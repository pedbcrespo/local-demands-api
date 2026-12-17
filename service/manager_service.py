from model.request.resident_request import ResidentRequest
from repository.resident_repository import ResidentRepository
from repository.manager_repository import ManagerRepository
from model.resident import Resident
from model.manager import Manager
from service.token_service import TokenService

class ManagerService:
    def __init__(self, manager_repository: ManagerRepository, resident_repository: ResidentRepository) -> None:
        self.manager_repository = manager_repository
        self.resident_repository = resident_repository

    def get(self, manager_id: int) -> dict | None:
        manager = self.manager_repository.get(manager_id)
        return manager.to_dict() if manager else None

    def start_management(self, resident_id: int) -> dict | None:
        resident = self.resident_repository.get(resident_id)
        if not resident:
            return None
        
        manager = Manager(resident_id=resident_id)
        manager = self.manager_repository.create(manager)
        return manager.to_dict() if manager else None

    def get_latest_association_manager(self, association_id: int) -> dict | None:
        manager_list = self.manager_repository.get_by_association_id(association_id)
        latest_manager = max(manager_list, key=lambda manager: manager.start_date, default=None)
        return latest_manager.to_dict() if latest_manager else None

    def finish_management(self, resident_id: int) -> dict | None:
        manager = self.manager_repository.get_by_resident_id(resident_id)
        if not manager:
            return None
        manager = self.manager_repository.finish_management(manager)
        return manager.to_dict() if manager else None
