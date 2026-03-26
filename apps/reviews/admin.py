from django.contrib import admin
from .models import Resena, RespuestaResena


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    list_display = ['producto', 'usuario', 'calificacion', 'titulo', 'aprobada', 'util', 'fecha_creacion']
    list_filter = ['aprobada', 'calificacion', 'fecha_creacion']
    search_fields = ['producto__nombre', 'usuario__email', 'titulo', 'comentario']
    readonly_fields = ['fecha_creacion']
    
    actions = ['aprobar_resenas', 'rechazar_resenas']
    
    def aprobar_resenas(self, request, queryset):
        queryset.update(aprobada=True)
    aprobar_resenas.short_description = 'Aprobar reseñas seleccionadas'
    
    def rechazar_resenas(self, request, queryset):
        queryset.update(aprobada=False)
    rechazar_resenas.short_description = 'Rechazar reseñas seleccionadas'


@admin.register(RespuestaResena)
class RespuestaResenaAdmin(admin.ModelAdmin):
    list_display = ['resena', 'vendedor', 'fecha_respuesta']
    list_filter = ['fecha_respuesta']
    readonly_fields = ['fecha_respuesta']
