# AS400 Pedidos API

API REST para gestión de entregas de pedidos en línea con MariaDB 10.11.

## 📋 Descripción

Aplicación FastAPI con arquitectura monolítica modular que implementa un CRUD completo sobre la tabla `entrgpdl`. Diseñada con separación de responsabilidades en capas (Repository, Service, Router) para facilitar el mantenimiento y escalabilidad.

## 🏗️ Arquitectura

### Estructura del Proyecto

```
python-test-dbas400/
├── src/
│   ├── core/                    # Infraestructura común
│   │   ├── config.py            # Configuración por ambiente
│   │   ├── database.py          # Conexión MariaDB
│   │   ├── exceptions.py        # Excepciones personalizadas
│   │   └── logging_config.py    # Sistema de logging
│   ├── modules/                 # Módulos de negocio
│   │   └── entrega/
│   │       ├── model.py         # SQLAlchemy model
│   │       ├── schema.py        # Pydantic schemas
│   │       ├── repository.py    # CRUD operations
│   │       ├── service.py       # Lógica de negocio
│   │       └── router.py        # Endpoints FastAPI
│   └── main.py                  # Punto de entrada
├── scripts/
│   ├── db/
│   │   ├── schema/              # Scripts DDL
│   │   └── seeds/               # Datos iniciales
│   └── setup/
│       ├── init_db.py           # Inicializar BD
│       └── setup_dev.ps1        # Setup completo
├── tests/                       # Tests con pytest
├── LOGGING.md                   # Documentación de logging
└── README.md                    # Este archivo
```

### Flujo de una Petición

```
Cliente HTTP
    ↓
router.py (Endpoints + Validación Pydantic)
    ↓
service.py (Lógica de negocio + Validaciones)
    ↓
repository.py (Operaciones CRUD)
    ↓
model.py (SQLAlchemy ORM)
    ↓
MariaDB 10.11
```

---

## 🚀 Inicio Rápido

### Prerrequisitos

- Python 3.10+
- MariaDB 10.11
- pip

### Setup Automatizado (Recomendado)

```powershell
# Ejecutar script de setup
.\scripts\setup\setup_dev.ps1
```

Este script:
1. ✅ Crea entorno virtual
2. ✅ Instala dependencias
3. ✅ Configura `.env.local`
4. ✅ Inicializa base de datos
5. ✅ Inserta datos de prueba

### Setup Manual

```powershell
# 1. Crear entorno virtual
python -m venv venv
venv\Scripts\activate

# 2. Instalar dependencias
pip install -r requirements.txt

# 3. Configurar variables de entorno
Copy-Item .env.example .env.local
# Editar .env.local con tus credenciales

# 4. Inicializar base de datos
python scripts/setup/init_db.py --env dev

# 5. Iniciar servidor
uvicorn src.main:app --reload
```

---

## 🌍 Configuración por Ambiente

### Desarrollo (Local)

```powershell
# .env.local
ENVIRONMENT=dev
DB_HOST=localhost
DB_PORT=3306
DB_NAME=pedidos_db
DB_USER=root
DB_PASSWORD=tu_password
LOG_LEVEL=DEBUG
```

```powershell
# Iniciar servidor
uvicorn src.main:app --reload
```

### Testing

```powershell
$env:ENVIRONMENT="test"
pytest
```

### Producción

```powershell
# Variables del sistema (no usar archivos .env)
$env:ENVIRONMENT="prod"
$env:DB_HOST="prod-mariadb.company.com"
$env:DB_USER="prod_user"
$env:DB_PASSWORD="secure_password"
$env:LOG_LEVEL="WARNING"

uvicorn src.main:app --host 0.0.0.0 --port 8000 --workers 4
```

---

## 📡 API Endpoints

### Health Check

- `GET /` - Estado de la aplicación
- `GET /health` - Health check

