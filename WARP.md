# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

FastAPI application with modular monolithic architecture for managing delivery orders. Uses MariaDB 10.11 and implements a complete CRUD over the `entrgpdl` table. Focused on clean architecture with separation of concerns across Repository, Service, and Router layers.

## Common Commands

### Development

```powershell
# Setup completo automatizado
.\scripts\setup\setup_dev.ps1

# Activar entorno virtual
venv\Scripts\activate

# Iniciar servidor de desarrollo
uvicorn src.main:app --reload

# Iniciar con logs detallados
$env:LOG_LEVEL="DEBUG"
uvicorn src.main:app --reload
```

### Database

```powershell
# Inicializar BD (dev)
python scripts/setup/init_db.py --env dev

# Inicializar BD (test)
python scripts/setup/init_db.py --env test

# Reiniciar BD (elimina datos)
python scripts/setup/init_db.py --env dev --reset

# Ejecutar schema manualmente
mysql -u root -p < scripts/db/schema/001_create_entrgpdl.sql
```

### Testing

```powershell
# Todos los tests
pytest

# Tests con cobertura
pytest --cov=src tests/

# Tests específicos
pytest tests/modules/entrega/test_repository.py -v

# Solo tests unitarios
pytest -m unit

# Solo tests de integración
pytest -m integration
```

### Code Quality

```powershell
# Formatear código
black src/ tests/

# Linting
flake8 src/ tests/
pylint src/ tests/

# Type checking
mypy src/
```

## Architecture

### Layer Structure

```
Cliente HTTP
    ↓
Router (FastAPI endpoints + Pydantic validation)
    ↓
Service (Business logic + validations)
    ↓
Repository (CRUD operations)
    ↓
Model (SQLAlchemy ORM)
    ↓
MariaDB 10.11
```

### Module Organization

Each business module follows this structure:

```
src/modules/{module_name}/
├── model.py         # SQLAlchemy model (DB table)
├── schema.py        # Pydantic schemas (validation)
├── repository.py    # Data access layer (CRUD)
├── service.py       # Business logic
└── router.py        # API endpoints
```

**Key principle:** Each layer only communicates with the layer directly below it.

### Core Infrastructure

```
src/core/
├── config.py          # Environment-based configuration
├── database.py        # MariaDB connection & session
├── exceptions.py      # Custom HTTP exceptions
└── logging_config.py  # Structured logging system
```

## Important Implementation Details

### 1. Database Configuration

- **MariaDB 10.11** (not DB2/AS400)
- Connection: PyMySQL driver (`mysql+pymysql://`)
- Table: `entrgpdl` (lowercase, no schema prefix)
- Charset: `utf8mb4_unicode_ci`

### 2. Environment Management

**Three environments:**
- **dev**: Local development (reads `.env.local`)
- **test**: Automated testing (reads `.env.test`)
- **prod**: Production (reads system environment variables only)

**Configuration loading:**
```python
from src.core.config import settings

# Auto-loads based on ENVIRONMENT variable
db_url = settings.database_url
```

### 3. Logging System

**Adaptive by environment:**
- **DEV**: Colored console logs (coloredlogs)
- **TEST**: Simple text logs
- **PROD**: Structured JSON logs

**Usage:**
```python
from src.core.logging_config import get_logger

logger = get_logger(__name__)
logger.info("Message", extra={"key": "value"})
```

**With context:**
```python
from src.core.logging_config import LogContext

with LogContext(request_id="abc", user_id="123"):
    logger.info("Processing")  # Includes context automatically
```

See `LOGGING.md` for complete documentation.

### 4. State Transitions

Delivery states follow strict transitions:

```
PENDIENTE → PROCESANDO → ENVIADO → ENTREGADO
    ↓            ↓
CANCELADO ← CANCELADO
```

Validated in `service.py:cambiar_estado_entrega()`

### 5. Repository Pattern

All database operations go through repositories:

```python
# ✅ CORRECT
from src.modules.entrega.repository import entrega_repository

entrega = entrega_repository.get_by_id(db, codigo)

# ❌ WRONG - Never query directly in router/service
entrega = db.query(EntregaPedidoLinea).filter(...).first()
```

### 6. Dependency Injection

Database sessions are injected via FastAPI's `Depends`:

```python
from fastapi import Depends
from sqlalchemy.orm import Session
from src.core.database import get_db

@router.get("/entregas/{codigo}")
def get_entrega(codigo: int, db: Session = Depends(get_db)):
    return entrega_service.obtener_entrega(db, codigo)
```

## Database Scripts Organization

### Structure

```
scripts/db/
├── schema/              # DDL (CREATE, ALTER)
│   └── 001_create_entrgpdl.sql
└── seeds/               # DML (INSERT)
    ├── dev/             # 10 sample records
    │   └── 001_entregas_sample.sql
    └── test/            # 3 minimal records
        └── 001_entregas_test.sql
```

### Execution Order

**ALWAYS:**
1. Schema first (DDL)
2. Seeds second (DML)

**Naming convention:** `XXX_description.sql` (e.g., `001_`, `002_`)

See `scripts/db/README.md` for complete documentation.

## Testing Strategy

### Test Organization

```
tests/
├── conftest.py              # Global fixtures (db_session, client, sample_data)
└── modules/
    └── entrega/
        ├── test_repository.py   # Unit tests for CRUD
        ├── test_service.py      # Unit tests for business logic
        └── test_router.py       # Integration tests for API
```

