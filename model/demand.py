from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING

from model.enums import DemandType, Status

if TYPE_CHECKING:
    from model.address import Address
    from model.resident import Resident


@dataclass
class Demand:
    """Demand data shared by the JSON and MongoDB persistence adapters."""

    title: str
    description: str
    address_id: int
    resident_id: int
    type: DemandType
    id: int | None = None
    status: Status = Status.PENDING
    created_at: datetime = field(default_factory=datetime.now)
    address: Address | None = field(default=None, repr=False, compare=False)
    resident: Resident | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        self.type = DemandType(self.type)
        self.status = Status(self.status)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'address': self.address.to_dict() if self.address else None,
            'resident': self.resident.full_name if self.resident else None,
            'status': self.status.value,
            'type': self.type.value,
            'created_at': self.created_at.isoformat()
        }
