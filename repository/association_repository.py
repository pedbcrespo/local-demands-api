from model.association import Association
from repository.base_repository import BaseRepository


class AssociationRepository(BaseRepository):
    def __init__(self):
        super().__init__(Association)

