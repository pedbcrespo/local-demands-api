from repository.manager_repository import ManagerRepository
from repository.resident_repository import ResidentRepository
from repository.association_repository import AssociationRepository
from service.manager_service import ManagerService
from model.manager import Manager
from service.token_service import TokenService

class AssociationService:
    def __init__(self, association_repository: AssociationRepository, manager_repository: ManagerRepository, resident_repository: ResidentRepository) -> None:
        self.association_repository = association_repository
        self.manager_service = ManagerService(manager_repository, resident_repository)

    def get(self, association_id: int) -> dict | None:
        association = self.association_repository.get(association_id)
        district = self.__get_district(association_id)
        if association and district:
            association_dict = association.to_dict()
            association_dict['district'] = district
            return association_dict
        return association.to_dict() if association else None

    def __get_district(self, association_id: int) -> str | None:
        latest_manager = self.manager_service.get_latest_association_manager(association_id)
        if latest_manager:
            return latest_manager.resident.address.district
        return None
