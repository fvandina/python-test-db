"""
Fixtures globales para pytest.
"""

import pytest
from typing import Generator
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from src.main import app
from src.core.database import Base, get_db
from src.modules.entrega.schema import EntregaCreate


# Database de prueba en memoria
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)

TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def db_session() -> Generator[Session, None, None]:
    """
    Fixture que proporciona una sesión de base de datos para pruebas.
    Crea las tablas antes de cada test y las elimina después.
    """
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(db_session: Session) -> Generator[TestClient, None, None]:
    """
    Fixture que proporciona un cliente HTTP de prueba.
    Sobreescribe la dependencia de la base de datos.
    """
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()


@pytest.fixture
def sample_entrega_data() -> dict:
    """Fixture con datos de ejemplo para una entrega."""
    return {
        "pe_codped": 12345,
        "epl_cartid": "CART-TEST-001",
        "epl_nmprrt": "Juan",
        "epl_apprrt": "Pérez",
        "epl_compan": "Test Company",
        "epl_direc1": "Calle Principal 123",
        "epl_direc2": "Piso 2",
        "epl_ciuden": "Quito",
        "epl_proven": "Pichincha",
        "epl_codpos": "170150",
        "epl_cdpais": "EC",
        "epl_telefc": "+593991234567",
        "epl_mail": "test@example.com",
        "epl_tipdoc": "CED",
        "epl_iddoc": "1712345678",
        "epl_nomcom": "Test Trading",
        "epl_estado": "PENDIENTE",
        "epl_usrreg": "test_user"
    }


@pytest.fixture
def sample_entrega_create(sample_entrega_data: dict) -> EntregaCreate:
    """Fixture que retorna un objeto EntregaCreate."""
    return EntregaCreate(**sample_entrega_data)
