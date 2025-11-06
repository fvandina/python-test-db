"""
Configuración centralizada de la aplicación.
Carga variables de entorno según el ambiente (dev, test, prod).
"""

import os
from functools import lru_cache
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Configuración de la aplicación.
    
    En DEV/TEST: Lee desde archivos .env.local o .env.test
    En PROD: Lee desde variables de entorno del sistema
    """
    
    # Ambiente
    ENVIRONMENT: str = "dev"
    DEBUG: bool = True
    LOG_LEVEL: str = "DEBUG"
    
    # Application
    APP_NAME: str = "AS400 Pedidos API"
    API_V1_PREFIX: str = "/api/v1"
    
    # Database MariaDB
    DB_HOST: str
    DB_PORT: int = 3306
    DB_NAME: str = "pedidos_db"
    DB_USER: str
    DB_PASSWORD: str
    DB_CHARSET: str = "utf8mb4"
    
    # Connection pool
    DB_POOL_SIZE: int = 5
    DB_MAX_OVERFLOW: int = 10
    DB_POOL_TIMEOUT: int = 30
    
    # OAuth2 / Keycloak
    KEYCLOAK_BASE_URL: str = "http://localhost:8080"
    KEYCLOAK_REALM: str = "master"
    KEYCLOAK_TOKEN_ENDPOINT: str = ""
    KEYCLOAK_CLIENT_ID: str = ""
    KEYCLOAK_CLIENT_SECRET: str = ""
    KEYCLOAK_AUDIENCE: str = ""
    KEYCLOAK_ISSUER: str = ""
    KEYCLOAK_ALGO: str = "RS256"
    
    @property
    def database_url(self) -> str:
        """Construye la URL de conexión a MariaDB."""
        return (
            f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            f"?charset={self.DB_CHARSET}"
        )
    
    class Config:
        # En dev/test busca archivo .env
        # En prod solo usa variables del sistema
        env_file = ".env.local" if os.getenv("ENVIRONMENT") != "prod" else None
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """
    Factory que retorna la configuración (singleton).
    Se crea una sola vez y se reutiliza.
    """
    return Settings()


# Instancia global de configuración
settings = get_settings()
