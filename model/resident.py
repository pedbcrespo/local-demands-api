from config.db_config import db
from werkzeug.security import check_password_hash, generate_password_hash

class Resident(db.Model):
    __tablename__ = 'resident'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    full_name = db.Column(db.String(255), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(255), nullable=False)
    address_id = db.Column(db.Integer, db.ForeignKey('address.id'), nullable=False)
    association_id = db.Column(db.Integer, db.ForeignKey('association.id'), nullable=True)

    address = db.relationship('Address', lazy='joined')
    association = db.relationship('Association', lazy='joined')

    def __init__(self, full_name: str, phone: str, address_id: int, password: str):
        self.full_name = full_name
        self.phone = phone
        self.address_id = address_id
        self.set_password(password)

    def set_password(self, password: str) -> None:
        if not isinstance(password, str) or not password:
            raise ValueError('Password must be a non-empty string.')
        self.password = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        if not self.password or not isinstance(password, str):
            return False
        try:
            return check_password_hash(self.password, password)
        except (TypeError, ValueError):
            return False

    def to_dict(self):
        return {
            'id': self.id,
            'full_name': self.full_name,
            'phone': self.phone,
            'address': self.address.to_dict() if self.address else None,
            'association': self.association.name if self.association else None
        }
