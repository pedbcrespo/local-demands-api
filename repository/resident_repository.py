from model.resident import Resident
from repository.base_repository import BaseRepository


class ResidentRepository(BaseRepository):
    def __init__(self):
        super().__init__(Resident)

    def get_by_address_id(self, address_id: int) -> list[Resident]:
        residents = Resident.query.filter_by(address_id=address_id).all()
        return residents

