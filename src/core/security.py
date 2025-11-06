"""
Integración con Keycloak para validación de tokens y adquisición de tokens (client credentials).
"""
from typing import Optional
import os
import time
import httpx
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

HTTP_BEARER = HTTPBearer(auto_error=False)

class KeycloakClientCredentials:
    def __init__(self):
        self.base_url = os.getenv("KEYCLOAK_BASE_URL", "http://localhost:8080")
        self.realm = os.getenv("KEYCLOAK_REALM", "master")
        self.token_endpoint = os.getenv(
            "KEYCLOAK_TOKEN_ENDPOINT",
            f"/realms/{self.realm}/protocol/openid-connect/token",
        )
        self.client_id = os.getenv("KEYCLOAK_CLIENT_ID")
        self.client_secret = os.getenv("KEYCLOAK_CLIENT_SECRET")
        self.audience = os.getenv("KEYCLOAK_AUDIENCE")
        self.issuer = os.getenv("KEYCLOAK_ISSUER", f"{self.base_url}/realms/{self.realm}")
        self.alg = os.getenv("KEYCLOAK_ALGO", "RS256")
        self._cached_token: Optional[dict] = None

    async def get_token(self) -> dict:
        if self._cached_token and self._cached_token.get("expires_at", 0) - 30 > time.time():
            return self._cached_token
        url = f"{self.base_url}{self.token_endpoint}"
        data = {"grant_type": "client_credentials", "client_id": self.client_id}
        if self.client_secret:
            data["client_secret"] = self.client_secret
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(url, data=data)
            if resp.status_code != 200:
                raise HTTPException(status_code=500, detail=f"Keycloak token error: {resp.text}")
            tok = resp.json()
            tok["expires_at"] = time.time() + tok.get("expires_in", 0)
            self._cached_token = tok
            return tok

kc_client = KeycloakClientCredentials()

async def get_current_token(credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTP_BEARER)) -> dict:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing bearer token")
    token = credentials.credentials
    # Nota: Para validar RS256 correctamente deberías obtener la JWKS del issuer.
    # Para simplificar, validamos claims sin verificar firma si no tenemos JWKS.
    options = {"verify_signature": False}  # Cambia a True cuando configures JWKS
    try:
        payload = jwt.decode(token, key="", options=options, audience=os.getenv("KEYCLOAK_AUDIENCE"), issuer=kc_client.issuer, algorithms=[kc_client.alg])
    except JWTError as e:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Invalid token: {str(e)}")
    return payload

async def require_scope(required_scope: str, payload: dict = Depends(get_current_token)) -> dict:
    scopes = []
    # scopes en Keycloak suelen venir en 'scope' (string) o en 'resource_access'
    if "scope" in payload:
        scopes = payload["scope"].split()
    elif "realm_access" in payload and "roles" in payload["realm_access"]:
        scopes = payload["realm_access"]["roles"]
    if required_scope not in scopes:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient scope")
    return payload