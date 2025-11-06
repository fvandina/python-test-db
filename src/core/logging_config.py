"""
Configuración centralizada de logging.
Proporciona logging estructurado con diferentes niveles según el ambiente.
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from pythonjsonlogger import jsonlogger
import coloredlogs
from src.core.config import settings


class RequestIdFilter(logging.Filter):
    """Filtro para agregar request_id a los logs."""
    
    def filter(self, record):
        if not hasattr(record, 'request_id'):
            record.request_id = 'N/A'
        return True


def setup_logging(
    log_level: Optional[str] = None,
    log_file: Optional[str] = None
) -> logging.Logger:
    """
    Configura el sistema de logging.
    
    Args:
        log_level: Nivel de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Ruta del archivo de logs (opcional)
    
    Returns:
        Logger configurado
    """
    level = log_level or settings.LOG_LEVEL
    logger = logging.getLogger("app")
    logger.setLevel(level)
    
    # Limpiar handlers existentes
    logger.handlers.clear()
    
    # Agregar filtro de request_id
    logger.addFilter(RequestIdFilter())
    
    # Configurar según ambiente
    if settings.ENVIRONMENT == "prod":
        _setup_production_logging(logger, level, log_file)
    else:
        _setup_development_logging(logger, level)
    
    return logger


def _setup_development_logging(logger: logging.Logger, level: str):
    """Configura logging para desarrollo con colores."""
    
    # Handler para consola con colores
    console_handler = logging.StreamHandler(sys.stdout)
    
    # Formato simple para desarrollo
    fmt = '%(asctime)s | %(levelname)-8s | %(name)s:%(lineno)d | %(message)s'
    
    # Aplicar colores con coloredlogs
    coloredlogs.install(
        level=level,
        logger=logger,
        fmt=fmt,
        level_styles={
            'debug': {'color': 'cyan'},
            'info': {'color': 'green'},
            'warning': {'color': 'yellow', 'bold': True},
            'error': {'color': 'red', 'bold': True},
            'critical': {'color': 'red', 'bold': True, 'background': 'white'}
        },
        field_styles={
            'asctime': {'color': 'white'},
            'levelname': {'color': 'white', 'bold': True},
            'name': {'color': 'blue'}
        }
    )


def _setup_production_logging(
    logger: logging.Logger, 
    level: str, 
    log_file: Optional[str]
):
    """Configura logging para producción en formato JSON."""
    
    # Handler para consola (JSON)
    console_handler = logging.StreamHandler(sys.stdout)
    json_formatter = jsonlogger.JsonFormatter(
        '%(asctime)s %(name)s %(levelname)s %(message)s %(request_id)s',
        rename_fields={
            'asctime': 'timestamp',
            'levelname': 'level',
            'name': 'logger'
        }
    )
    console_handler.setFormatter(json_formatter)
    console_handler.setLevel(level)
    logger.addHandler(console_handler)
    
    # Handler para archivo (si se especifica)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_path, encoding='utf-8')
        file_handler.setFormatter(json_formatter)
        file_handler.setLevel(level)
        logger.addHandler(file_handler)


def get_logger(name: str) -> logging.Logger:
    """
    Obtiene un logger con el nombre especificado.
    
    Args:
        name: Nombre del logger (generalmente __name__)
    
    Returns:
        Logger configurado
    
    Ejemplo:
        logger = get_logger(__name__)
        logger.info("Mensaje de log")
    """
    return logging.getLogger(f"app.{name}")


# Logger principal de la aplicación
app_logger = setup_logging()


# Contexto para agregar información adicional a los logs
class LogContext:
    """
    Context manager para agregar información adicional a los logs.
    
    Uso:
        with LogContext(request_id="12345"):
            logger.info("Procesando request")
    """
    
    def __init__(self, **kwargs):
        self.context = kwargs
        self.old_factory = None
    
    def __enter__(self):
        self.old_factory = logging.getLogRecordFactory()
        
        def record_factory(*args, **kwargs):
            record = self.old_factory(*args, **kwargs)
            for key, value in self.context.items():
                setattr(record, key, value)
            return record
        
        logging.setLogRecordFactory(record_factory)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        logging.setLogRecordFactory(self.old_factory)
