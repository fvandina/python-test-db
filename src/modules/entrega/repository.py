"""
Repository (Capa de acceso a datos) para entregas.
Contiene todas las operaciones CRUD sobre la base de datos.
"""

from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import func
from src.modules.entrega.model import EntregaPedidoLinea
from src.modules.entrega.schema import EntregaCreate, EntregaUpdate


class EntregaRepository:
    """Repositorio para operaciones CRUD de entregas."""
    
    def create(self, db: Session, entrega: EntregaCreate) -> EntregaPedidoLinea:
        """
        Crea una nueva entrega en la base de datos.
        
        Args:
            db: Sesión de base de datos
            entrega: Datos de la entrega a crear
            
        Returns:
            EntregaPedidoLinea: Entrega creada con su código asignado
        """
        # Generar el próximo código secuencial
        max_codigo = db.query(func.max(EntregaPedidoLinea.epl_codigo)).scalar() or 0
        nuevo_codigo = max_codigo + 1
        
        db_entrega = EntregaPedidoLinea(
            epl_codigo=nuevo_codigo,
            **entrega.model_dump()
        )
        
        db.add(db_entrega)
        db.commit()
        db.refresh(db_entrega)
        
        return db_entrega
    
    def get_by_id(self, db: Session, codigo: int) -> Optional[EntregaPedidoLinea]:
        """
        Obtiene una entrega por su código.
        
        Args:
            db: Sesión de base de datos
            codigo: Código de la entrega
            
        Returns:
            EntregaPedidoLinea o None si no existe
        """
        return db.query(EntregaPedidoLinea).filter(
            EntregaPedidoLinea.epl_codigo == codigo
        ).first()
    
    def get_all(
        self, 
        db: Session, 
        skip: int = 0, 
        limit: int = 100,
        estado: Optional[str] = None
    ) -> list[EntregaPedidoLinea]:
        """
        Obtiene un listado de entregas con paginación.
        
        Args:
            db: Sesión de base de datos
            skip: Número de registros a saltar
            limit: Número máximo de registros a retornar
            estado: Filtro opcional por estado
            
        Returns:
            Lista de entregas
        """
        query = db.query(EntregaPedidoLinea)
        
        if estado:
            query = query.filter(EntregaPedidoLinea.epl_estado == estado)
        
        return query.offset(skip).limit(limit).all()
    
    def count(self, db: Session, estado: Optional[str] = None) -> int:
        """
        Cuenta el total de entregas.
        
        Args:
            db: Sesión de base de datos
            estado: Filtro opcional por estado
            
        Returns:
            Número total de entregas
        """
        query = db.query(func.count(EntregaPedidoLinea.epl_codigo))
        
        if estado:
            query = query.filter(EntregaPedidoLinea.epl_estado == estado)
        
        return query.scalar()
    
    def get_by_pedido(self, db: Session, codigo_pedido: int) -> list[EntregaPedidoLinea]:
        """
        Obtiene todas las entregas de un pedido específico.
        
        Args:
            db: Sesión de base de datos
            codigo_pedido: Código del pedido
            
        Returns:
            Lista de entregas del pedido
        """
        return db.query(EntregaPedidoLinea).filter(
            EntregaPedidoLinea.pe_codped == codigo_pedido
        ).all()
    
    def get_by_carrito(self, db: Session, carrito_id: str) -> Optional[EntregaPedidoLinea]:
        """
        Obtiene una entrega por su ID de carrito.
        
        Args:
            db: Sesión de base de datos
            carrito_id: ID del carrito de compras
            
        Returns:
            EntregaPedidoLinea o None si no existe
        """
        return db.query(EntregaPedidoLinea).filter(
            EntregaPedidoLinea.epl_cartid == carrito_id
        ).first()
    
    def update(
        self, 
        db: Session, 
        codigo: int, 
        entrega_update: EntregaUpdate
    ) -> Optional[EntregaPedidoLinea]:
        """
        Actualiza una entrega existente.
        
        Args:
            db: Sesión de base de datos
            codigo: Código de la entrega a actualizar
            entrega_update: Datos a actualizar
            
        Returns:
            EntregaPedidoLinea actualizada o None si no existe
        """
        db_entrega = self.get_by_id(db, codigo)
        
        if not db_entrega:
            return None
        
        # Actualizar solo los campos que no son None
        update_data = entrega_update.model_dump(exclude_unset=True)
        
        for field, value in update_data.items():
            setattr(db_entrega, field, value)
        
        db.commit()
        db.refresh(db_entrega)
        
        return db_entrega
    
    def delete(self, db: Session, codigo: int) -> bool:
        """
        Elimina una entrega.
        
        Args:
            db: Sesión de base de datos
            codigo: Código de la entrega a eliminar
            
        Returns:
            True si se eliminó, False si no existía
        """
        db_entrega = self.get_by_id(db, codigo)
        
        if not db_entrega:
            return False
        
        db.delete(db_entrega)
        db.commit()
        
        return True
    
    def cambiar_estado(
        self, 
        db: Session, 
        codigo: int, 
        nuevo_estado: str
    ) -> Optional[EntregaPedidoLinea]:
        """
        Cambia el estado de una entrega.
        
        Args:
            db: Sesión de base de datos
            codigo: Código de la entrega
            nuevo_estado: Nuevo estado a asignar
            
        Returns:
            EntregaPedidoLinea actualizada o None si no existe
        """
        db_entrega = self.get_by_id(db, codigo)
        
        if not db_entrega:
            return None
        
        db_entrega.epl_estado = nuevo_estado
        db.commit()
        db.refresh(db_entrega)
        
        return db_entrega


# Instancia global del repositorio
entrega_repository = EntregaRepository()
