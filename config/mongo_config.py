from __future__ import annotations

import os
from typing import TYPE_CHECKING

from flask import current_app

if TYPE_CHECKING:
    from pymongo.database import Database


def init_mongo(app):
    """Initialize the shared MongoDB client and expose its database to Flask."""
    if app.config.get('DEMANDS_STORAGE', 'json') != 'mongodb':
        app.extensions['mongo_client'] = None
        app.extensions['mongo_db'] = None
        return None

    from pymongo import MongoClient
    from pymongo.errors import PyMongoError

    mongo_uri = app.config.get('MONGO_URI') or os.getenv('MONGO_URI')
    if not mongo_uri:
        raise RuntimeError(
            'MONGO_URI is required when DEMANDS_STORAGE is mongodb.'
        )

    database_name = (
        app.config.get('MONGO_DB_NAME')
        or os.getenv('MONGO_DB_NAME')
        or 'local_demands'
    )
    timeout_ms = int(
        app.config.get('MONGO_SERVER_SELECTION_TIMEOUT_MS')
        or os.getenv('MONGO_SERVER_SELECTION_TIMEOUT_MS', '5000')
    )

    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=timeout_ms)
    try:
        client.admin.command('ping')
    except PyMongoError as exc:
        client.close()
        raise RuntimeError('Could not connect to MongoDB.') from exc

    app.extensions['mongo_client'] = client
    app.extensions['mongo_db'] = client[database_name]
    return app.extensions['mongo_db']


def get_mongo_db() -> Database:
    """Return the MongoDB database configured for the active Flask app."""
    mongo_db = current_app.extensions.get('mongo_db')
    if mongo_db is None:
        raise RuntimeError('MongoDB is not initialized for this application.')
    return mongo_db
