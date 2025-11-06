# Sistema de Logging

Este proyecto implementa un sistema de logging estructurado que se adapta según el ambiente.

## 📊 Características

### Por Ambiente

| Ambiente | Formato | Destino | Nivel por defecto |
|----------|---------|---------|-------------------|
| **DEV** | Texto con colores | Consola | DEBUG |
| **TEST** | Texto simple | Consola | INFO |
| **PROD** | JSON estructurado | Consola + Archivo | WARNING |

---

## 🎨 Logging en Desarrollo

### Formato con colores
```
2024-11-05 14:30:15 | INFO     | app.entrega.service:45 | Entrega creada exitosamente
2024-11-05 14:30:16 | WARNING  | app.entrega.repository:89 | Entrega ya existe
2024-11-05 14:30:17 | ERROR    | app.core.database:23 | Error de conexión a BD
```

### Colores por nivel
- 🔵 **DEBUG**: Cyan
- 🟢 **INFO**: Verde
- 🟡 **WARNING**: Amarillo (bold)
- 🔴 **ERROR**: Rojo (bold)
- ⚫ **CRITICAL**: Rojo sobre blanco (bold)

---

## 📦 Logging en Producción

### Formato JSON estructurado
```json
{
  "timestamp": "2024-11-05T14:30:15.123Z",
  "level": "INFO",
  "logger": "app.entrega.service",
  "message": "Entrega creada exitosamente",
  "request_id": "abc123",
  "user_id": "user_001"
}
```

### Ventajas del formato JSON:
- ✅ Fácil de parsear por herramientas (ELK, Splunk, etc.)
- ✅ Incluye metadatos estructurados
- ✅ Compatible con sistemas de agregación de logs

---

## 🔧 Uso en el Código

### 1. Importar el logger

```python
from src.core.logging_config import get_logger

logger = get_logger(__name__)
```

### 2. Niveles de logging

```python
# DEBUG: Información detallada para debugging
logger.debug("Valor de variable: %s", valor)

# INFO: Eventos importantes del flujo normal
logger.info("Usuario %s inició sesión", username)

# WARNING: Situaciones inesperadas pero manejables
logger.warning("Intento de crear entrega duplicada: %s", codigo)

# ERROR: Errores que afectan la funcionalidad
logger.error("Error al conectar con BD", exc_info=True)

# CRITICAL: Errores graves que pueden detener la app
logger.critical("Base de datos inaccesible")
```

### 3. Logging con contexto adicional

```python
from src.core.logging_config import LogContext

# Agregar información de contexto a todos los logs dentro del bloque
with LogContext(request_id="req-123", user_id="user-456"):
    logger.info("Procesando entrega")
    # Todos los logs incluirán request_id y user_id
```

### 4. Logging de excepciones

```python
try:
    resultado = operacion_riesgosa()
except Exception as e:
    logger.error(
        "Error al procesar entrega %s",
        codigo,
        exc_info=True,  # Incluye el traceback completo
        extra={"entrega_id": codigo, "estado": estado}
    )
    raise
```

---

## 📝 Ejemplos Prácticos

### En un Repository

```python
from src.core.logging_config import get_logger

logger = get_logger(__name__)

class EntregaRepository:
    def create(self, db: Session, entrega: EntregaCreate):
        logger.info("Creando entrega para pedido %s", entrega.pe_codped)
        
        try:
            db_entrega = EntregaPedidoLinea(**entrega.model_dump())
            db.add(db_entrega)
            db.commit()
            
            logger.info(
                "Entrega creada exitosamente",
                extra={"entrega_codigo": db_entrega.epl_codigo}
            )
            return db_entrega
            
        except Exception as e:
            logger.error(
                "Error al crear entrega",
                exc_info=True,
                extra={"pedido": entrega.pe_codped}
            )
            db.rollback()
            raise
```

### En un Service

```python
from src.core.logging_config import get_logger

logger = get_logger(__name__)

class EntregaService:
    def crear_entrega(self, db: Session, entrega: EntregaCreate):
        logger.debug("Validando datos de entrega: %s", entrega.epl_cartid)
        
        # Validaciones
        if self.repository.get_by_carrito(db, entrega.epl_cartid):
            logger.warning(
                "Intento de crear entrega duplicada",
                extra={"carrito_id": entrega.epl_cartid}
            )
            raise EntregaAlreadyExistsException(...)
        
        logger.info("Creando nueva entrega para carrito %s", entrega.epl_cartid)
        return self.repository.create(db, entrega)
```

