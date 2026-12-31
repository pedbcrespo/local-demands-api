import os

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, text
from werkzeug.security import generate_password_hash

db = SQLAlchemy()


def init_db(app):
    # Docker supplies PostgreSQL through DATABASE_URL. Keep SQLite as a
    # convenient fallback and respect database settings supplied by tests.
    database_uri = (
        app.config.get('DATABASE_URL')
        or os.getenv('DATABASE_URL')
        or 'sqlite:///database.db'
    )
    if database_uri.startswith(('postgres://', 'postgresql://')):
        database_uri = database_uri.replace(
            'postgres://', 'postgresql+psycopg://', 1
        ).replace('postgresql://', 'postgresql+psycopg://', 1)

    app.config.setdefault('SQLALCHEMY_DATABASE_URI', database_uri)
    configured_uri = app.config['SQLALCHEMY_DATABASE_URI']
    if configured_uri.startswith(('postgres://', 'postgresql://')):
        app.config['SQLALCHEMY_DATABASE_URI'] = configured_uri.replace(
            'postgres://', 'postgresql+psycopg://', 1
        ).replace('postgresql://', 'postgresql+psycopg://', 1)
    app.config.setdefault('SQLALCHEMY_TRACK_MODIFICATIONS', False)
    db.init_app(app)

    with app.app_context():
        db.create_all()

        inspector = inspect(db.engine)
        if 'resident' in inspector.get_table_names():
            columns = {column['name'] for column in inspector.get_columns('resident')}

            if 'cpf' in columns and app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite:///'):
                association_value = 'association_id' if 'association_id' in columns else 'NULL'
                password_value = 'password' if 'password' in columns else 'NULL'
                db.session.execute(text('PRAGMA foreign_keys=OFF'))
                db.session.execute(text(
                    'CREATE TABLE resident_migration '
                    '(id INTEGER NOT NULL PRIMARY KEY, '
                    'full_name VARCHAR(255) NOT NULL, '
                    'phone VARCHAR(255) NOT NULL, '
                    'address_id INTEGER NOT NULL, '
                    'association_id INTEGER NULL, '
                    'password VARCHAR(255) NULL, '
                    'FOREIGN KEY(address_id) REFERENCES address(id), '
                    'FOREIGN KEY(association_id) REFERENCES association(id))'
                ))
                db.session.execute(text(
                    'INSERT INTO resident_migration '
                    '(id, full_name, phone, address_id, association_id, password) '
                    f'SELECT id, full_name, phone, address_id, {association_value}, {password_value} '
                    'FROM resident'
                ))
                db.session.execute(text('DROP TABLE resident'))
                db.session.execute(text('ALTER TABLE resident_migration RENAME TO resident'))
                db.session.execute(text('PRAGMA foreign_keys=ON'))
                db.session.commit()
                columns = {column['name'] for column in inspect(db.engine).get_columns('resident')}

            if 'association_id' not in columns:
                db.session.execute(text(
                    'ALTER TABLE resident ADD COLUMN association_id INTEGER '
                    'REFERENCES association(id)'
                ))
            if 'password' not in columns:
                db.session.execute(text(
                    'ALTER TABLE resident ADD COLUMN password VARCHAR(255)'
                ))
            db.session.commit()

            # Upgrade any passwords written in plain text before hashing was
            # enabled. Werkzeug hashes include a method prefix and separators.
            from model.resident import Resident

            residents = db.session.query(Resident).filter(
                Resident.password.isnot(None)
            ).all()
            for resident in residents:
                stored_password = resident.password
                if not _is_password_hash(stored_password):
                    resident.password = generate_password_hash(stored_password)
            db.session.commit()


def _is_password_hash(value: str | None) -> bool:
    if not isinstance(value, str) or '$' not in value:
        return False
    method = value.split('$', 1)[0]
    return method.startswith(('scrypt:', 'pbkdf2:')) and value.count('$') >= 2