### Entregas

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/entregas` | Crear entrega |
| GET | `/api/v1/entregas` | Listar (paginado) |
| GET | `/api/v1/entregas/{codigo}` | Obtener por código |
| PUT | `/api/v1/entregas/{codigo}` | Actualizar |
| DELETE | `/api/v1/entregas/{codigo}` | Eliminar |
| PATCH | `/api/v1/entregas/{codigo}/estado` | Cambiar estado |
| GET | `/api/v1/entregas/pedido/{codigo_pedido}` | Por pedido |

### Documentación Interactiva

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Ejemplo: Crear Entrega

```bash
POST http://localhost:8000/api/v1/entregas
Content-Type: application/json

{
  "pe_codped": 12345,
  "epl_cartid": "CART-2024-001",
  "epl_nmprrt": "Juan",
  "epl_apprrt": "Pérez",
  "epl_direc1": "Av. Principal 123",
  "epl_ciuden": "Quito",
  "epl_proven": "Pichincha",
  "epl_codpos": "170150",
  "epl_cdpais": "EC",
  "epl_telefc": "+593991234567",
  "epl_mail": "juan.perez@example.com",
  "epl_tipdoc": "CED",
  "epl_iddoc": "1712345678",
  "epl_estado": "PENDIENTE",
  "epl_usrreg": "admin"
}
```

---

## 🧪 Testing

### Ejecutar Tests

```powershell
# Todos los tests
pytest

# Con cobertura
pytest --cov=src tests/

# Solo tests unitarios
pytest -m unit

# Tests específicos
pytest tests/modules/entrega/test_repository.py
```

### Estructura de Tests

```
tests/
├── conftest.py                    # Fixtures globales
└── modules/
    └── entrega/
        ├── test_repository.py     # Tests CRUD
        ├── test_service.py        # Tests lógica negocio
        └── test_router.py         # Tests API endpoints
```

---

## 📊 Base de Datos

### Modelo: entrgpdl

| Campo | Tipo | Descripción |
|-------|------|-------------|
| epl_codigo | INT UNSIGNED | PK - Código único (AUTO_INCREMENT) |
| pe_codped | INT UNSIGNED | Código del pedido |
| epl_cartid | VARCHAR(256) | ID del carrito (UNIQUE) |
| epl_nmprrt | VARCHAR(60) | Nombres quien retira |
| epl_apprrt | VARCHAR(60) | Apellidos quien retira |
| epl_direc1 | VARCHAR(256) | Dirección línea 1 |
| epl_ciuden | VARCHAR(256) | Ciudad |
| epl_proven | VARCHAR(256) | Provincia/Estado |
| epl_codpos | VARCHAR(60) | Código postal |
| epl_telefc | VARCHAR(20) | Teléfono |
| epl_mail | VARCHAR(120) | Email |
| epl_estado | VARCHAR(10) | Estado (PENDIENTE, etc.) |
| epl_fechrg | TIMESTAMP | Fecha de registro |

### Estados Válidos

```
PENDIENTE → PROCESANDO → ENVIADO → ENTREGADO
    ↓            ↓
CANCELADO ← CANCELADO
```

### Scripts de BD

Ver documentación completa en [`scripts/db/README.md`](scripts/db/README.md)

```powershell
# Reiniciar BD con datos de ejemplo
python scripts/setup/init_db.py --env dev --reset

# Solo crear schema (sin datos)
mysql -u root -p < scripts/db/schema/001_create_entrgpdl.sql
```

---

## 📝 Logging

Sistema de logging estructurado que se adapta por ambiente.

### Por Ambiente

| Ambiente | Formato | Salida |
|----------|---------|--------|
| DEV | Texto con colores | Consola |
| TEST | Texto simple | Consola |
| PROD | JSON estructurado | Consola + Archivo |

### Uso en Código

```python
from src.core.logging_config import get_logger

logger = get_logger(__name__)

logger.info("Operación exitosa")
logger.warning("Advertencia: %s", detalle)
logger.error("Error procesando", exc_info=True)
```

### Con Contexto

```python
from src.core.logging_config import LogContext

with LogContext(request_id="abc123", user_id="user01"):
    logger.info("Procesando entrega")
    # Todos los logs incluirán request_id y user_id
```

Ver documentación completa en [`LOGGING.md`](LOGGING.md)

---

## 🔧 Desarrollo

### Formatear Código

```powershell
black src/ tests/
```

### Linting

```powershell
# Flake8
flake8 src/ tests/