### En un Router (con request_id)

```python
from src.core.logging_config import get_logger, LogContext
import uuid

logger = get_logger(__name__)

@router.post("/entregas")
def crear_entrega(entrega: EntregaCreate, db: Session = Depends(get_db)):
    request_id = str(uuid.uuid4())
    
    with LogContext(request_id=request_id):
        logger.info("Recibido request para crear entrega")
        
        try:
            resultado = entrega_service.crear_entrega(db, entrega)
            logger.info("Entrega creada exitosamente")
            return resultado
            
        except Exception as e:
            logger.error("Error al procesar request", exc_info=True)
            raise
```

---

## 🔍 Consultas de Logs

### Desarrollo (consola)
```powershell
# Ver todos los logs
uvicorn src.main:app --reload

# Filtrar por nivel
uvicorn src.main:app --reload | Select-String "ERROR"
```

### Producción (archivos JSON)

```bash
# Buscar todos los errores del último día
jq 'select(.level == "ERROR")' logs/app.log

# Filtrar por request_id específico
jq 'select(.request_id == "abc123")' logs/app.log

# Contar errores por tipo
jq 'select(.level == "ERROR") | .message' logs/app.log | sort | uniq -c
```

---

## ⚙️ Configuración

### Variables de entorno

```bash
# Nivel de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
LOG_LEVEL=INFO

# En producción, especificar archivo de logs
LOG_FILE=logs/app.log
```

### Configuración programática

```python
from src.core.logging_config import setup_logging

# Cambiar nivel de logging en runtime
logger = setup_logging(log_level="DEBUG", log_file="logs/debug.log")
```

---

## 📁 Estructura de Archivos de Log (Producción)

```
logs/
├── app.log              # Logs principales en JSON
├── app.log.2024-11-05   # Rotación diaria automática
├── error.log            # Solo errores (opcional)
└── access.log           # Logs de acceso HTTP (uvicorn)
```

---

## 🎯 Mejores Prácticas

### ✅ DO:
- Usar niveles apropiados (no todo es INFO o ERROR)
- Incluir contexto relevante en `extra={}`
- Usar `exc_info=True` para excepciones
- Loguear operaciones importantes (create, update, delete)
- Usar f-strings o % para interpolación lazy

### ❌ DON'T:
- Loguear información sensible (passwords, tokens, PII)
- Usar logging excesivo en loops (puede llenar disco)
- Concatenar strings con `+` (usa f-strings o %)
- Loguear objetos completos sin serializar

### Ejemplo de logging seguro

```python
# ❌ MAL: Loguea información sensible
logger.info(f"Usuario autenticado: {user.password}")

# ✅ BIEN: Solo información no sensible
logger.info("Usuario autenticado", extra={"user_id": user.id})

# ❌ MAL: Concatenación ineficiente
logger.info("Procesando " + str(cantidad) + " entregas")

# ✅ BIEN: Interpolación lazy
logger.info("Procesando %d entregas", cantidad)
```

---

## 🔌 Integración con Herramientas Externas

### ELK Stack (Elasticsearch, Logstash, Kibana)

1. Los logs en JSON van directamente a Elasticsearch
2. Visualizar en Kibana con queries:
   ```
   level: "ERROR" AND logger: "app.entrega.*"
   ```

### Sentry (Monitoreo de errores)

```python
import sentry_sdk

sentry_sdk.init(
    dsn="tu-dsn",
    traces_sample_rate=1.0,
    environment=settings.ENVIRONMENT
)

# Los errores logueados se envían automáticamente a Sentry
```

### CloudWatch (AWS)

Los logs en JSON se pueden enviar directamente a CloudWatch Logs para monitoreo en AWS.

---

## 📊 Ejemplo de Dashboard de Logs

En producción, puedes crear dashboards con:
- Cantidad de requests por minuto
- Tasa de errores
- Latencia promedio por endpoint
- Logs agrupados por `request_id`

Herramientas: Grafana, Kibana, DataDog, New Relic
