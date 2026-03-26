# =============================================================================
# LIBRE_FERIA - Guía de Deployment en Producción
# Bootcamp Fullstack Python - Proyecto Integrador
# =============================================================================

## ÍNDICE

1. [Requisitos Previos](#requisitos-previos)
2. [Deployment en Linux (Ubuntu/Debian)](#deployment-en-linux)
3. [Configuración de PostgreSQL](#configuracion-de-postgresql)
4. [Configuración de Gunicorn](#configuracion-de-gunicorn)
5. [Configuración de Nginx](#configuracion-de-nginx)
6. [SSL con Let's Encrypt](#ssl-con-lets-encrypt)
7. [Mantenimiento](#mantenimiento)

---

## REQUISITOS PREVIOS

### Hardware Mínimo
- 1 GB RAM (2 GB recomendado)
- 10 GB almacenamiento
- 1 CPU core

### Software
- Ubuntu 20.04+ o Debian 10+
- Python 3.10+
- PostgreSQL 14+
- Nginx
- Git

---

## DEPLOYMENT EN LINUX

### 1. Actualizar sistema e instalar dependencias

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv python3-dev \
                    libpq-dev gcc curl git nginx postgresql \
                    postgresql-contrib supervisor
```

### 2. Clonar el proyecto

```bash
cd /var/www
sudo git clone <URL_DEL_REPOSITORIO> libre_feria
sudo chown -R $USER:$USER libre_feria
cd libre_feria
```

### 3. Crear entorno virtual

```bash
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install gunicorn whitenoise
```

### 4. Configurar variables de entorno

```bash
# Crear archivo .env
nano .env

# Contenido:
USE_POSTGRESQL=True
DB_NAME=libre_feria_db
DB_USER=libre_feria_user
DB_PASSWORD=<CONTRASEÑA_SEGURA>
DB_HOST=localhost
DB_PORT=5432
DEBUG=False
SECRET_KEY=<SECRET_KEY_GENERADA>
ALLOWED_HOSTS=tu_dominio.com,www.tu_dominio.com
```

Generar SECRET_KEY:
```python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

---

## CONFIGURACIÓN DE POSTGRESQL

### 1. Crear usuario y base de datos

```bash
sudo -u postgres psql

CREATE DATABASE libre_feria_db;
CREATE USER libre_feria_user WITH PASSWORD '<CONTRASEÑA_SEGURA>';
ALTER ROLE libre_feria_user SET client_encoding TO 'utf8';
ALTER ROLE libre_feria_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE libre_feria_user SET timezone TO 'America/Santiago';
GRANT ALL PRIVILEGES ON DATABASE libre_feria_db TO libre_feria_user;
\q
```

### 2. Aplicar migraciones

```bash
source venv/bin/activate
python manage.py migrate
```

### 3. Crear superusuario

```bash
python manage.py createsuperuser
```

### 4. Recopilar archivos estáticos

```bash
python manage.py collectstatic --noinput
```

---

## CONFIGURACIÓN DE GUNICORN

### 1. Crear archivo de servicio

```bash
sudo nano /etc/systemd/system/libre_feria.service
```

### 2. Contenido del servicio

```ini
[Unit]
Description=Libre_Feria Gunicorn daemon
After=network.target postgresql.service

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/libre_feria
ExecStart=/var/www/libre_feria/venv/bin/gunicorn \
    --access-logfile - \
    --workers 3 \
    --bind unix:/var/www/libre_feria/libre_feria.sock \
    core.wsgi:application

[Install]
WantedBy=multi-user.target
```

### 3. Iniciar y habilitar servicio

```bash
sudo systemctl start libre_feria
sudo systemctl enable libre_feria
sudo systemctl status libre_feria
```

---

## CONFIGURACIÓN DE NGINX

### 1. Crear configuración del sitio

```bash
sudo nano /etc/nginx/sites-available/libre_feria
```

### 2. Contenido de la configuración

```nginx
server {
    listen 80;
    server_name tu_dominio.com www.tu_dominio.com;

    location = /favicon.ico { access_log off; log_not_found off; }
    
    location /static/ {
        alias /var/www/libre_feria/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    location /media/ {
        alias /var/www/libre_feria/media/;
        expires 30d;
        add_header Cache-Control "public";
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/var/www/libre_feria/libre_feria.sock;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### 3. Habilitar sitio

```bash
sudo ln -s /etc/nginx/sites-available/libre_feria /etc/nginx/sites-enabled
sudo nginx -t
sudo systemctl restart nginx
```

---

## SSL CON LET'S ENCRYPT

### 1. Instalar Certbot

```bash
sudo apt install -y certbot python3-certbot-nginx
```

### 2. Obtener certificado

```bash
sudo certbot --nginx -d tu_dominio.com -d www.tu_dominio.com
```

### 3. Renovación automática

Certbot configura automáticamente la renovación. Verificar:

```bash
sudo systemctl status certbot.timer
```

---

## MANTENIMIENTO

### Backups de Base de Datos

```bash
# Script de backup
sudo nano /usr/local/bin/backup_libre_feria.sh

#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump -U libre_feria_user libre_feria_db > /backups/libre_feria_$DATE.sql
find /backups -name "libre_feria_*.sql" -mtime +7 -delete
```

```bash
# Hacer ejecutable y agregar a crontab
sudo chmod +x /usr/local/bin/backup_libre_feria.sh
sudo crontab -e

# Agregar línea (backup diario a las 3 AM)
0 3 * * * /usr/local/bin/backup_libre_feria.sh
```

### Logs

```bash
# Ver logs de Gunicorn
sudo journalctl -u libre_feria -f

# Ver logs de Nginx
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# Ver logs de Django (si está configurado)
sudo tail -f /var/www/libre_feria/logs/debug.log
```

### Actualizaciones

```bash
cd /var/www/libre_feria
source venv/bin/activate

# Pull de cambios
git pull origin main

# Instalar nuevas dependencias
pip install -r requirements.txt

# Aplicar migraciones
python manage.py migrate

# Recopilar estáticos
python manage.py collectstatic --noinput

# Reiniciar Gunicorn
sudo systemctl restart libre_feria
```

---

## MONITOREO

### Instalar herramientas

```bash
sudo apt install -y htop iotop nethogs
```

### Comandos útiles

```bash
# Uso de memoria
free -h

# Uso de disco
df -h

# Procesos de Python
ps aux | grep python

# Conexiones activas
sudo netstat -tulpn | grep :80
```

---

## SOLUCIÓN DE PROBLEMAS

### Error 502 Bad Gateway

```bash
# Verificar Gunicorn
sudo systemctl status libre_feria

# Verificar socket
ls -la /var/www/libre_feria/libre_feria.sock

# Revisar logs
sudo tail -f /var/log/nginx/error.log
```

### Error 500 Internal Server Error

```bash
# Verificar logs de Django
sudo journalctl -u libre_feria -f

# Ejecutar en modo debug (solo desarrollo)
python manage.py runserver
```

### Base de datos no responde

```bash
# Verificar PostgreSQL
sudo systemctl status postgresql

# Revisar conexiones
sudo -u postgres psql -c "SELECT count(*) FROM pg_stat_activity;"
```

---

## SEGURIDAD

### Firewall

```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
sudo ufw status
```

### Actualizaciones automáticas de seguridad

```bash
sudo apt install -y unattended-upgrades
sudo dpkg-reconfigure --priority=low unattended-upgrades
```

### Hardening de PostgreSQL

```bash
sudo nano /etc/postgresql/14/main/pg_hba.conf

# Cambiar a autenticación md5 para conexiones locales
local   all             all                                     md5
host    all             all             127.0.0.1/32            md5
```

---

## CHECKLIST PRE-PRODUCCIÓN

- [ ] DEBUG = False
- [ ] SECRET_KEY única y segura
- [ ] ALLOWED_HOSTS configurado
- [ ] SSL/HTTPS habilitado
- [ ] Backups automáticos configurados
- [ ] Monitoreo de logs implementado
- [ ] Firewall configurado
- [ ] Usuario de Django seguro
- [ ] Tests passing
- [ ] Documentación actualizada

---

## CONTACTO Y SOPORTE

Para problemas o consultas:
- Email: soporte@libreferia.cl
- Documentación: /docs/

---

**Desarrollado para el Bootcamp Fullstack Python 2026**
**Tecnológico de Ciberseguridad**
