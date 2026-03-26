from django.db import models
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator
from apps.usuarios.models import Usuario
from apps.catalogo.models import Producto


class Wishlist(models.Model):
    """
    Modelo para lista de deseos de usuarios
    """
    id_usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='wishlists',
        verbose_name='Usuario'
    )
    nombre = models.CharField(max_length=100, default='Mi Lista de Deseos', verbose_name='Nombre')
    fecha_creacion = models.DateTimeField(default=timezone.now, verbose_name='Fecha de Creación')
    
    class Meta:
        db_table = 'wishlist'
        verbose_name = 'Lista de Deseos'
        verbose_name_plural = 'Listas de Deseos'
        unique_together = ['id_usuario', 'nombre']
    
    def __str__(self):
        return f"{self.nombre} - {self.id_usuario.get_full_name()}"
    
    def cantidad_items(self):
        return self.items.count()


class WishlistItem(models.Model):
    """
    Modelo para items en la lista de deseos
    """
    id_wishlist = models.ForeignKey(
        Wishlist,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name='Lista'
    )
    id_producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        verbose_name='Producto'
    )
    fecha_agregado = models.DateTimeField(default=timezone.now, verbose_name='Fecha de Agregado')
    prioridad = models.PositiveIntegerField(
        default=3,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Prioridad (1-5)'
    )
    
    class Meta:
        db_table = 'wishlist_item'
        verbose_name = 'Item de Lista de Deseos'
        verbose_name_plural = 'Items de Lista de Deseos'
        unique_together = ['id_wishlist', 'id_producto']
    
    def __str__(self):
        return f"{self.id_producto.nombre} en {self.id_wishlist.nombre}"
