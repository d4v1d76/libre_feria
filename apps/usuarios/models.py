from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.core.validators import EmailValidator
from django.utils import timezone


class UsuarioManager(BaseUserManager):
    """Manager personalizado para el modelo Usuario"""
    
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('El email es obligatorio')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('rol', 'admin')
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('activo', True)
        
        if extra_fields.get('rol') != 'admin':
            raise ValueError('Los superusuarios deben tener rol de admin')
        
        return self.create_user(email, password, **extra_fields)


class Usuario(AbstractBaseUser, PermissionsMixin):
    """
    Modelo de Usuario personalizado para Libre_Feria
    Reemplaza el modelo User por defecto de Django
    """
    
    ROLES = [
        ('cliente', 'Cliente'),
        ('vendedor', 'Vendedor'),
        ('admin', 'Administrador'),
    ]
    
    # Campos de identificación
    nombre = models.CharField(max_length=100, verbose_name='Nombre')
    apellido = models.CharField(max_length=100, verbose_name='Apellido')
    email = models.EmailField(unique=True, verbose_name='Email', validators=[EmailValidator()])
    
    # Campos de autenticación (heredados de AbstractBaseUser)
    # password -> heredado
    # last_login -> heredado
    
    # Campos adicionales
    rol = models.CharField(
        max_length=20,
        choices=ROLES,
        default='cliente',
        verbose_name='Rol'
    )
    telefono = models.CharField(max_length=15, blank=True, null=True, verbose_name='Teléfono')
    direccion = models.TextField(blank=True, null=True, verbose_name='Dirección')
    avatar = models.ImageField(upload_to='avatars/%Y/%m/', blank=True, null=True, verbose_name='Avatar')
    bio = models.TextField(blank=True, null=True, verbose_name='Biografía')
    fecha_nacimiento = models.DateField(blank=True, null=True, verbose_name='Fecha de Nacimiento')
    
    # Campos de estado
    fecha_registro = models.DateTimeField(default=timezone.now, verbose_name='Fecha de Registro')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    
    # Campos para Django Auth
    is_staff = models.BooleanField(default=False, verbose_name='Es Staff')
    is_active = models.BooleanField(default=True, verbose_name='Es Activo')
    
    # Manager
    objects = UsuarioManager()
    
    # Campo de identificación para login
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['nombre', 'apellido']
    
    class Meta:
        db_table = 'usuario'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['nombre', 'apellido']
    
    def __str__(self):
        return f"{self.nombre} {self.apellido} ({self.email})"
    
    def get_full_name(self):
        return f"{self.nombre} {self.apellido}"
    
    def get_short_name(self):
        return self.nombre
    
    def es_cliente(self):
        return self.rol == 'cliente'
    
    def es_vendedor(self):
        return self.rol == 'vendedor'
    
    def es_admin(self):
        return self.rol == 'admin'
