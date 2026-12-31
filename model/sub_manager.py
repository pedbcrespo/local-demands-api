from config.db_config import db

class SubManager(db.Model):
    __tablename__ = 'sub_manager'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    resident_id = db.Column(db.Integer, db.ForeignKey('resident.id'), nullable=False)
    association_id = db.Column(db.Integer, db.ForeignKey('association.id'), nullable=True)
    initial_date = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    final_date = db.Column(db.DateTime, nullable=True)
    
    resident = db.relationship('Resident', lazy='joined')
    association = db.relationship('Association', lazy='joined')

    def __init__(self, resident_id: int):
        self.resident_id = resident_id
        self.initial_date = db.func.current_timestamp()

    def to_dict(self):
        resident_dict = self.resident.to_dict()
        resident_dict.pop('administrator', True)
        resident_dict.pop('association', self.association.name)
        return resident_dict