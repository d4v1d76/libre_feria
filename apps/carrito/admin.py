from django.contrib import admin
from .models import Carrito, CarritoItem


class CarritoItemInline(admin.TabularInline):
    model = CarritoItem
    extra = 0
    readonly_fields = ['fecha_agregado']
    
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ['id', 'usuario_info', 'session_key', 'cantidad_items', 'total', 'activo', 'fecha_actualizacion']
    list_filter = ['activo', 'fecha_creacion']
    search_fields = ['id_usuario__email', 'session_key']
    inlines = [CarritoItemInline]
    readonly_fields = ['fecha_creacion', 'fecha_actualizacion']
    
    def usuario_info(self, obj):
        if obj.id_usuario:
            return obj.id_usuario.get_full_name()
        return f"Sesión: {obj.session_key[:12]}..."
    usuario_info.short_description = 'Usuario'
    
    def cantidad_items(self, obj):
        return obj.obtener_cantidad_items()
    cantidad_items.short_description = 'Items'
    
    def total(self, obj):
        return f"${obj.obtener_total()}"
    total.short_description = 'Total'


@admin.register(CarritoItem)
class CarritoItemAdmin(admin.ModelAdmin):
    list_display = ['id_carrito', 'id_producto', 'cantidad', 'subtotal', 'fecha_agregado']
    list_filter = ['fecha_agregado']
    readonly_fields = ['fecha_agregado']
    
    def subtotal(self, obj):
        return f"${obj.subtotal()}"
    subtotal.short_description = 'Subtotal'
