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

    def create(self, resident_data: ResidentRequest) -> dict:
        resident = Resident(
            full_name=resident_data.full_name,
            phone=resident_data.phone,
            address_id=resident_data.address_id
        )
        resident = self.resident_repository.create(resident)
        
        manager = Manager(resident_id=resident.id)
        created_manager = self.manager_repository.create(manager)
        return created_manager.to_dict()

    def update(self, manager_id: int, data: ResidentRequest) -> dict | None:
        manager = self.manager_repository.get(manager_id)
        if not manager:
            return None
        
        resident = self.resident_repository.get(manager.resident_id)
        if not resident:
            return None
        
        for key, value in vars(data).items():
            if key == 'id':
                continue
            setattr(resident, key, value)
        
        updated_resident = self.resident_repository.update(resident.id, resident)
        return updated_resident.to_dict() if updated_resident else None

    def delete(self, manager_id: int) -> dict:
        manager = self.manager_repository.get(manager_id)
        if not manager:
            return {'success': False, 'message': 'Manager not found'}
        
        is_deleted = self.manager_repository.delete(manager_id)
        if not is_deleted:
            return {'success': False, 'message': 'Could not delete the manager'}
        
        return {'success': True, 'message': 'Manager deleted successfully'}

 