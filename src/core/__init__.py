"""
Módulo core: infraestructura común de la aplicación.
"""

from src.core.config import settings, get_settings
from src.core.database import engine, SessionLocal, Base, get_db
from src.core.exceptions import (
    EntregaNotFoundException,
    EntregaAlreadyExistsException,
    DatabaseConnectionException,
    ValidationException,
)

__all__ = [
    "settings",
    "get_settings",
    "engine",
    "SessionLocal",
    "Base",
    "get_db",
    "EntregaNotFoundException",
    "EntregaAlreadyExistsException",
    "DatabaseConnectionException",
    "ValidationException",
]
