# Scripts de Base de Datos

Organización y uso de scripts SQL para gestión de la base de datos MariaDB.

## 📁 Estructura

```
scripts/db/
├── schema/           # DDL: Crear/modificar estructura
│   └── 001_create_entrgpdl.sql
├── seeds/            # DML: Datos iniciales
│   ├── dev/          # Datos para desarrollo (10 registros)
│   │   └── 001_entregas_sample.sql
│   └── test/         # Datos para testing (3 registros)
│       └── 001_entregas_test.sql
└── README.md         # Este archivo
```

---

## 🎯 Tipos de Scripts

### 1. **Schema** (`schema/`)
Scripts para crear/modificar la estructura de la base de datos.

**Convención de nombres:** `XXX_descripcion.sql`
- `001_` = Primera versión
- `002_` = Segunda versión (cambios posteriores)

**Contenido:**
- CREATE DATABASE
- CREATE TABLE
- ALTER TABLE
- CREATE INDEX
- DROP (con precaución)

**Ejemplo:**
```sql
-- 001_create_entrgpdl.sql
CREATE TABLE entrgpdl (
    epl_codigo INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    ...
);
```

### 2. **Seeds** (`seeds/`)
Scripts para insertar datos iniciales según el ambiente.

**Organización:**
- `dev/` - Datos abundantes para desarrollo local
- `test/` - Datos mínimos para pruebas automatizadas
- `prod/` - Solo datos maestros críticos (NO eliminar datos)

**Contenido:**
- INSERT INTO
- UPDATE (raramente)
- TRUNCATE (solo dev/test)

---

## 🚀 Uso

### Opción 1: Script Python Automatizado (Recomendado)

```powershell
# Inicializar BD para desarrollo
python scripts/setup/init_db.py --env dev

# Inicializar para testing
python scripts/setup/init_db.py --env test

# Reiniciar BD (elimina datos existentes)
python scripts/setup/init_db.py --env dev --reset
```

**Ventajas:**
- ✅ Ejecuta schema + seeds automáticamente
- ✅ Manejo de errores
- ✅ Feedback visual del progreso
- ✅ Validación de ambiente

### Opción 2: Ejecución Manual con MariaDB CLI

```powershell
# 1. Crear schema
mysql -u root -p < scripts/db/schema/001_create_entrgpdl.sql

# 2. Insertar datos de dev
mysql -u root -p < scripts/db/seeds/dev/001_entregas_sample.sql
```

### Opción 3: Desde MySQL Workbench / DBeaver

1. Abrir el archivo SQL
2. Conectar a la base de datos
3. Ejecutar script completo

---

## 📋 Orden de Ejecución

**SIEMPRE ejecutar en este orden:**

1. **Schema** → Crear estructura de BD
   ```
   scripts/db/schema/001_create_entrgpdl.sql
   scripts/db/schema/002_... (si existe)
   ```

2. **Seeds** → Insertar datos iniciales
   ```
   scripts/db/seeds/dev/001_entregas_sample.sql
   ```

⚠️ **NUNCA** ejecutar seeds antes que schema (fallará).

---

## 🌍 Por Ambiente

### Desarrollo (DEV)
```powershell
python scripts/setup/init_db.py --env dev
```

**Resultado:**
- ✅ Tabla `entrgpdl` creada
- ✅ 10 entregas de ejemplo insertadas
- ✅ Todos los estados representados

**Uso:** Desarrollo local, pruebas manuales, demos

### Testing (TEST)
```powershell
python scripts/setup/init_db.py --env test
```

**Resultado:**
- ✅ Tabla `entrgpdl` creada
- ✅ 3 entregas mínimas insertadas
- ✅ Datos predecibles para assertions

**Uso:** Tests automatizados con pytest

### Producción (PROD)
```powershell
# Solo ejecutar schema en producción
mysql -u prod_user -p < scripts/db/schema/001_create_entrgpdl.sql
```

**⚠️ ADVERTENCIA:**
- ❌ NO ejecutar `TRUNCATE` en producción
- ❌ NO ejecutar seeds con `DROP TABLE`
- ✅ Revisar scripts manualmente
- ✅ Hacer backup antes de ejecutar

---

## ✏️ Crear Nuevos Scripts

### Nuevo Schema

