"""
Tests para el repositorio de entregas.
"""

import pytest
from sqlalchemy.orm import Session
from src.modules.entrega.repository import entrega_repository
from src.modules.entrega.schema import EntregaCreate, EntregaUpdate


@pytest.mark.unit
class TestEntregaRepository:
    """Tests para EntregaRepository."""
    
    def test_create_entrega(
        self, 
        db_session: Session, 
        sample_entrega_create: EntregaCreate
    ):
        """Test crear una entrega."""
        entrega = entrega_repository.create(db_session, sample_entrega_create)
        
        assert entrega.epl_codigo == 1
        assert entrega.epl_cartid == sample_entrega_create.epl_cartid
        assert entrega.pe_codped == sample_entrega_create.pe_codped
        assert entrega.epl_estado == "PENDIENTE"
    
    def test_get_by_id_existente(
        self, 
        db_session: Session, 
        sample_entrega_create: EntregaCreate
    ):
        """Test obtener entrega existente por ID."""
        entrega_creada = entrega_repository.create(db_session, sample_entrega_create)
        
        entrega = entrega_repository.get_by_id(db_session, entrega_creada.epl_codigo)
        
        assert entrega is not None
        assert entrega.epl_codigo == entrega_creada.epl_codigo
    
    def test_get_by_id_no_existente(self, db_session: Session):
        """Test obtener entrega que no existe."""
        entrega = entrega_repository.get_by_id(db_session, 999)
        
        assert entrega is None
    
    def test_get_all_vacio(self, db_session: Session):
        """Test listar cuando no hay entregas."""
        entregas = entrega_repository.get_all(db_session)
        
        assert len(entregas) == 0
    
    def test_get_all_con_datos(
        self, 
        db_session: Session, 
        sample_entrega_create: EntregaCreate
    ):
        """Test listar con entregas existentes."""
        entrega_repository.create(db_session, sample_entrega_create)
        
        entregas = entrega_repository.get_all(db_session)
        
        assert len(entregas) == 1
    
    def test_get_all_paginacion(
        self, 
        db_session: Session, 
        sample_entrega_data: dict
    ):
        """Test paginación de listado."""
        # Crear 5 entregas
        for i in range(5):
            data = sample_entrega_data.copy()
            data["epl_cartid"] = f"CART-{i}"
            entrega_repository.create(db_session, EntregaCreate(**data))
        
        # Obtener página 1 con 2 elementos
        entregas = entrega_repository.get_all(db_session, skip=0, limit=2)
        assert len(entregas) == 2
        
        # Obtener página 2
        entregas = entrega_repository.get_all(db_session, skip=2, limit=2)
        assert len(entregas) == 2
    
    def test_get_all_filtro_estado(
        self, 
        db_session: Session, 
        sample_entrega_data: dict
    ):
        """Test filtrar por estado."""
        # Crear entregas con diferentes estados
        data1 = sample_entrega_data.copy()
        data1["epl_cartid"] = "CART-1"
        data1["epl_estado"] = "PENDIENTE"
        entrega_repository.create(db_session, EntregaCreate(**data1))
        
        data2 = sample_entrega_data.copy()
        data2["epl_cartid"] = "CART-2"
        data2["epl_estado"] = "ENVIADO"
        entrega_repository.create(db_session, EntregaCreate(**data2))
        
        # Filtrar por PENDIENTE
        entregas = entrega_repository.get_all(db_session, estado="PENDIENTE")
        assert len(entregas) == 1
        assert entregas[0].epl_estado == "PENDIENTE"
    
    def test_count(self, db_session: Session, sample_entrega_create: EntregaCreate):
        """Test contar entregas."""
        assert entrega_repository.count(db_session) == 0
        
        entrega_repository.create(db_session, sample_entrega_create)
        
        assert entrega_repository.count(db_session) == 1
    
    def test_get_by_pedido(
        self, 
        db_session: Session, 
        sample_entrega_data: dict
    ):
        """Test obtener entregas por código de pedido."""
        # Crear 2 entregas del mismo pedido
        data1 = sample_entrega_data.copy()
        data1["pe_codped"] = 100
        data1["epl_cartid"] = "CART-1"
        entrega_repository.create(db_session, EntregaCreate(**data1))
        
        data2 = sample_entrega_data.copy()
        data2["pe_codped"] = 100
        data2["epl_cartid"] = "CART-2"
        entrega_repository.create(db_session, EntregaCreate(**data2))
        
        # Crear 1 entrega de otro pedido
        data3 = sample_entrega_data.copy()
        data3["pe_codped"] = 200
        data3["epl_cartid"] = "CART-3"
        entrega_repository.create(db_session, EntregaCreate(**data3))
        
        entregas = entrega_repository.get_by_pedido(db_session, 100)
        
        assert len(entregas) == 2
        assert all(e.pe_codped == 100 for e in entregas)
    
    def test_get_by_carrito(
        self, 
        db_session: Session, 
        sample_entrega_create: EntregaCreate
    ):
        """Test obtener entrega por ID de carrito."""
        entrega_creada = entrega_repository.create(db_session, sample_entrega_create)
        
        entrega = entrega_repository.get_by_carrito(
            db_session, 
            sample_entrega_create.epl_cartid
        )
        
        assert entrega is not None
        assert entrega.epl_cartid == sample_entrega_create.epl_cartid
    
    def test_update(
        self, 
        db_session: Session, 
        sample_entrega_create: EntregaCreate
    ):
        """Test actualizar entrega."""
        entrega_creada = entrega_repository.create(db_session, sample_entrega_create)
        
        update_data = EntregaUpdate(
            epl_direc1="Nueva Dirección",
            epl_estado="PROCESANDO"
        )
        
        entrega_actualizada = entrega_repository.update(
            db_session, 
            entrega_creada.epl_codigo, 
            update_data
        )
        
        assert entrega_actualizada is not None
        assert entrega_actualizada.epl_direc1 == "Nueva Dirección"
        assert entrega_actualizada.epl_estado == "PROCESANDO"
    
    def test_update_no_existente(self, db_session: Session):
        """Test actualizar entrega que no existe."""
        update_data = EntregaUpdate(epl_estado="PROCESANDO")
        
        resultado = entrega_repository.update(db_session, 999, update_data)
        
        assert resultado is None
    
    def test_delete(
        self, 
        db_session: Session, 
        sample_entrega_create: EntregaCreate
    ):
        """Test eliminar entrega."""
        entrega_creada = entrega_repository.create(db_session, sample_entrega_create)
        
        eliminado = entrega_repository.delete(db_session, entrega_creada.epl_codigo)
        
        assert eliminado is True
        assert entrega_repository.get_by_id(db_session, entrega_creada.epl_codigo) is None
    
    def test_delete_no_existente(self, db_session: Session):
        """Test eliminar entrega que no existe."""
        eliminado = entrega_repository.delete(db_session, 999)
        
        assert eliminado is False
    
    def test_cambiar_estado(
        self, 
        db_session: Session, 
        sample_entrega_create: EntregaCreate
    ):
        """Test cambiar estado de entrega."""
        entrega_creada = entrega_repository.create(db_session, sample_entrega_create)
        
        entrega_actualizada = entrega_repository.cambiar_estado(
            db_session, 
            entrega_creada.epl_codigo, 
            "PROCESANDO"
        )
        
        assert entrega_actualizada is not None
        assert entrega_actualizada.epl_estado == "PROCESANDO"
