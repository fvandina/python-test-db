# ============================================
# Script de Setup para Desarrollo
# ============================================

Write-Host "`n🚀 Setup de Ambiente de Desarrollo" -ForegroundColor Cyan
Write-Host "====================================`n" -ForegroundColor Cyan

# Verificar Python
Write-Host "📌 Verificando Python..." -ForegroundColor Yellow
if (!(Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "❌ Python no está instalado" -ForegroundColor Red
    Write-Host "   Descarga: https://www.python.org/downloads/" -ForegroundColor White
    exit 1
}

$pythonVersion = python --version
Write-Host "   ✓ $pythonVersion instalado`n" -ForegroundColor Green

# Crear entorno virtual si no existe
Write-Host "📦 Configurando entorno virtual..." -ForegroundColor Yellow
if (!(Test-Path "venv")) {
    Write-Host "   Creando entorno virtual..." -ForegroundColor White
    python -m venv venv
    Write-Host "   ✓ Entorno virtual creado" -ForegroundColor Green
} else {
    Write-Host "   ✓ Entorno virtual ya existe" -ForegroundColor Green
}

# Activar entorno virtual
Write-Host "`n🔧 Activando entorno virtual..." -ForegroundColor Yellow
& "venv\Scripts\Activate.ps1"
Write-Host "   ✓ Activado`n" -ForegroundColor Green

# Instalar dependencias
Write-Host "📥 Instalando dependencias..." -ForegroundColor Yellow
pip install --upgrade pip -q
pip install -r requirements.txt
Write-Host "   ✓ Dependencias instaladas`n" -ForegroundColor Green

# Configurar archivo .env
Write-Host "⚙️  Configurando variables de entorno..." -ForegroundColor Yellow
if (!(Test-Path ".env.local")) {
    Copy-Item ".env.example" ".env.local"
    Write-Host "   ✓ Archivo .env.local creado" -ForegroundColor Green
    Write-Host "   ⚠️  IMPORTANTE: Edita .env.local con tus credenciales" -ForegroundColor Yellow
    Write-Host ""
} else {
    Write-Host "   ✓ .env.local ya existe`n" -ForegroundColor Green
}

# Preguntar si inicializar BD
Write-Host "🗄️  Base de Datos" -ForegroundColor Yellow
$initDb = Read-Host "¿Inicializar base de datos MariaDB? (S/N)"

if ($initDb -eq "S" -or $initDb -eq "s") {
    Write-Host "`n   Ejecutando script de inicialización..." -ForegroundColor White
    python scripts/setup/init_db.py --env dev
} else {
    Write-Host "   ⏭️  Inicialización de BD omitida" -ForegroundColor Gray
    Write-Host "   Para inicializar después: python scripts/setup/init_db.py --env dev`n" -ForegroundColor White
}

# Resumen
Write-Host "`n✅ Setup Completado!" -ForegroundColor Green
Write-Host "==================`n" -ForegroundColor Green

Write-Host "📋 Próximos pasos:" -ForegroundColor Cyan
Write-Host "   1. Edita .env.local con tus credenciales de MariaDB" -ForegroundColor White
Write-Host "   2. Si no inicializaste la BD, ejecuta:" -ForegroundColor White
Write-Host "      python scripts/setup/init_db.py --env dev" -ForegroundColor Gray
Write-Host "   3. Inicia el servidor:" -ForegroundColor White
Write-Host "      uvicorn src.main:app --reload" -ForegroundColor Gray
Write-Host "   4. Accede a la documentación:" -ForegroundColor White
Write-Host "      http://localhost:8000/docs`n" -ForegroundColor Gray

Write-Host "🧪 Para ejecutar tests:" -ForegroundColor Cyan
Write-Host "   pytest`n" -ForegroundColor Gray

Write-Host "📚 Documentación adicional:" -ForegroundColor Cyan
Write-Host "   - README.md: Guía general" -ForegroundColor Gray
Write-Host "   - LOGGING.md: Sistema de logging" -ForegroundColor Gray
Write-Host "   - scripts/db/README.md: Scripts de BD`n" -ForegroundColor Gray
