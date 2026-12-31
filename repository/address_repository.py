from config.db_config import db
from model.address import Address
from repository.base_repository import BaseRepository


class AddressRepository(BaseRepository):
    def __init__(self):
        super().__init__(Address)

    def get_by_address(self, address: Address) -> list[Address]:
        if not address:
            return []
        filters = []
        filter_cases = [
            {'case': lambda add: add.id, 'filter': lambda add: Address.id == add.id},
            {'case': lambda add: add.street, 'filter': lambda add: Address.street.ilike(f'%{add.street}%')},
            {'case': lambda add: add.district, 'filter': lambda add: Address.district.ilike(f'%{add.district}%')},
            {'case': lambda add: add.city, 'filter': lambda add: Address.city.ilike(f'%{add.city}%')},
            {'case': lambda add: add.state, 'filter': lambda add: Address.state == add.state},
        ]

        for case in filter_cases:
            if case['case'](address):
                filters.append(case['filter'](address))
    
        if not filters:
            return []
        
        return [address for address in Address.query.filter(db.and_(*filters)).distinct().all()]
