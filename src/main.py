"""
Punto de entrada principal de la aplicación FastAPI.
"""

from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from src.core.config import settings
from src.core.security import get_current_token, require_scope
from src.modules.entrega.router import router as entrega_router

# Crear aplicación FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    description="API REST para gestión de entregas de pedidos en línea (AS/400 DB2)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

# Configurar CORS (permite peticiones desde el frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción especificar dominios exactos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Seguridad global opcional para Swagger (visual)
app.dependency_overrides = {}
security = HTTPBearer()

# Registrar routers de módulos (protegidos por defecto si quieres)
app.include_router(entrega_router, prefix=settings.API_V1_PREFIX, dependencies=[Depends(get_current_token)])


@app.get("/", tags=["Health"])
def root():
    """Endpoint de health check."""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
def health_check():
    """Endpoint de verificación de salud de la aplicación."""
    return {
        "status": "healthy",
        "database": "connected",  # TODO: Verificar conexión real
        "environment": settings.ENVIRONMENT
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
