#!/bin/bash
# =============================================================================
# Script de Configuración de Base de Datos - Libre_Feria
# =============================================================================

echo "=== Configuración de PostgreSQL para Libre_Feria ==="
echo ""

# Verificar si PostgreSQL está instalado
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL no está instalado. Por favor instálalo primero."
    exit 1
fi

echo "✓ PostgreSQL encontrado"

# Crear database
echo "Creando base de datos..."
sudo -u postgres psql -c "CREATE DATABASE libre_feria_db;" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✓ Base de datos 'libre_feria_db' creada"
else
    echo "⚠ La base de datos ya existe o hubo un error"
fi

# Crear usuario
echo "Creando usuario..."
sudo -u postgres psql -c "CREATE USER feria_admin WITH PASSWORD 'admin_feria';" 2>/dev/null
if [ $? -eq 0 ]; then
    echo "✓ Usuario 'feria_admin' creado"
else
    echo "⚠ El usuario ya existe o hubo un error"
fi

# Grant privileges
echo "Otorgando privilegios..."
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE libre_feria_db TO feria_admin;"
sudo -u postgres psql -d libre_feria_db -c "GRANT ALL ON SCHEMA public TO feria_admin;" 2>/dev/null
echo "✓ Privilegios otorgados"

echo ""
echo "=== Configuración completada ==="
echo ""
echo "Ahora ejecuta:"
echo "  python manage.py makemigrations"
echo "  python manage.py migrate"
echo "  python manage.py createsuperuser"
