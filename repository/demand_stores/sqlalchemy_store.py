from config.db_config import db
from model.address import Address
from model.demand import Demand
from model.enums.status import Status


class SqlAlchemyDemandStore:
    """Relational storage retained for the existing isolated test suite."""

    def get_all(self) -> list[Demand]:
        return Demand.query.order_by(Demand.id).all()

    def get(self, demand_id: int) -> Demand | None:
        return db.session.get(Demand, demand_id)

    def get_by_resident_id(self, resident_id: int) -> list[Demand]:
        return Demand.query.filter_by(resident_id=resident_id).all()

    def get_by_address_id(self, address_id: int) -> list[Demand]:
        return Demand.query.filter_by(address_id=address_id).all()

    def get_by_address_ids(self, address_ids: set[int]) -> list[Demand]:
        if not address_ids:
            return []
        return Demand.query.filter(Demand.address_id.in_(address_ids)).all()

    def create(self, demand: Demand) -> Demand:
        existing = Demand.query.filter_by(
            resident_id=demand.resident_id,
            address_id=demand.address_id,
            description=demand.description,
        ).first()
        if existing:
            return existing
        db.session.add(demand)
        db.session.commit()
        return demand

    def update(self, demand_id: int, data: Demand) -> Demand | None:
        demand = db.session.get(Demand, demand_id)
        if not demand:
            return None
        demand.title = data.title
        demand.description = data.description
        demand.resident_id = data.resident_id
        demand.address_id = data.address_id
        demand.status = data.status
        demand.type = data.type
        db.session.commit()
        return demand

    def finish(self, demand_id: int) -> bool:
        demand = db.session.get(Demand, demand_id)
        if not demand:
            return False
        demand.status = Status.FINISHED
        db.session.commit()
        return True

    def delete(self, demand_id: int) -> bool:
        demand = db.session.get(Demand, demand_id)
        if not demand:
            return False
        db.session.delete(demand)
        db.session.commit()
        return True
