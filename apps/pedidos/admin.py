from django.contrib import admin
from .models import Pedido, DetallePedido


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0
    readonly_fields = ['subtotal']
    
    def has_add_permission(self, request, obj=None):
        return False


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['numero_pedido', 'id_usuario', 'estado', 'total', 'fecha_pedido', 'fecha_actualizacion']
    list_filter = ['estado', 'fecha_pedido']
    search_fields = ['numero_pedido', 'id_usuario__email', 'id_usuario__nombre']
    readonly_fields = ['numero_pedido', 'fecha_pedido', 'fecha_actualizacion', 'total']
    inlines = [DetallePedidoInline]
    
    fieldsets = (
        ('Información del Pedido', {
            'fields': ('numero_pedido', 'id_usuario', 'estado', 'total')
        }),
        ('Envío', {
            'fields': ('direccion_envio',)
        }),
        ('Fechas', {
            'fields': ('fecha_pedido', 'fecha_actualizacion'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['marcar_como_enviado', 'marcar_como_entregado']
    
    def marcar_como_enviado(self, request, queryset):
        queryset.filter(estado__in=['pendiente', 'confirmado']).update(estado='enviado')
    marcar_como_enviado.short_description = 'Marcar pedidos seleccionados como enviados'
    
    def marcar_como_entregado(self, request, queryset):
        queryset.filter(estado='enviado').update(estado='entregado')
    marcar_como_entregado.short_description = 'Marcar pedidos enviados como entregados'


@admin.register(DetallePedido)
class DetallePedidoAdmin(admin.ModelAdmin):
    list_display = ['id_pedido', 'id_producto', 'cantidad', 'precio_unitario', 'subtotal']
    list_filter = ['id_pedido__estado']
    readonly_fields = ['subtotal']
