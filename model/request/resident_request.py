from dataclasses import dataclass

@dataclass
class ResidentRequest:
    full_name: str
    phone: int
    address_id: int

    @staticmethod
    def from_dict(data: dict) -> 'ResidentRequest':
        return ResidentRequest(
            full_name=data['full_name'],
            phone=data['phone'],
            address_id=data['address_id']
        )

