import os

from flask import Flask
from flask_cors import CORS
from flask_restx import Api
from config.db_config import init_db
from config.mongo_config import init_mongo
from config.const_config import BASE_URL
from controller import address_ns, demand_ns, resident_ns, index_bp

def create_app(config_override=None):
    app = Flask(__name__)
    if config_override:
        app.config.update(config_override)

    if 'DEMANDS_STORAGE' not in app.config:
        # Existing controller tests seed Demand through SQLAlchemy directly.
        # Application runs default to the JSON store unless Docker selects Mongo.
        app.config['DEMANDS_STORAGE'] = (
            'sqlalchemy' if app.testing else os.getenv('DEMANDS_STORAGE', 'json')
        )

    if app.config['DEMANDS_STORAGE'] not in {'json', 'mongodb', 'sqlalchemy'}:
        raise ValueError('DEMANDS_STORAGE must be json, mongodb, or sqlalchemy.')

    CORS(app)

    init_db(app)
    init_mongo(app)

    app.register_blueprint(index_bp)

    api = Api(app, title='Local Demands API', version='1.0',
              description='API de demandas locais', doc=f'/{BASE_URL}/docs')
    api.add_namespace(address_ns, path=f'/{BASE_URL}/address')
    api.add_namespace(demand_ns, path=f'/{BASE_URL}/demands')
    api.add_namespace(resident_ns, path=f'/{BASE_URL}/residents')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
