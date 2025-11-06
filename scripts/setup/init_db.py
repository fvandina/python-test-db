"""
Script para inicializar la base de datos.
Ejecuta los scripts SQL de schema y seeds según el ambiente.
"""

import sys
import os
from pathlib import Path
import pymysql
from dotenv import load_dotenv

# Agregar el directorio raíz al path
root_dir = Path(__file__).parent.parent.parent
sys.path.insert(0, str(root_dir))

# Cargar variables de entorno
load_dotenv(root_dir / ".env.local")


def get_db_connection():
    """Crea conexión a MariaDB."""
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        charset='utf8mb4'
    )


def execute_sql_file(cursor, sql_file: Path):
    """Ejecuta un archivo SQL."""
    print(f"📄 Ejecutando: {sql_file.name}")
    
    with open(sql_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()
    
    # Dividir por statements (separados por ;)
    statements = [s.strip() for s in sql_content.split(';') if s.strip()]
    
    for statement in statements:
        # Ignorar comentarios
        if statement.startswith('--') or not statement:
            continue
        
        try:
            cursor.execute(statement)
            
            # Si es un SELECT, mostrar resultados
            if statement.strip().upper().startswith('SELECT'):
                results = cursor.fetchall()
                if results:
                    print(f"   ✓ {results[0]}")
        except Exception as e:
            print(f"   ❌ Error: {e}")
            print(f"   Statement: {statement[:100]}...")
            raise


def init_database(environment='dev'):
    """
    Inicializa la base de datos.
    
    Args:
        environment: 'dev', 'test', o 'prod'
    """
    print(f"\n🚀 Inicializando base de datos (ambiente: {environment})\n")
    
    scripts_dir = root_dir / "scripts" / "db"
    
    try:
        # Conectar a MariaDB
        print("🔌 Conectando a MariaDB...")
        conn = get_db_connection()
        cursor = conn.cursor()
        print("   ✓ Conectado\n")
        
        # 1. Ejecutar schemas
        print("📦 PASO 1: Creando schema")
        print("-" * 50)
        schema_dir = scripts_dir / "schema"
        
        for sql_file in sorted(schema_dir.glob("*.sql")):
            execute_sql_file(cursor, sql_file)
            conn.commit()
        
        print()
        
        # 2. Ejecutar seeds si corresponde
        if environment in ['dev', 'test']:
            print(f"🌱 PASO 2: Insertando datos de {environment}")
            print("-" * 50)
            seeds_dir = scripts_dir / "seeds" / environment
            
            for sql_file in sorted(seeds_dir.glob("*.sql")):
                execute_sql_file(cursor, sql_file)
                conn.commit()
            
            print()
        
        # 3. Resumen final
        print("📊 RESUMEN FINAL")
        print("-" * 50)
        cursor.execute("USE pedidos_db")
        cursor.execute("SELECT COUNT(*) as total FROM entrgpdl")
        total = cursor.fetchone()[0]
        print(f"   ✓ Total de entregas: {total}")
        
        cursor.execute("""
            SELECT epl_estado, COUNT(*) as cantidad 
            FROM entrgpdl 
            GROUP BY epl_estado
        """)
        print("\n   Distribución por estado:")
        for estado, cantidad in cursor.fetchall():
            print(f"      - {estado}: {cantidad}")
        
        cursor.close()
        conn.close()
        
        print(f"\n✅ Base de datos inicializada exitosamente\n")
        
    except Exception as e:
        print(f"\n❌ Error al inicializar base de datos: {e}\n")
        sys.exit(1)


def reset_database(environment='dev'):
    """Reinicia la base de datos (elimina y recrea)."""
    print(f"\n⚠️  ADVERTENCIA: Esto eliminará todos los datos\n")
    confirm = input("¿Continuar? (escriba 'SI' para confirmar): ")
    
    if confirm.strip().upper() != 'SI':
        print("❌ Operación cancelada")
        return
    
    init_database(environment)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Inicializar base de datos")
    parser.add_argument(
        '--env',
        choices=['dev', 'test', 'prod'],
        default='dev',
        help='Ambiente (dev, test, prod)'
    )
    parser.add_argument(
        '--reset',
        action='store_true',
        help='Reiniciar base de datos (elimina datos existentes)'
    )
    
    args = parser.parse_args()
    
    if args.reset:
        reset_database(args.env)
    else:
        init_database(args.env)
