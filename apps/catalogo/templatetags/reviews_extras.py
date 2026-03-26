from django import template

register = template.Library()


@register.simple_tag
def get_resenas_aprobadas(producto):
    """Obtiene las reseñas aprobadas de un producto"""
    return producto.resenas.filter(aprobada=True)


@register.simple_tag
def get_resena_promedio(producto):
    """Calcula el promedio de calificación"""
    from django.db.models import Avg
    result = producto.resenas.filter(aprobada=True).aggregate(avg=Avg('calificacion'))
    return result['avg'] or 0


@register.simple_tag
def get_resena_count(producto):
    """Obtiene la cantidad de reseñas aprobadas"""
    return producto.resenas.filter(aprobada=True).count()


@register.simple_tag
def get_resenas_por_calificacion(producto, calificacion):
    """Obtiene reseñas por calificación"""
    return producto.resenas.filter(aprobada=True, calificacion=calificacion).count()