### Fixtures

- `db_session`: SQLite in-memory database
- `client`: TestClient with overridden DB
- `sample_entrega_data`: Dict with test data
- `sample_entrega_create`: EntregaCreate object

### Markers

- `@pytest.mark.unit`: Unit tests
- `@pytest.mark.integration`: Integration tests (real DB)
- `@pytest.mark.slow`: Slow-running tests

## Adding New Modules

To add a new business module (e.g., `pedido`):

1. **Create module structure:**
```powershell
New-Item -ItemType Directory -Path "src\modules\pedido"
```

2. **Copy entrega structure:**
```powershell
Copy-Item "src\modules\entrega\*" "src\modules\pedido\"
```

3. **Rename classes and update:**
- `model.py`: Change table name, fields
- `schema.py`: Update Pydantic models
- `repository.py`: Adapt CRUD operations
- `service.py`: Implement business logic
- `router.py`: Define endpoints

4. **Register router in `main.py`:**
```python
from src.modules.pedido.router import router as pedido_router

app.include_router(pedido_router, prefix=settings.API_V1_PREFIX)
```

5. **Create tests:**
```powershell
New-Item -ItemType Directory -Path "tests\modules\pedido"
```

## Common Patterns

### Creating an entity

```python
# Router
@router.post("/entregas")
def crear(entrega: EntregaCreate, db: Session = Depends(get_db)):
    return entrega_service.crear_entrega(db, entrega)

# Service (validations)
def crear_entrega(self, db: Session, entrega: EntregaCreate):
    # Business validations
    if self.repository.get_by_carrito(db, entrega.epl_cartid):
        raise EntregaAlreadyExistsException(...)
    
    return self.repository.create(db, entrega)

# Repository (database)
def create(self, db: Session, entrega: EntregaCreate):
    db_entrega = EntregaPedidoLinea(**entrega.model_dump())
    db.add(db_entrega)
    db.commit()
    db.refresh(db_entrega)
    return db_entrega
```

### Error handling

```python
# Custom exceptions in src/core/exceptions.py
class EntregaNotFoundException(HTTPException):
    def __init__(self, codigo: int):
        super().__init__(
            status_code=404,
            detail=f"Entrega {codigo} no encontrada"
        )

# Usage in service
if not entrega:
    raise EntregaNotFoundException(codigo)
```

### Pagination

```python
# Service
def listar_entregas(self, db, page=1, page_size=50):
    skip = (page - 1) * page_size
    items = self.repository.get_all(db, skip=skip, limit=page_size)
    total = self.repository.count(db)
    
    return EntregaListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=items
    )
```

## Key Files to Reference

When working on specific features:

- **Database changes**: `scripts/db/README.md`, `scripts/db/schema/`
- **Logging**: `LOGGING.md`, `src/core/logging_config.py`
- **Configuration**: `src/core/config.py`, `.env.example`
- **API patterns**: `src/modules/entrega/router.py`
- **Business logic**: `src/modules/entrega/service.py`
- **Test patterns**: `tests/conftest.py`, `tests/modules/entrega/`

## Development Guidelines

### Code Style

- **Language**: Python 3.10+
- **Style**: PEP 8
- **Type hints**: Required on all functions
- **Docstrings**: Required on all public functions/classes (Spanish)
- **Comments**: Inline comments in Spanish

### Commit Messages

Format: `<type>: <description>` (in Spanish)

Examples:
- `feat: agregar endpoint para cambiar estado`
- `fix: corregir validación de código postal`
- `docs: actualizar README con nuevos comandos`
- `test: agregar tests para repository`

### Before Committing

```powershell
# 1. Format
black src/ tests/

# 2. Lint
flake8 src/ tests/

# 3. Tests
pytest

# 4. Coverage (should be >80%)
pytest --cov=src tests/
```

## Troubleshooting Common Issues

### Import errors

**Solution:** Always run from project root with venv activated
```powershell
cd python-test-dbas400
venv\Scripts\activate
```

### Database connection fails

1. Check MariaDB is running
2. Verify credentials in `.env.local`
3. Ensure database exists: `CREATE DATABASE pedidos_db`

### Tests fail with DB errors

**Solution:** Tests use SQLite in-memory, not MariaDB. Check `conftest.py` fixtures.

### Circular import errors

**Solution:** Follow layer structure. Never import from a higher layer (e.g., service importing from router).

## Security Notes

### Never Commit

- `.env.local`, `.env.test`, `.env.prod` (actual credentials)
- `venv/` directory
- `__pycache__/` directories
- Database backups with sensitive data

### Always Commit

- `.env.example` (template)
- SQL scripts (without passwords)
- Documentation

## Performance Considerations

- **Connection pooling**: Configured in `src/core/database.py`
  - `pool_size=5`, `max_overflow=10`
- **Query optimization**: Use indexes (defined in `001_create_entrgpdl.sql`)
- **Pagination**: Always paginate list endpoints (default 50 items)
- **Logging**: Use appropriate levels to avoid I/O overhead in prod

## Future Enhancements

Recommended next steps for this codebase:

1. Add authentication/authorization (JWT)
2. Implement rate limiting
3. Add Alembic for database migrations
4. Set up CI/CD pipeline
5. Add more business modules (pedido, cliente, producto)
6. Implement caching (Redis)
7. Add monitoring (Sentry, Prometheus)