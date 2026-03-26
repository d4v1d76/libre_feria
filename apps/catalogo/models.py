from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.urls import reverse
from django.db.models import Avg
from apps.usuarios.models import Usuario


class Categoria(models.Model):
    """
    Modelo para categorías de productos
    """
    nombre = models.CharField(max_length=100, unique=True, verbose_name='Nombre')
    descripcion = models.TextField(blank=True, null=True, verbose_name='Descripción')
    activa = models.BooleanField(default=True, verbose_name='Activa')
    
    class Meta:
        db_table = 'categoria'
        verbose_name = 'Categoría'
        verbose_name_plural = 'Categorías'
        ordering = ['nombre']
    
    def __str__(self):
        return self.nombre
    
    def cantidad_productos(self):
        return self.productos.filter(activo=True).count()


class Producto(models.Model):
    """
    Modelo para productos del catálogo
    """
    nombre = models.CharField(max_length=200, verbose_name='Nombre')
    descripcion = models.TextField(verbose_name='Descripción')
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        verbose_name='Precio'
    )
    stock = models.PositiveIntegerField(
        default=0,
        verbose_name='Stock'
    )
    categoria = models.ForeignKey(
        Categoria,
        on_delete=models.SET_NULL,
        null=True,
        related_name='productos',
        verbose_name='Categoría'
    )
    vendedor = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        related_name='productos_vendidos',
        verbose_name='Vendedor'
    )
    imagen_url = models.URLField(max_length=500, blank=True, null=True, verbose_name='URL de Imagen')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    
    class Meta:
        db_table = 'producto'
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'
        ordering = ['-fecha_creacion']
        indexes = [
            models.Index(fields=['nombre']),
            models.Index(fields=['precio']),
            models.Index(fields=['activo']),
        ]
    
    def __str__(self):
        return f"{self.nombre} - ${self.precio}"
    
    def get_absolute_url(self):
        return reverse('detalle_producto', kwargs={'pk': self.pk})
    
    def en_stock(self):
        return self.stock > 0
    
    def stock_critico(self):
        return self.stock < 5
    
    def promedio_calificacion(self):
        """Calcula el promedio de calificación del producto"""
        result = self.resenas.filter(aprobada=True).aggregate(avg=Avg('calificacion'))
        return result['avg'] or 0
    
    def cantidad_resenas(self):
        """Retorna la cantidad de reseñas aprobadas"""
        return self.resenas.filter(aprobada=True).count()
