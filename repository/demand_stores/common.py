from datetime import datetime

from config.db_config import db
from model.address import Address
from model.demand import Demand
from model.enums import DemandType, Status
from model.resident import Resident


def demand_to_record(demand: Demand) -> dict:
    return {
        'id': demand.id,
        'title': demand.title,
        'description': demand.description,
        'address_id': demand.address_id,
        'resident_id': demand.resident_id,
        'status': Status(demand.status).value,
        'type': DemandType(demand.type).value,
        'created_at': demand.created_at.isoformat(),
    }


def record_to_demand(record: dict) -> Demand:
    demand = Demand(
        title=record['title'],
        description=record['description'],
        address_id=int(record['address_id']),
        resident_id=int(record['resident_id']),
        type=DemandType(record['type']),
    )
    demand.id = int(record['id'])
    demand.status = Status(record['status'])
    created_at = record['created_at']
    demand.created_at = (
        created_at if isinstance(created_at, datetime)
        else datetime.fromisoformat(created_at)
    )
    demand.address = db.session.get(Address, demand.address_id)
    demand.resident = db.session.get(Resident, demand.resident_id)
    return demand
