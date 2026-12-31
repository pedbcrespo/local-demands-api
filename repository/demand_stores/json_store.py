import json
import os
import threading

from flask import current_app

from repository.demand_stores.common import demand_to_record, record_to_demand


_file_lock = threading.RLock()


class JsonDemandStore:
    """Single-process JSON persistence for local development."""

    @property
    def path(self) -> str:
        return current_app.config.get(
            'DEMANDS_JSON_PATH',
            os.path.join(current_app.instance_path, 'demands.json'),
        )

    def _read(self) -> list[dict]:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        if not os.path.exists(self.path):
            return []
        with open(self.path, 'r', encoding='utf-8') as file:
            data = json.load(file)
        if not isinstance(data, list):
            raise RuntimeError('instance/demands.json must contain a JSON array.')
        return data

    def _write(self, records: list[dict]) -> None:
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        temp_path = f'{self.path}.tmp'
        with open(temp_path, 'w', encoding='utf-8') as file:
            json.dump(records, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_path, self.path)

    def get_all(self) -> list:
        with _file_lock:
            return [record_to_demand(item) for item in self._read()]

    def get(self, demand_id: int):
        with _file_lock:
            record = next((item for item in self._read() if item['id'] == demand_id), None)
            return record_to_demand(record) if record else None

    def get_by_resident_id(self, resident_id: int) -> list:
        with _file_lock:
            records = [item for item in self._read() if item['resident_id'] == resident_id]
            return [record_to_demand(item) for item in records]

    def get_by_address_id(self, address_id: int) -> list:
        with _file_lock:
            records = [item for item in self._read() if item['address_id'] == address_id]
            return [record_to_demand(item) for item in records]

    def get_by_address_ids(self, address_ids: set[int]) -> list:
        with _file_lock:
            records = [item for item in self._read() if item['address_id'] in address_ids]
            return [record_to_demand(item) for item in records]

    def create(self, demand):
        with _file_lock:
            records = self._read()
            duplicate = next((item for item in records if
                item['resident_id'] == demand.resident_id
                and item['address_id'] == demand.address_id
                and item['description'] == demand.description), None)
            if duplicate:
                return record_to_demand(duplicate)

            demand.id = max((item['id'] for item in records), default=0) + 1
            records.append(demand_to_record(demand))
            self._write(records)
            return record_to_demand(records[-1])

    def update(self, demand_id: int, data):
        with _file_lock:
            records = self._read()
            record = next((item for item in records if item['id'] == demand_id), None)
            if not record:
                return None
            updated = demand_to_record(data)
            updated['id'] = demand_id
            record.update(updated)
            self._write(records)
            return record_to_demand(record)

    def finish(self, demand_id: int) -> bool:
        with _file_lock:
            records = self._read()
            record = next((item for item in records if item['id'] == demand_id), None)
            if not record:
                return False
            record['status'] = 'FINISHED'
            self._write(records)
            return True

    def delete(self, demand_id: int) -> bool:
        with _file_lock:
            records = self._read()
            remaining = [item for item in records if item['id'] != demand_id]
            if len(remaining) == len(records):
                return False
            self._write(remaining)
            return True
