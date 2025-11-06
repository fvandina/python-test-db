"""
Configuración de la base de datos DB2 AS/400.
"""

from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from src.core.config import settings


# Motor de base de datos
engine = create_engine(
    settings.database_url,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
    pool_timeout=settings.DB_POOL_TIMEOUT,
    echo=settings.DEBUG,  # Log de queries SQL en modo debug
)

# SessionLocal: factory para crear sesiones de BD
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base para modelos SQLAlchemy
Base = declarative_base()


def get_db() -> Session:
    """
    Dependency para obtener sesión de base de datos.
    
    Uso en FastAPI:
        @app.get("/entregas")
        def list_entregas(db: Session = Depends(get_db)):
            ...
    
    Yields:
        Session: Sesión de base de datos
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
