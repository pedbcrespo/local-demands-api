from dataclasses import dataclass

@dataclass
class FinishDemandRequest:
    demand_id: int
    manager_id: int

    @staticmethod
    def from_dict(data: dict, demand_id: int) -> 'FinishDemandRequest':
        return FinishDemandRequest(
            demand_id=demand_id,
            manager_id=data['manager_id'],
        )
