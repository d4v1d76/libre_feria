from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from apps.usuarios.models import Usuario
from apps.catalogo.models import Producto


class Resena(models.Model):
    """
    Modelo para reseñas y calificaciones de productos
    """
    producto = models.ForeignKey(
        Producto,
        on_delete=models.CASCADE,
        related_name='resenas',
        verbose_name='Producto'
    )
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        related_name='resenas',
        verbose_name='Usuario'
    )
    calificacion = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        verbose_name='Calificación'
    )
    titulo = models.CharField(max_length=100, verbose_name='Título')
    comentario = models.TextField(verbose_name='Comentario')
    fecha_creacion = models.DateTimeField(default=timezone.now, verbose_name='Fecha')
    aprobada = models.BooleanField(default=False, verbose_name='Aprobada')
    util = models.PositiveIntegerField(default=0, verbose_name='Útil')
    
    class Meta:
        db_table = 'resena'
        verbose_name = 'Reseña'
        verbose_name_plural = 'Reseñas'
        ordering = ['-fecha_creacion']
        unique_together = ['producto', 'usuario']  # Un usuario solo una reseña por producto
    
    def __str__(self):
        return f"{self.calificacion}★ - {self.titulo} ({self.usuario.get_full_name()})"
    
    def calcular_promedio(self):
        """Calcula el promedio de calificación del producto"""
        return self.producto.resenas.filter(aprobada=True).aggregate(
            avg=models.Avg('calificacion')
        )['avg'] or 0


class RespuestaResena(models.Model):
    """
    Modelo para respuestas del vendedor a reseñas
    """
    resena = models.ForeignKey(
        Resena,
        on_delete=models.CASCADE,
        related_name='respuestas',
        verbose_name='Reseña'
    )
    vendedor = models.ForeignKey(
        Usuario,
        on_delete=models.CASCADE,
        verbose_name='Vendedor'
    )
    respuesta = models.TextField(verbose_name='Respuesta')
    fecha_respuesta = models.DateTimeField(default=timezone.now, verbose_name='Fecha')
    
    class Meta:
        db_table = 'respuesta_resena'
        verbose_name = 'Respuesta a Reseña'
        verbose_name_plural = 'Respuestas a Reseñas'
        ordering = ['fecha_respuesta']
    
    def __str__(self):
        return f"Respuesta de {self.vendedor.get_full_name()} a reseña #{self.resena.id}"