```powershell
# Crear archivo con siguiente número
New-Item scripts/db/schema/002_add_column_estado_detalle.sql
```

```sql
-- 002_add_column_estado_detalle.sql
USE pedidos_db;

ALTER TABLE entrgpdl 
ADD COLUMN epl_estado_detalle VARCHAR(255) AFTER epl_estado;
```

### Nuevos Seeds

```powershell
# Para dev
New-Item scripts/db/seeds/dev/002_more_entregas.sql
```

```sql
-- 002_more_entregas.sql
USE pedidos_db;

INSERT INTO entrgpdl (...) VALUES (...);
```

---

## 🔧 Comandos Útiles

### Verificar estado de la BD

```sql
-- Ver estructura de tabla
DESCRIBE entrgpdl;

-- Contar registros
SELECT COUNT(*) FROM entrgpdl;

-- Ver distribución por estado
SELECT epl_estado, COUNT(*) 
FROM entrgpdl 
GROUP BY epl_estado;

-- Ver últimas entregas
SELECT epl_codigo, epl_cartid, epl_estado, epl_fechrg 
FROM entrgpdl 
ORDER BY epl_fechrg DESC 
LIMIT 10;
```

### Limpiar datos (solo dev/test)

```sql
-- Vaciar tabla (mantiene estructura)
TRUNCATE TABLE entrgpdl;

-- Eliminar tabla completa
DROP TABLE IF EXISTS entrgpdl;
```

### Backup antes de cambios

```powershell
# Backup de datos
mysqldump -u root -p pedidos_db entrgpdl > backup_entrgpdl.sql

# Restaurar backup
mysql -u root -p pedidos_db < backup_entrgpdl.sql
```

---

## 🐛 Troubleshooting

### Error: "Table already exists"

**Causa:** Ya ejecutaste el schema antes.

**Solución:**
```powershell
# Opción 1: Reiniciar BD
python scripts/setup/init_db.py --env dev --reset

# Opción 2: Eliminar tabla manualmente
mysql -u root -p -e "DROP TABLE IF EXISTS pedidos_db.entrgpdl"
```

### Error: "Access denied"

**Causa:** Credenciales incorrectas en `.env.local`.

**Solución:**
1. Verificar usuario/password en `.env.local`
2. Verificar permisos del usuario MariaDB:
   ```sql
   SHOW GRANTS FOR 'tu_usuario'@'localhost';
   ```

### Error: "Unknown database 'pedidos_db'"

**Causa:** La base de datos no existe.

**Solución:**
```sql
CREATE DATABASE pedidos_db 
CHARACTER SET utf8mb4 
COLLATE utf8mb4_unicode_ci;
```

### Los scripts no se ejecutan en orden

**Causa:** Nombres de archivos sin prefijo numérico.

**Solución:** Renombrar con formato `001_`, `002_`, etc.

---

## 📚 Recursos

- [MariaDB Documentation](https://mariadb.com/kb/en/documentation/)
- [PyMySQL Documentation](https://pymysql.readthedocs.io/)
- [SQL Style Guide](https://www.sqlstyle.guide/)

---

## 🔒 Seguridad

### ⚠️ NUNCA commits en Git:
- ❌ Archivos `.env` con credenciales reales
- ❌ Backups de BD con datos sensibles
- ❌ Scripts con passwords hardcodeados

### ✅ SÍ commits en Git:
- ✅ Scripts SQL sin credenciales
- ✅ Archivo `.env.example` (template)
- ✅ Seeds con datos ficticios

---

## 📝 Mejores Prácticas

1. **Numeración secuencial:** `001_`, `002_`, `003_`
2. **Nombres descriptivos:** `create_entrgpdl`, no `tabla1`
3. **Comentarios claros:** Explicar QUÉ y POR QUÉ
4. **Idempotencia:** Scripts que pueden ejecutarse múltiples veces
5. **Rollback plan:** Saber cómo revertir cambios
6. **Testing:** Probar en dev antes de prod
7. **Backup:** Siempre antes de cambios en prod

---

## 🤝 Contribuir

Para agregar nuevos scripts:

1. Crear archivo con numeración siguiente
2. Seguir convenciones de nombres
3. Agregar comentarios explicativos
4. Probar en ambiente dev
5. Documentar en este README si es necesario
