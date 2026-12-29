import os

from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import inspect, text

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

        if app.config['SQLALCHEMY_DATABASE_URI'].startswith('sqlite:///'):
            inspector = inspect(db.engine)
            if 'resident' in inspector.get_table_names():
                columns = {column['name'] for column in inspector.get_columns('resident')}
                if 'cpf' in columns:
                    db.session.execute(text('PRAGMA foreign_keys=OFF'))
                    db.session.execute(text(
                        'CREATE TABLE resident_migration '
                        '(id INTEGER NOT NULL PRIMARY KEY, '
                        'full_name VARCHAR(255) NOT NULL, '
                        'phone VARCHAR(255) NOT NULL, '
                        'address_id INTEGER NOT NULL, '
                        'FOREIGN KEY(address_id) REFERENCES address(id))'
                    ))
                    db.session.execute(text(
                        'INSERT INTO resident_migration (id, full_name, phone, address_id) '
                        'SELECT id, full_name, phone, address_id FROM resident'
                    ))
                    db.session.execute(text('DROP TABLE resident'))
                    db.session.execute(text('ALTER TABLE resident_migration RENAME TO resident'))
                    db.session.execute(text('PRAGMA foreign_keys=ON'))
                    db.session.commit()
