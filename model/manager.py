from config.db_config import db

class Manager(db.Model):
    __tablename__ = 'manager'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    resident_id = db.Column(db.Integer, db.ForeignKey('resident.id'), nullable=False)
    
    resident = db.relationship('Resident', lazy='joined')

    def __init__(self, resident_id: int):
        self.resident_id = resident_id

    def to_dict(self):
        resident_dict = self.resident.to_dict()
        resident_dict.pop('manager', True)
        return resident_dict