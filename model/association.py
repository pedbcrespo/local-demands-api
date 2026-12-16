from config.db_config import db

class Association(db.Model):
    __tablename__ = 'association'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False)
    creation_date = db.Column(db.DateTime, nullable=False, default=db.func.current_timestamp())
    end_date = db.Column(db.DateTime, nullable=True)
    
    def __init__(self, name: str):
        self.name = name

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'creation_date': self.creation_date
        }