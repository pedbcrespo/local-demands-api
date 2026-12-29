from flask import current_app

from model.address import Address
from repository.demand_stores.json_store import JsonDemandStore
from repository.demand_stores.mongo_store import MongoDemandStore
from repository.demand_stores.sqlalchemy_store import SqlAlchemyDemandStore


class DemandRepository:
    """Select the configured persistence adapter for demand operations."""

    def _store(self):
        storage = current_app.config.get('DEMANDS_STORAGE', 'json')
        if storage == 'json':
            return JsonDemandStore()
        if storage == 'mongodb':
            return MongoDemandStore()
        if storage == 'sqlalchemy':
            return SqlAlchemyDemandStore()
        raise RuntimeError(f'Unsupported demand storage: {storage}')

    def get_all(self) -> list:
        return self._store().get_all()

    def get(self, demand_id: int):
        return self._store().get(demand_id)

    def get_by_resident_id(self, resident_id: int) -> list:
        return self._store().get_by_resident_id(resident_id)

    def get_by_address_id(self, address_id: int) -> list:
        return self._store().get_by_address_id(address_id)

    def get_by_district(self, district: str) -> list:
        address_ids = {
            address_id
            for (address_id,) in Address.query.with_entities(Address.id)
            .filter_by(district=district)
            .all()
        }
        return self._store().get_by_address_ids(address_ids)

    def create(self, demand):
        return self._store().create(demand)

    def update(self, demand_id: int, data):
        return self._store().update(demand_id, data)

    def finish(self, demand_id: int) -> bool:
        return self._store().finish(demand_id)

    def delete(self, demand_id: int) -> bool:
        return self._store().delete(demand_id)
