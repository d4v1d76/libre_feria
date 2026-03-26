# =============================================================================
# LIBRE_FERIA - Integrated E-Commerce Platform
# Guía de Instalación y Configuración
# =============================================================================

## REQUISITOS PREVIOS

- Python 3.10 o superior
- PostgreSQL 14 o superior
- pip (gestor de paquetes de Python)
- git (opcional, para clonar el repositorio)

## PASOS DE INSTALACIÓN

### 1. Crear Entorno Virtual

```bash
cd INTEGRATED_PROJECT
python3 -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 2. Instalar Dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar Base de Datos PostgreSQL

```bash
# Ingresar a PostgreSQL
sudo -u postgres psql

# Crear base de datos y usuario
CREATE DATABASE libre_feria_db;
CREATE USER feria_admin WITH PASSWORD 'admin_feria';
GRANT ALL PRIVILEGES ON DATABASE libre_feria_db TO feria_admin;
\q
```

### 4. Aplicar Migraciones

```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Crear Superusuario

```bash
python manage.py createsuperuser
# Seguir las instrucciones para email y contraseña
```

### 6. Cargar Datos de Prueba (Opcional)

```bash
# Opción A: Usar el script SQL
psql -U feria_admin -d libre_feria_db -f database/seed.sql

# Opción B: Crear datos manualmente desde el admin
```

### 7. Ejecutar Servidor de Desarrollo

```bash
python manage.py runserver
```

Acceder a: http://127.0.0.1:8000/

## ESTRUCTURA DEL PROYECTO

```
INTEGRATED_PROJECT/
├── manage.py                 # Script de gestión de Django
├── requirements.txt          # Dependencias del proyecto
├── core/                     # Configuración principal
│   ├── settings.py          # Configuración de Django
│   ├── urls.py              # URLs principales
│   ├── wsgi.py              # WSGI config
│   └── asgi.py              # ASGI config
├── apps/                     # Aplicaciones del proyecto
│   ├── usuarios/            # Gestión de usuarios
│   ├── catalogo/            # Catálogo de productos
│   ├── carrito/             # Carrito de compras
│   └── pedidos/             # Gestión de pedidos
├── database/                 # Scripts de base de datos
│   ├── schema.sql           # Schema completo
│   └── seed.sql             # Datos de prueba
├── templates/                # Templates globales
├── static/                   # Archivos estáticos
└── media/                    # Archivos subidos
```

## APLICACIONES Y FUNCIONALIDADES

### 1. Usuarios (`apps.usuarios`)
- Registro de nuevos usuarios
- Login/Logout
- Perfil de usuario
- Roles: Cliente, Vendedor, Admin

### 2. Catálogo (`apps.catalogo`)
- Listado de productos
- Detalle de producto
- Búsqueda y filtros
- CRUD de productos (vendedores y admin)
- Categorías

### 3. Carrito (`apps.carrito`)
- Agregar productos al carrito
- Actualizar cantidades
- Eliminar items
- Carrito persistente por sesión/usuario

### 4. Pedidos (`apps.pedidos`)
- Crear pedido desde carrito
- Historial de pedidos
- Detalle de pedido
- Cancelación de pedidos
- Gestión de estados (admin)

## USUARIOS DE PRUEBA (después de cargar seed.sql)

| Email | Contraseña | Rol |
|-------|-----------|-----|
| admin@libreferia.cl | admin123 | Admin |
| juan.perez@email.com | admin123 | Cliente |
| carlos.rodriguez@email.com | admin123 | Vendedor |

## URLS PRINCIPALES

- `/` - Inicio
- `/catalogo/` - Listado de productos
- `/catalogo/<id>/` - Detalle de producto
- `/carrito/` - Ver carrito
- `/carrito/agregar/<id>/` - Agregar al carrito
- `/pedidos/` - Mis pedidos
- `/pedidos/crear/` - Crear pedido
- `/usuarios/registro/` - Registro
- `/usuarios/login/` - Login
- `/admin/` - Panel de administración

## ADMINISTRACIÓN

Acceder al panel de admin: http://127.0.0.1:8000/admin/

El admin puede:
- Gestionar usuarios
- Aprobar/eliminar productos
- Ver todos los pedidos
- Actualizar estados de pedidos
- Gestionar categorías

## SEGURIDAD

- CSRF protection en todos los forms
- Password hashing con PBKDF2
- Validación de stock en tiempo real
- Transacciones ACID para pedidos
- Roles y permisos por usuario

## PRÓXIMOS PASOS (Mejoras Futuras)

1. Integrar pasarela de pagos (Webpay, Stripe, PayPal)
2. Sistema de reviews y calificaciones
3. Upload de imágenes de productos
4. Email de confirmación de pedidos
5. Dashboard de estadísticas para vendedores
6. API REST con Django REST Framework
7. Tests automatizados
8. Deploy a producción (Heroku, Railway, VPS)

## SOPORTE

Para problemas o consultas, revisar:
- Documentación de Django: https://docs.djangoproject.com/
- Documentación de PostgreSQL: https://www.postgresql.org/docs/

## LICENCIA

Proyecto desarrollado para el Bootcamp Fullstack Python 2026
Tecnológico de Ciberseguridad
