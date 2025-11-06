"""
Modelo de base de datos para entregas de pedidos en línea.
Mapea a la tabla ENTRGPDL en MariaDB.
"""

from datetime import datetime
from decimal import Decimal
from sqlalchemy import Column, String, Numeric, TIMESTAMP
from src.core.database import Base


class EntregaPedidoLinea(Base):
    """
    Entrega de pedidos en línea.
    
    Mapea a ENTRGPDL en MariaDB.
    Tabla que almacena información de entregas para pedidos realizados en línea.
    """
    
    __tablename__ = "entrgpdl"
    
    # Primary Key
    epl_codigo = Column(
        "EPL_CODIGO",
        Numeric(9, 0),
        primary_key=True,
        comment="Código Entrega Pedido En Línea"
    )
    
    # Información del pedido
    pe_codped = Column(
        "PE_CODPED",
        Numeric(9, 0),
        nullable=False,
        default=0,
        comment="Código Pedido"
    )
    
    epl_cartid = Column(
        "EPL_CARTID",
        String(256),
        nullable=False,
        default="",
        comment="Carrito Compras"
    )
    
    # Persona que retira
    epl_nmprrt = Column(
        "EPL_NMPRRT",
        String(60),
        nullable=False,
        default="",
        comment="Nombres Persona Retira"
    )
    
    epl_apprrt = Column(
        "EPL_APPRRT",
        String(60),
        nullable=False,
        default="",
        comment="Apellidos Persona Retira"
    )
    
    # Dirección de entrega
    epl_compan = Column(
        "EPL_COMPAN",
        String(256),
        nullable=False,
        default="",
        comment="Compañía Entrega"
    )
    
    epl_direc1 = Column(
        "EPL_DIREC1",
        String(256),
        nullable=False,
        default="",
        comment="Dirección Entrega 1"
    )
    
    epl_direc2 = Column(
        "EPL_DIREC2",
        String(256),
        nullable=False,
        default="",
        comment="Dirección Entrega 2"
    )
    
    epl_ciuden = Column(
        "EPL_CIUDEN",
        String(256),
        nullable=False,
        default="",
        comment="Ciudad Entrega"
    )
    
    epl_proven = Column(
        "EPL_PROVEN",
        String(256),
        nullable=False,
        default="",
        comment="Provincia Entrega"
    )
    
    epl_codpos = Column(
        "EPL_CODPOS",
        String(60),
        nullable=False,
        default="",
        comment="Código Postal Entrega"
    )
    
    epl_cdpais = Column(
        "EPL_CDPAIS",
        String(10),
        nullable=False,
        default="",
        comment="Código País Entrega"
    )
    
    # Contacto
    epl_telefc = Column(
        "EPL_TELEFC",
        String(20),
        nullable=False,
        default="",
        comment="Teléfono Contacto Entrega"
    )
    
    epl_mail = Column(
        "EPL_MAIL",
        String(120),
        nullable=False,
        default="",
        comment="Mail Entrega"
    )
    
    # Documento de identificación
    epl_tipdoc = Column(
        "EPL_TIPDOC",
        String(10),
        nullable=False,
        default="",
        comment="Tipo Documento Entrega"
    )
    
    epl_iddoc = Column(
        "EPL_IDDOC",
        String(20),
        nullable=False,
        default="",
        comment="ID Documento Entrega"
    )
    
    epl_nomcom = Column(
        "EPL_NOMCOM",
        String(256),
        nullable=False,
        default="",
        comment="Nombre Comercial Entrega"
    )
    
    # Auditoría
    epl_usrreg = Column(
        "EPL_USRREG",
        String(120),
        nullable=False,
        default="",
        comment="Usuario Registra"
    )
    
    epl_fechrg = Column(
        "EPL_FECHRG",
        TIMESTAMP,
        nullable=False,
        default=datetime.now,
        comment="Fecha Hora Registro"
    )
    
    epl_estado = Column(
        "EPL_ESTADO",
        String(10),
        nullable=False,
        default="",
        comment="Estado Entrega"
    )
    
    def __repr__(self) -> str:
        return (
            f"<EntregaPedidoLinea("
            f"codigo={self.epl_codigo}, "
            f"pedido={self.pe_codped}, "
            f"estado={self.epl_estado})>"
        )
