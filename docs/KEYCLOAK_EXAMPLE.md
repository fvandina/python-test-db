# Integración OAuth2 con Keycloak

## Configuración

Este proyecto usa **OAuth2 Client Credentials** para autenticar las llamadas a la API mediante Keycloak.

### Variables de entorno requeridas

Actualiza tu `.env.local` con:

```bash
KEYCLOAK_BASE_URL=http://localhost:8080
KEYCLOAK_REALM=mi-realm
KEYCLOAK_CLIENT_ID=mi-client-id
KEYCLOAK_CLIENT_SECRET=mi-client-secret
KEYCLOAK_AUDIENCE=api://default
```

## Uso

### 1. Obtener token de acceso

```bash
curl -X POST "http://localhost:8080/realms/mi-realm/protocol/openid-connect/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "grant_type=client_credentials" \
  -d "client_id=mi-client-id" \
  -d "client_secret=mi-client-secret"
```

Respuesta:
```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expires_in": 300,
  "token_type": "Bearer"
}
```

### 2. Llamar a la API protegida

```bash
curl -X GET "http://localhost:8000/api/v1/entregas" \
  -H "Authorization: Bearer eyJhbGciOiJSUzI1NiIsInR5cCI6IkpXVCJ9..."
```

## Protección de endpoints

### Todos los endpoints del módulo `entrega` están protegidos

En `main.py`:
```python
app.include_router(
    entrega_router, 
    prefix=settings.API_V1_PREFIX, 
    dependencies=[Depends(get_current_token)]
)
```

### Proteger endpoints individuales con scopes

```python
from src.core.security import require_scope
from functools import partial

@router.get("/admin-only")
async def admin_endpoint(
    payload: dict = Depends(partial(require_scope, "admin"))
):
    return {"message": "Admin access granted"}
```

## Validación de tokens

Actualmente `verify_signature=False` para desarrollo. En producción:

1. Obtén la JWKS de Keycloak: `http://localhost:8080/realms/mi-realm/protocol/openid-connect/certs`
2. Usa `python-jose` o `PyJWT` para validar la firma
3. Cambia `options = {"verify_signature": True}` en `src/core/security.py`

## Testing

Para tests, puedes:
1. Mock el token en `get_current_token`
2. Usar `app.dependency_overrides` para desactivar la autenticación en tests

```python
from src.main import app
from src.core.security import get_current_token

async def override_get_token():
    return {"sub": "test-user", "scope": "read write"}

app.dependency_overrides[get_current_token] = override_get_token
```
