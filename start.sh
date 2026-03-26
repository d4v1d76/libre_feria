#!/bin/bash
# =============================================================================
# LIBRE_FERIA - Script de Inicio Rápido (Desarrollo)
# =============================================================================

echo "============================================================"
echo "  LIBRE_FERIA - Iniciando servidor de desarrollo"
echo "============================================================"
echo ""

# Colores
GREEN='\033[0;32m'
CYAN='\033[0;36m'
MAGENTA='\033[0;35m'
NC='\033[0m' # No Color

# Verificar entorno virtual
if [ ! -d "venv" ]; then
    echo -e "${MAGENTA}Creando entorno virtual...${NC}"
    python3 -m venv venv
fi

# Activar entorno virtual
source venv/bin/activate

# Instalar dependencias
echo -e "${CYAN}Verificando dependencias...${NC}"
pip install -q -r requirements.txt

# Verificar base de datos
if [ ! -f "db.sqlite3" ]; then
    echo -e "${MAGENTA}Creando base de datos...${NC}"
    python manage.py migrate
    python load_data.py
fi

# Recopilar estáticos
echo -e "${CYAN}Recopilando archivos estáticos...${NC}"
python manage.py collectstatic --noinput --clear

echo ""
echo "============================================================"
echo -e "  ${GREEN}✓ Servidor listo para iniciar${NC}"
echo "============================================================"
echo ""
echo -e "  Accede a: ${CYAN}http://127.0.0.1:8000/${NC}"
echo ""
echo -e "  Usuarios de prueba:"
echo -e "    - ${MAGENTA}admin@libreferia.cl${NC} / admin123 (Admin)"
echo -e "    - ${MAGENTA}juan.perez@email.com${NC} / admin123 (Cliente)"
echo -e "    - ${MAGENTA}carlos.rodriguez@email.com${NC} / admin123 (Vendedor)"
echo ""
echo "============================================================"
echo ""

# Iniciar servidor
python manage.py runserver
