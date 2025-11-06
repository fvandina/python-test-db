"""
Service (Capa de lógica de negocio) para entregas.
Contiene validaciones y lógica de negocio antes de acceder a datos.
"""

from typing import Optional
from sqlalchemy.orm import Session
from src.modules.entrega.model import EntregaPedidoLinea
from src.modules.entrega.schema import (
    EntregaCreate,
    EntregaUpdate,
    EntregaListResponse,
    EntregaResponse
)
from src.modules.entrega.repository import entrega_repository
from src.core.exceptions import (
    EntregaNotFoundException,
    EntregaAlreadyExistsException,
    ValidationException
)


class EntregaService:
    """Servicio con lógica de negocio para entregas."""
    
    def __init__(self):
        self.repository = entrega_repository
    
    def crear_entrega(self, db: Session, entrega: EntregaCreate) -> EntregaResponse:
        """
        Crea una nueva entrega con validaciones de negocio.
        
        Args:
            db: Sesión de base de datos
            entrega: Datos de la entrega
            
        Returns:
            EntregaResponse: Entrega creada
            
        Raises:
            EntregaAlreadyExistsException: Si ya existe una entrega con ese carrito
            ValidationException: Si falla alguna validación de negocio
        """
        # Validar que no exista una entrega con el mismo carrito
        entrega_existente = self.repository.get_by_carrito(db, entrega.epl_cartid)
        if entrega_existente:
            raise EntregaAlreadyExistsException(entrega_existente.epl_codigo)
        
        # Validar estado
        estados_validos = ["PENDIENTE", "PROCESANDO", "ENVIADO", "ENTREGADO", "CANCELADO"]
        if entrega.epl_estado not in estados_validos:
            raise ValidationException(
                f"Estado inválido. Debe ser uno de: {', '.join(estados_validos)}"
            )
        
        # Crear la entrega
        db_entrega = self.repository.create(db, entrega)
        
        return EntregaResponse.model_validate(db_entrega)
    
    def obtener_entrega(self, db: Session, codigo: int) -> EntregaResponse:
        """
        Obtiene una entrega por su código.
        
        Args:
            db: Sesión de base de datos
            codigo: Código de la entrega
            
        Returns:
            EntregaResponse: Datos de la entrega
            
        Raises:
            EntregaNotFoundException: Si no existe la entrega
        """
        db_entrega = self.repository.get_by_id(db, codigo)
        
        if not db_entrega:
            raise EntregaNotFoundException(codigo)
        
        return EntregaResponse.model_validate(db_entrega)
    
    def listar_entregas(
        self,
        db: Session,
        page: int = 1,
        page_size: int = 50,
        estado: Optional[str] = None
    ) -> EntregaListResponse:
        """
        Lista entregas con paginación.
        
        Args:
            db: Sesión de base de datos
            page: Número de página (inicia en 1)
            page_size: Tamaño de página
            estado: Filtro opcional por estado
            
        Returns:
            EntregaListResponse: Lista paginada de entregas
        """
        # Validar página y tamaño
        if page < 1:
            raise ValidationException("El número de página debe ser mayor a 0")
        
        if page_size < 1 or page_size > 100:
            raise ValidationException("El tamaño de página debe estar entre 1 y 100")
        
        # Calcular offset
        skip = (page - 1) * page_size
        
        # Obtener datos
        entregas = self.repository.get_all(db, skip=skip, limit=page_size, estado=estado)
        total = self.repository.count(db, estado=estado)
        
        # Convertir a esquemas de respuesta
        items = [EntregaResponse.model_validate(e) for e in entregas]
        
        return EntregaListResponse(
            total=total,
            page=page,
            page_size=page_size,
            items=items
        )
    
    def actualizar_entrega(
        self,
        db: Session,
        codigo: int,
        entrega_update: EntregaUpdate
    ) -> EntregaResponse:
        """
        Actualiza una entrega existente.
        
        Args:
            db: Sesión de base de datos
            codigo: Código de la entrega
            entrega_update: Datos a actualizar
            
        Returns:
            EntregaResponse: Entrega actualizada
            
        Raises:
            EntregaNotFoundException: Si no existe la entrega
        """
        # Validar estado si se está actualizando
        if entrega_update.epl_estado:
            estados_validos = ["PENDIENTE", "PROCESANDO", "ENVIADO", "ENTREGADO", "CANCELADO"]
            if entrega_update.epl_estado not in estados_validos:
                raise ValidationException(
                    f"Estado inválido. Debe ser uno de: {', '.join(estados_validos)}"
                )
        
        db_entrega = self.repository.update(db, codigo, entrega_update)
        
        if not db_entrega:
            raise EntregaNotFoundException(codigo)
        
        return EntregaResponse.model_validate(db_entrega)
    
    def eliminar_entrega(self, db: Session, codigo: int) -> None:
        """
        Elimina una entrega.
        
        Args:
            db: Sesión de base de datos
            codigo: Código de la entrega
            
        Raises:
            EntregaNotFoundException: Si no existe la entrega
        """
        eliminado = self.repository.delete(db, codigo)
        
        if not eliminado:
            raise EntregaNotFoundException(codigo)
    
    def cambiar_estado_entrega(
        self,
        db: Session,
        codigo: int,
        nuevo_estado: str
    ) -> EntregaResponse:
        """
        Cambia el estado de una entrega con validaciones de transición.
        
        Args:
            db: Sesión de base de datos
            codigo: Código de la entrega
            nuevo_estado: Nuevo estado
            
        Returns:
            EntregaResponse: Entrega con estado actualizado
            
        Raises:
            EntregaNotFoundException: Si no existe la entrega
            ValidationException: Si la transición de estado no es válida
        """
        # Obtener entrega actual
        db_entrega = self.repository.get_by_id(db, codigo)
        if not db_entrega:
            raise EntregaNotFoundException(codigo)
        
        estado_actual = db_entrega.epl_estado
        
        # Validar transiciones de estado
        transiciones_validas = {
            "PENDIENTE": ["PROCESANDO", "CANCELADO"],
            "PROCESANDO": ["ENVIADO", "CANCELADO"],
            "ENVIADO": ["ENTREGADO"],
            "ENTREGADO": [],  # Estado final
            "CANCELADO": []   # Estado final
        }
        
        if nuevo_estado not in transiciones_validas.get(estado_actual, []):
            raise ValidationException(
                f"No se puede cambiar de {estado_actual} a {nuevo_estado}"
            )
        
        # Cambiar estado
        db_entrega = self.repository.cambiar_estado(db, codigo, nuevo_estado)
        
        return EntregaResponse.model_validate(db_entrega)
    
    def obtener_entregas_por_pedido(
        self,
        db: Session,
        codigo_pedido: int
    ) -> list[EntregaResponse]:
        """
        Obtiene todas las entregas de un pedido.
        
        Args:
            db: Sesión de base de datos
            codigo_pedido: Código del pedido
            
        Returns:
            Lista de entregas del pedido
        """
        entregas = self.repository.get_by_pedido(db, codigo_pedido)
        return [EntregaResponse.model_validate(e) for e in entregas]


# Instancia global del servicio
entrega_service = EntregaService()
