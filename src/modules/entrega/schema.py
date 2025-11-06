"""
Esquemas Pydantic para validación de entrada/salida de entregas.
"""

from datetime import datetime
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


class EntregaBase(BaseModel):
    """Esquema base con campos comunes."""
    
    pe_codped: int = Field(..., description="Código de pedido", ge=0)
    epl_cartid: str = Field(..., max_length=256, description="ID del carrito de compras")
    
    # Persona que retira
    epl_nmprrt: str = Field(..., max_length=60, description="Nombres de quien retira")
    epl_apprrt: str = Field(..., max_length=60, description="Apellidos de quien retira")
    
    # Dirección
    epl_compan: str = Field(default="", max_length=256, description="Compañía")
    epl_direc1: str = Field(..., max_length=256, description="Dirección línea 1")
    epl_direc2: str = Field(default="", max_length=256, description="Dirección línea 2")
    epl_ciuden: str = Field(..., max_length=256, description="Ciudad")
    epl_proven: str = Field(..., max_length=256, description="Provincia/Estado")
    epl_codpos: str = Field(..., max_length=60, description="Código postal")
    epl_cdpais: str = Field(..., max_length=10, description="Código de país")
    
    # Contacto
    epl_telefc: str = Field(..., max_length=20, description="Teléfono")
    epl_mail: EmailStr = Field(..., description="Correo electrónico")
    
    # Documento
    epl_tipdoc: str = Field(..., max_length=10, description="Tipo de documento")
    epl_iddoc: str = Field(..., max_length=20, description="Número de documento")
    epl_nomcom: str = Field(default="", max_length=256, description="Nombre comercial")
    
    # Estado
    epl_estado: str = Field(..., max_length=10, description="Estado de la entrega")
    
    @field_validator("epl_telefc")
    @classmethod
    def validar_telefono(cls, v: str) -> str:
        """Valida que el teléfono solo contenga números, espacios, + y -"""
        if not all(c.isdigit() or c in " +-" for c in v):
            raise ValueError("Teléfono debe contener solo números y los caracteres: + - espacio")
        return v
    
    @field_validator("epl_codpos")
    @classmethod
    def validar_codigo_postal(cls, v: str) -> str:
        """Valida y normaliza el código postal."""
        return v.strip().upper()


class EntregaCreate(EntregaBase):
    """Esquema para crear una nueva entrega."""
    
    epl_usrreg: str = Field(..., max_length=120, description="Usuario que registra")
    
    class Config:
        json_schema_extra = {
            "example": {
                "pe_codped": 12345,
                "epl_cartid": "CART-2024-001",
                "epl_nmprrt": "Juan",
                "epl_apprrt": "Pérez",
                "epl_compan": "Acme Corp",
                "epl_direc1": "Av. Principal 123",
                "epl_direc2": "Piso 2, Oficina 201",
                "epl_ciuden": "Quito",
                "epl_proven": "Pichincha",
                "epl_codpos": "170150",
                "epl_cdpais": "EC",
                "epl_telefc": "+593991234567",
                "epl_mail": "juan.perez@example.com",
                "epl_tipdoc": "CED",
                "epl_iddoc": "1712345678",
                "epl_nomcom": "JP Trading",
                "epl_estado": "PENDIENTE",
                "epl_usrreg": "admin"
            }
        }


class EntregaUpdate(BaseModel):
    """Esquema para actualizar una entrega existente."""
    
    # Todos los campos son opcionales en un update
    pe_codped: Optional[int] = Field(None, ge=0)
    epl_cartid: Optional[str] = Field(None, max_length=256)
    epl_nmprrt: Optional[str] = Field(None, max_length=60)
    epl_apprrt: Optional[str] = Field(None, max_length=60)
    epl_compan: Optional[str] = Field(None, max_length=256)
    epl_direc1: Optional[str] = Field(None, max_length=256)
    epl_direc2: Optional[str] = Field(None, max_length=256)
    epl_ciuden: Optional[str] = Field(None, max_length=256)
    epl_proven: Optional[str] = Field(None, max_length=256)
    epl_codpos: Optional[str] = Field(None, max_length=60)
    epl_cdpais: Optional[str] = Field(None, max_length=10)
    epl_telefc: Optional[str] = Field(None, max_length=20)
    epl_mail: Optional[EmailStr] = None
    epl_tipdoc: Optional[str] = Field(None, max_length=10)
    epl_iddoc: Optional[str] = Field(None, max_length=20)
    epl_nomcom: Optional[str] = Field(None, max_length=256)
    epl_estado: Optional[str] = Field(None, max_length=10)


class EntregaResponse(EntregaBase):
    """Esquema de respuesta con todos los campos."""
    
    epl_codigo: int = Field(..., description="Código único de la entrega")
    epl_usrreg: str = Field(..., description="Usuario que registró")
    epl_fechrg: datetime = Field(..., description="Fecha y hora de registro")
    
    class Config:
        from_attributes = True  # Permite crear desde modelos SQLAlchemy


class EntregaListResponse(BaseModel):
    """Esquema para listado paginado de entregas."""
    
    total: int = Field(..., description="Total de registros")
    page: int = Field(..., description="Página actual")
    page_size: int = Field(..., description="Tamaño de página")
    items: list[EntregaResponse] = Field(..., description="Lista de entregas")
