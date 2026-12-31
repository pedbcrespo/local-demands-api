from service.token_service import TokenService
from repository.resident_repository import ResidentRepository

class UserService:
    def __init__(self, resident_repository: ResidentRepository, user_repository):
        self.resident_repository = resident_repository

    def login(self, phone: str, password: str) -> dict | None:
        resident = self.resident_repository.get_by_phone(phone)
        if resident and resident.check_password(password):
            token = TokenService.generate_token(resident)
            return {'token': token}
        return None
