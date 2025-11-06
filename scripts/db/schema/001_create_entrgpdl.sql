-- ============================================
-- Script: 001_create_entrgpdl.sql
-- Descripción: Crea la tabla de entregas de pedidos en línea
-- Base de datos: MariaDB 10.11
-- ============================================

-- Crear base de datos si no existe
CREATE DATABASE IF NOT EXISTS pedidos_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE pedidos_db;

-- Eliminar tabla si existe (cuidado en producción)
DROP TABLE IF EXISTS entrgpdl;

-- Crear tabla de entregas
CREATE TABLE entrgpdl (
    -- Primary Key
    epl_codigo INT UNSIGNED NOT NULL AUTO_INCREMENT,
    
    -- Información del pedido
    pe_codped INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'Código del pedido',
    epl_cartid VARCHAR(256) NOT NULL DEFAULT '' COMMENT 'ID del carrito de compras',
    
    -- Persona que retira
    epl_nmprrt VARCHAR(60) NOT NULL DEFAULT '' COMMENT 'Nombres de quien retira',
    epl_apprrt VARCHAR(60) NOT NULL DEFAULT '' COMMENT 'Apellidos de quien retira',
    
    -- Dirección de entrega
    epl_compan VARCHAR(256) NOT NULL DEFAULT '' COMMENT 'Compañía',
    epl_direc1 VARCHAR(256) NOT NULL DEFAULT '' COMMENT 'Dirección línea 1',
    epl_direc2 VARCHAR(256) NOT NULL DEFAULT '' COMMENT 'Dirección línea 2',
    epl_ciuden VARCHAR(256) NOT NULL DEFAULT '' COMMENT 'Ciudad',
    epl_proven VARCHAR(256) NOT NULL DEFAULT '' COMMENT 'Provincia/Estado',
    epl_codpos VARCHAR(60) NOT NULL DEFAULT '' COMMENT 'Código postal',
    epl_cdpais VARCHAR(10) NOT NULL DEFAULT '' COMMENT 'Código de país',
    
    -- Contacto
    epl_telefc VARCHAR(20) NOT NULL DEFAULT '' COMMENT 'Teléfono de contacto',
    epl_mail VARCHAR(120) NOT NULL DEFAULT '' COMMENT 'Correo electrónico',
    
    -- Documento de identificación
    epl_tipdoc VARCHAR(10) NOT NULL DEFAULT '' COMMENT 'Tipo de documento',
    epl_iddoc VARCHAR(20) NOT NULL DEFAULT '' COMMENT 'Número de documento',
    epl_nomcom VARCHAR(256) NOT NULL DEFAULT '' COMMENT 'Nombre comercial',
    
    -- Auditoría
    epl_usrreg VARCHAR(120) NOT NULL DEFAULT '' COMMENT 'Usuario que registró',
    epl_fechrg TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT 'Fecha y hora de registro',
    epl_estado VARCHAR(10) NOT NULL DEFAULT 'PENDIENTE' COMMENT 'Estado de la entrega',
    
    -- Constraints
    PRIMARY KEY (epl_codigo),
    UNIQUE KEY uk_entrgpdl_cartid (epl_cartid),
    KEY idx_entrgpdl_pedido (pe_codped),
    KEY idx_entrgpdl_estado (epl_estado),
    KEY idx_entrgpdl_fecha (epl_fechrg)
    
) ENGINE=InnoDB 
  DEFAULT CHARSET=utf8mb4 
  COLLATE=utf8mb4_unicode_ci
  COMMENT='Entregas de pedidos en línea';

-- Verificar creación
SELECT 
    'Tabla creada exitosamente' AS resultado,
    COUNT(*) AS registros
FROM entrgpdl;
