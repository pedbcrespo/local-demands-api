from pymongo import ReturnDocument

from config.mongo_config import get_mongo_db
from repository.demand_stores.common import demand_to_record, record_to_demand


class MongoDemandStore:
    """MongoDB persistence for demand documents."""

    @property
    def collection(self):
        return get_mongo_db()['demands']

    def _to_domain(self, document):
        if document is None:
            return None
        record = dict(document)
        record['id'] = record.pop('_id')
        return record_to_demand(record)

    def get_all(self) -> list:
        return [self._to_domain(doc) for doc in self.collection.find().sort('_id', 1)]

    def get(self, demand_id: int):
        return self._to_domain(self.collection.find_one({'_id': demand_id}))

    def get_by_resident_id(self, resident_id: int) -> list:
        return [self._to_domain(doc) for doc in self.collection.find({'resident_id': resident_id})]

    def get_by_address_id(self, address_id: int) -> list:
        return [self._to_domain(doc) for doc in self.collection.find({'address_id': address_id})]

    def get_by_address_ids(self, address_ids: set[int]) -> list:
        return [self._to_domain(doc) for doc in self.collection.find(
            {'address_id': {'$in': list(address_ids)}}
        )]

    def create(self, demand):
        duplicate = self.collection.find_one({
            'resident_id': demand.resident_id,
            'address_id': demand.address_id,
            'description': demand.description,
        })
        if duplicate:
            return self._to_domain(duplicate)

        counter = get_mongo_db()['counters'].find_one_and_update(
            {'_id': 'demands'},
            {'$inc': {'sequence': 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        demand.id = int(counter['sequence'])
        record = demand_to_record(demand)
        record['_id'] = demand.id
        self.collection.insert_one(record)
        return self.get(demand.id)

    def update(self, demand_id: int, data):
        record = demand_to_record(data)
        record.pop('id', None)
        result = self.collection.update_one({'_id': demand_id}, {'$set': record})
        return self.get(demand_id) if result.matched_count else None

    def finish(self, demand_id: int) -> bool:
        result = self.collection.update_one(
            {'_id': demand_id}, {'$set': {'status': 'FINISHED'}}
        )
        return result.matched_count > 0

    def delete(self, demand_id: int) -> bool:
        return self.collection.delete_one({'_id': demand_id}).deleted_count > 0
