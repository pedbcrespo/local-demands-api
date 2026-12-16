from dataclasses import dataclass

@dataclass
class FinishDemandRequest:
    demand_id: int
    manager_id: int
    observation: str
    finish_date: str

    @staticmethod
    def from_dict(data: dict) -> 'FinishDemandRequest':
        return FinishDemandRequest(
            demand_id=data['demand_id'],
            manager_id=data['manager_id'],
            observation=data['observation'],
            finish_date=data['finish_date']
        )
