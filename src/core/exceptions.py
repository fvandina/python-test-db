"""
Excepciones personalizadas de la aplicación.
"""

from fastapi import HTTPException, status


class EntregaNotFoundException(HTTPException):
    """Excepción cuando no se encuentra una entrega."""
    
    def __init__(self, codigo: int):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Entrega con código {codigo} no encontrada"
        )


class EntregaAlreadyExistsException(HTTPException):
    """Excepción cuando ya existe una entrega con el mismo código."""
    
    def __init__(self, codigo: int):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Entrega con código {codigo} ya existe"
        )


class DatabaseConnectionException(HTTPException):
    """Excepción para errores de conexión a la base de datos."""
    
    def __init__(self, detail: str = "Error de conexión con la base de datos"):
        super().__init__(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=detail
        )


class ValidationException(HTTPException):
    """Excepción para errores de validación de negocio."""
    
    def __init__(self, detail: str):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=detail
        )
