"""
Router (Endpoints API) para entregas.
Define los endpoints HTTP que exponen la funcionalidad.
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from src.core.database import get_db
from src.modules.entrega.schema import (
    EntregaCreate,
    EntregaUpdate,
    EntregaResponse,
    EntregaListResponse
)
from src.modules.entrega.service import entrega_service

router = APIRouter(prefix="/entregas", tags=["Entregas"])


@router.post(
    "",
    response_model=EntregaResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Crear nueva entrega",
    description="Crea una nueva entrega de pedido en línea"
)
def crear_entrega(
    entrega: EntregaCreate,
    db: Session = Depends(get_db)
) -> EntregaResponse:
    """
    Crea una nueva entrega.
    
    - **pe_codped**: Código del pedido asociado
    - **epl_cartid**: ID único del carrito de compras
    - **epl_nmprrt**: Nombres de la persona que retira
    - **epl_apprrt**: Apellidos de la persona que retira
    - **epl_direc1**: Dirección principal de entrega
    - **epl_estado**: Estado inicial (PENDIENTE, PROCESANDO, etc.)
    """
    return entrega_service.crear_entrega(db, entrega)


@router.get(
    "",
    response_model=EntregaListResponse,
    summary="Listar entregas",
    description="Obtiene un listado paginado de entregas"
)
def listar_entregas(
    page: int = Query(1, ge=1, description="Número de página"),
    page_size: int = Query(50, ge=1, le=100, description="Tamaño de página"),
    estado: Optional[str] = Query(None, description="Filtrar por estado"),
    db: Session = Depends(get_db)
) -> EntregaListResponse:
    """
    Lista todas las entregas con paginación.
    
    - **page**: Número de página (inicia en 1)
    - **page_size**: Cantidad de registros por página (máx. 100)
    - **estado**: Filtro opcional por estado (PENDIENTE, PROCESANDO, etc.)
    """
    return entrega_service.listar_entregas(db, page, page_size, estado)


@router.get(
    "/{codigo}",
    response_model=EntregaResponse,
    summary="Obtener entrega por código",
    description="Obtiene los detalles de una entrega específica"
)
def obtener_entrega(
    codigo: int,
    db: Session = Depends(get_db)
) -> EntregaResponse:
    """
    Obtiene una entrega por su código único.
    
    - **codigo**: Código único de la entrega (EPL_CODIGO)
    """
    return entrega_service.obtener_entrega(db, codigo)


@router.put(
    "/{codigo}",
    response_model=EntregaResponse,
    summary="Actualizar entrega",
    description="Actualiza los datos de una entrega existente"
)
def actualizar_entrega(
    codigo: int,
    entrega_update: EntregaUpdate,
    db: Session = Depends(get_db)
) -> EntregaResponse:
    """
    Actualiza una entrega existente.
    
    Solo se actualizan los campos que se envían en el request.
    Los campos no enviados permanecen sin cambios.
    
    - **codigo**: Código de la entrega a actualizar
    """
    return entrega_service.actualizar_entrega(db, codigo, entrega_update)


@router.delete(
    "/{codigo}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Eliminar entrega",
    description="Elimina una entrega del sistema"
)
def eliminar_entrega(
    codigo: int,
    db: Session = Depends(get_db)
) -> None:
    """
    Elimina una entrega.
    
    - **codigo**: Código de la entrega a eliminar
    """
    entrega_service.eliminar_entrega(db, codigo)


@router.patch(
    "/{codigo}/estado",
    response_model=EntregaResponse,
    summary="Cambiar estado de entrega",
    description="Cambia el estado de una entrega con validación de transiciones"
)
def cambiar_estado(
    codigo: int,
    nuevo_estado: str = Query(..., description="Nuevo estado de la entrega"),
    db: Session = Depends(get_db)
) -> EntregaResponse:
    """
    Cambia el estado de una entrega.
    
    Transiciones válidas:
    - PENDIENTE → PROCESANDO, CANCELADO
    - PROCESANDO → ENVIADO, CANCELADO
    - ENVIADO → ENTREGADO
    - ENTREGADO → (estado final)
    - CANCELADO → (estado final)
    
    - **codigo**: Código de la entrega
    - **nuevo_estado**: Estado al que se quiere cambiar
    """
    return entrega_service.cambiar_estado_entrega(db, codigo, nuevo_estado)


@router.get(
    "/pedido/{codigo_pedido}",
    response_model=list[EntregaResponse],
    summary="Obtener entregas por pedido",
    description="Obtiene todas las entregas asociadas a un pedido"
)
def obtener_entregas_por_pedido(
    codigo_pedido: int,
    db: Session = Depends(get_db)
) -> list[EntregaResponse]:
    """
    Obtiene todas las entregas de un pedido específico.
    
    - **codigo_pedido**: Código del pedido (PE_CODPED)
    """
    return entrega_service.obtener_entregas_por_pedido(db, codigo_pedido)