# Pylint
pylint src/ tests/
```

### Type Checking

```powershell
mypy src/
```

---

## 🗂️ Scripts de Base de Datos

### Estructura

```
scripts/db/
├── schema/              # DDL (CREATE TABLE)
│   └── 001_create_entrgpdl.sql
└── seeds/               # Datos iniciales
    ├── dev/             # 10 entregas de ejemplo
    └── test/            # 3 entregas mínimas
```

### Comandos

```powershell
# Inicializar BD para desarrollo
python scripts/setup/init_db.py --env dev

# Inicializar para testing
python scripts/setup/init_db.py --env test

# Reiniciar (elimina datos)
python scripts/setup/init_db.py --env dev --reset
```

Ver más en [`scripts/db/README.md`](scripts/db/README.md)

---

## 🌟 Características

### ✅ Arquitectura
- Monolito modular con separación de capas
- Repository pattern para acceso a datos
- Service layer para lógica de negocio
- Dependency injection con FastAPI

### ✅ Validación
- Pydantic para validación automática
- Type hints en todo el código
- Validaciones de negocio en service layer

### ✅ Logging
- Logs con colores en desarrollo
- Logs estructurados JSON en producción
- Context manager para request tracing

### ✅ Testing
- Tests unitarios con pytest
- Fixtures reutilizables
- Coverage reporting

### ✅ Base de Datos
- Scripts SQL organizados por ambiente
- Seeds para datos de prueba
- Script Python para inicialización automatizada

### ✅ Documentación
- OpenAPI/Swagger automático
- Docstrings en todos los módulos
- README completos por módulo

---

## 📚 Documentación Adicional

- **[LOGGING.md](LOGGING.md)** - Sistema de logging detallado
- **[scripts/db/README.md](scripts/db/README.md)** - Scripts de base de datos
- **[Swagger UI](http://localhost:8000/docs)** - API interactiva (cuando el servidor está corriendo)

---

## 🐛 Troubleshooting

### Error: "Unable to connect to database"

**Solución:**
1. Verificar que MariaDB esté corriendo
2. Comprobar credenciales en `.env.local`
3. Verificar que la BD `pedidos_db` exista

### Error: "Table 'entrgpdl' doesn't exist"

**Solución:**
```powershell
python scripts/setup/init_db.py --env dev
```

### Error al importar módulos

**Solución:**
```powershell
# Asegurarse de estar en el directorio raíz
cd python-test-dbas400

# Activar entorno virtual
venv\Scripts\activate
```

### Tests fallan

**Solución:**
```powershell
# Verificar ambiente de test
$env:ENVIRONMENT="test"
pytest -v
```

---

## 🤝 Contribuir

### Workflow

1. Crear branch desde `main`
2. Hacer cambios siguiendo la arquitectura de capas
3. Escribir tests para código nuevo
4. Ejecutar linters: `black`, `flake8`, `pylint`
5. Ejecutar tests: `pytest`
6. Crear Pull Request

### Convenciones

- **Código**: PEP 8, type hints, docstrings
- **Commits**: Mensajes descriptivos en español
- **Tests**: Cobertura >80%
- **Logging**: Usar niveles apropiados

---

## 📄 Licencia

MIT

---

## 📞 Soporte

Para preguntas o issues:
1. Revisar documentación en `docs/`
2. Ver ejemplos en `tests/`
3. Consultar logs en modo DEBUG

---

## 🎯 Próximos Pasos Sugeridos

Después de completar el setup:

1. ✅ **Explora la API**
   ```
   http://localhost:8000/docs
   ```

2. ✅ **Ejecuta los tests**
   ```powershell
   pytest -v
   ```

3. ✅ **Revisa los logs**
   - Observa los logs con colores en consola
   - Prueba crear una entrega y ver el flujo completo

4. ✅ **Agrega un nuevo módulo**
   - Copia la estructura de `modules/entrega/`
   - Sigue el mismo patrón: model → schema → repository → service → router

5. ✅ **Lee la documentación**
   - `LOGGING.md` para entender el sistema de logs
   - `scripts/db/README.md` para gestión de BD
