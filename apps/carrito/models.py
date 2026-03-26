from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from apps.catalogo.models import Producto
from apps.usuarios.models import Usuario


class Carrito(models.Model):
    """
    Modelo para carritos de compra
    Puede estar asociado a un usuario o a una sesión (para usuarios no autenticados)
    """
    id_usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name='Usuario'
    )
    session_key = models.CharField(max_length=100, unique=True, blank=True, null=True, verbose_name='Session Key')
    fecha_creacion = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Creación')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Fecha de Actualización')
    activo = models.BooleanField(default=True, verbose_name='Activo')
    
    class Meta:
        db_table = 'carrito'
        verbose_name = 'Carrito'
        verbose_name_plural = 'Carritos'
    
    def __str__(self):
        if self.id_usuario:
            return f"Carrito de {self.id_usuario.get_full_name()}"
        return f"Carrito sesión {self.session_key[:8]}..."
    
    def obtener_total(self):
        """Calcula el total del carrito"""
        total = 0
        for item in self.carritoitem_set.all():
            total += item.subtotal()
        return total
    
    def obtener_cantidad_items(self):
        """Retorna la cantidad total de items en el carrito"""
        return sum(item.cantidad for item in self.carritoitem_set.all())
    
    def esta_vacio(self):
        """Verifica si el carrito está vacío"""
        return self.carritoitem_set.exists() is False


class CarritoItem(models.Model):
    """
    Modelo para items individuales dentro de un carrito
    """
    id_carrito = models.ForeignKey(
        Carrito,
        on_delete=models.CASCADE,
        related_name='carritoitem_set',
        verbose_name='Carrito'
    )
    id_producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        verbose_name='Producto'
    )
    cantidad = models.PositiveIntegerField(
        default=1,
        validators=[MinValueValidator(1)],
        verbose_name='Cantidad'
    )
    fecha_agregado = models.DateTimeField(auto_now_add=True, verbose_name='Fecha de Agregado')
    
    class Meta:
        db_table = 'carrito_item'
        verbose_name = 'Item del Carrito'
        verbose_name_plural = 'Items del Carrito'
        unique_together = ['id_carrito', 'id_producto']  # Un producto solo una vez por carrito
    
    def __str__(self):
        return f"{self.cantidad}x {self.id_producto.nombre}"
    
    def subtotal(self):
        """Calcula el subtotal del item"""
        return self.cantidad * self.id_producto.precio
    
    def hay_stock_disponible(self):
        """Verifica si hay stock suficiente del producto"""
        return self.id_producto.stock >= self.cantidad
