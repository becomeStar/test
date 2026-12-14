"""Select the legacy SQLite behavior without loading SQLite models on other DBs."""
from django.db import connection


def SearchBackend(params):
    if connection.vendor == 'sqlite':
        from .sqlite import LegacySQLiteBackend
        return LegacySQLiteBackend(params)
    from modelsearch.backends.database import SearchBackend as database_backend
    return database_backend(params)
