from copy import deepcopy

import repository.demand_stores.mongo_store as mongo_store
from config.db_config import db
from model import Address, Demand, Resident
from model.enums import DemandType, State, Status
from repository.demand_repository import DemandRepository


class FakeCursor(list):
    def sort(self, field, direction=1):
        return FakeCursor(sorted(self, key=lambda item: item[field], reverse=direction < 0))


class FakeCollection:
    def __init__(self):
        self.documents = {}

    def _matches(self, document, query):
        for field, expected in query.items():
            actual = document.get(field)
            if isinstance(expected, dict) and '$in' in expected:
                if actual not in expected['$in']:
                    return False
            elif actual != expected:
                return False
        return True

    def find_one(self, query):
        document = next(
            (item for item in self.documents.values() if self._matches(item, query)),
            None,
        )
        return deepcopy(document)

    def find(self, query=None):
        query = query or {}
        documents = [
            deepcopy(item)
            for item in self.documents.values()
            if self._matches(item, query)
        ]
        return FakeCursor(documents)

    def find_one_and_update(self, query, update, upsert=False, return_document=False):
        document = self.find_one(query)
        if document is None:
            if not upsert:
                return None
            document = {'_id': query['_id']}
        for field, amount in update.get('$inc', {}).items():
            document[field] = document.get(field, 0) + amount
        self.documents[document['_id']] = deepcopy(document)
        return deepcopy(document)

    def insert_one(self, document):
        self.documents[document['_id']] = deepcopy(document)

    def update_one(self, query, update):
        document = self.find_one(query)
        if document is None:
            return type('UpdateResult', (), {'matched_count': 0})()
        document.update(update.get('$set', {}))
        self.documents[document['_id']] = document
        return type('UpdateResult', (), {'matched_count': 1})()

    def delete_one(self, query):
        document = self.find_one(query)
        if document is None:
            return type('DeleteResult', (), {'deleted_count': 0})()
        del self.documents[document['_id']]
        return type('DeleteResult', (), {'deleted_count': 1})()


class FakeMongoDatabase:
    def __init__(self):
        self.collections = {}

    def __getitem__(self, collection_name):
        return self.collections.setdefault(collection_name, FakeCollection())


def test_demand_repository_uses_mongodb_backend_when_selected(app, monkeypatch):
    mongo_database = FakeMongoDatabase()
    monkeypatch.setattr(mongo_store, 'get_mongo_db', lambda: mongo_database)
    app.config['DEMANDS_STORAGE'] = 'mongodb'

    with app.app_context():
        address = Address(
            street='Rua das Flores',
            district='Centro',
            city='Rio de Janeiro',
            state=State.RJ.code,
        )
        db_session = db.session
        db_session.add(address)
        db_session.flush()

        resident = Resident(
            full_name='Morador de teste',
            phone='21999999999',
            address_id=address.id,
            password='fixture-password',
        )
        db_session.add(resident)
        db_session.commit()

        saved = DemandRepository().create(Demand(
            title='Iluminação pública',
            description='Lâmpada queimada na rua',
            address_id=address.id,
            resident_id=resident.id,
            type=DemandType.STRUCTURAL,
        ))

        assert saved.id == 1
        assert saved.address.city == 'Rio de Janeiro'
        assert saved.resident.full_name == 'Morador de teste'
        assert DemandRepository().get(saved.id).status == Status.PENDING
        assert len(DemandRepository().get_by_resident_id(resident.id)) == 1
        assert len(DemandRepository().get_by_address_id(address.id)) == 1
        assert len(DemandRepository().get_by_district('Centro')) == 1

        assert DemandRepository().finish(saved.id) is True
        assert DemandRepository().get(saved.id).status == Status.FINISHED
        assert DemandRepository().delete(saved.id) is True
        assert DemandRepository().get(saved.id) is None

    assert len(mongo_database['demands'].documents) == 0
