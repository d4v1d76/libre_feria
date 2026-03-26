from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
import uuid
from apps.usuarios.models import Usuario
from apps.catalogo.models import Producto


class Pedido(models.Model):
    """
    Modelo para pedidos realizados por los usuarios
    """
    ESTADOS = [
        ('pendiente', 'Pendiente'),
        ('confirmado', 'Confirmado'),
        ('enviado', 'Enviado'),
        ('entregado', 'Entregado'),
        ('cancelado', 'Cancelado'),
    ]
    
    id_usuario = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        related_name='pedidos',
        verbose_name='Usuario'
    )
    numero_pedido = models.CharField(
        max_length=50,
        unique=True,
        verbose_name='Número de Pedido'
    )
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS,
        default='pendiente',
        verbose_name='Estado'
    )
    total = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Total'
    )
    direccion_envio = models.TextField(verbose_name='Dirección de Envío')
    fecha_pedido = models.DateTimeField(default=timezone.now, verbose_name='Fecha del Pedido')
    fecha_actualizacion = models.DateTimeField(auto_now=True, verbose_name='Fecha de Actualización')
    
    class Meta:
        db_table = 'pedido'
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-fecha_pedido']
        indexes = [
            models.Index(fields=['numero_pedido']),
            models.Index(fields=['estado']),
            models.Index(fields=['fecha_pedido']),
        ]
    
    def __str__(self):
        return f"Pedido #{self.numero_pedido} - {self.get_estado_display()}"
    
    def generar_numero_pedido(self):
        """Genera un número de pedido único"""
        fecha = self.fecha_pedido.strftime('%Y%m%d')
        unico = str(uuid.uuid4())[:6].upper()
        return f"PED-{fecha}-{unico}"
    
    def save(self, *args, **kwargs):
        if not self.numero_pedido:
            self.numero_pedido = self.generar_numero_pedido()
        super().save(*args, **kwargs)
    
    def cancelar_pedido(self):
        """Cancela el pedido y devuelve el stock"""
        if self.estado not in ['pendiente', 'confirmado']:
            return False
        
        self.estado = 'cancelado'
        self.save()
        
        # Devolver stock
        for detalle in self.detalles.all():
            detalle.id_producto.stock += detalle.cantidad
            detalle.id_producto.save()
        
        return True


class DetallePedido(models.Model):
    """
    Modelo para el detalle de items en un pedido
    """
    id_pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name='detalles',
        verbose_name='Pedido'
    )
    id_producto = models.ForeignKey(
        Producto,
        on_delete=models.RESTRICT,  # No permitir eliminar producto con pedidos
        verbose_name='Producto'
    )
    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
        verbose_name='Cantidad'
    )
    precio_unitario = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        verbose_name='Precio Unitario'
    )
    subtotal = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        editable=False,
        verbose_name='Subtotal'
    )
    
    class Meta:
        db_table = 'detalle_pedido'
        verbose_name = 'Detalle de Pedido'
        verbose_name_plural = 'Detalles de Pedido'
    
    def __str__(self):
        return f"{self.cantidad}x {self.id_producto.nombre} en Pedido #{self.id_pedido.numero_pedido}"
    
    def save(self, *args, **kwargs):
        # Calcular subtotal automáticamente
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)
