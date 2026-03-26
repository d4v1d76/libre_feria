from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from .models import Pedido, DetallePedido
from apps.carrito.models import Carrito, CarritoItem
from apps.carrito.views import obtener_o_crear_carrito
from .forms import CrearPedidoForm


@login_required
def lista_pedidos(request):
    """Vista para listar los pedidos del usuario"""
    if request.user.es_admin():
        # Admin ve todos los pedidos
        pedidos = Pedido.objects.all().select_related('id_usuario')
    else:
        # Usuario solo ve sus pedidos
        pedidos = Pedido.objects.filter(id_usuario=request.user)
    
    context = {'pedidos': pedidos}
    return render(request, 'pedidos/lista_pedidos.html', context)


@login_required
def detalle_pedido(request, pk):
    """Vista para ver el detalle de un pedido"""
    pedido = get_object_or_404(Pedido.objects.select_related('id_usuario'), pk=pk)
    
    # Verificar permisos
    if not request.user.es_admin() and pedido.id_usuario != request.user:
        messages.error(request, 'No tienes permisos para ver este pedido.')
        return redirect('lista_pedidos')
    
    detalles = pedido.detalles.select_related('id_producto').all()
    
    context = {
        'pedido': pedido,
        'detalles': detalles,
    }
    return render(request, 'pedidos/detalle_pedido.html', context)


@login_required
def crear_pedido(request):
    """Vista para crear un pedido desde el carrito"""
    carrito = obtener_o_crear_carrito(request)
    items = carrito.carritoitem_set.select_related('id_producto').all()
    
    # Verificar que el carrito no esté vacío
    if carrito.esta_vacio():
        messages.error(request, 'Tu carrito está vacío. Agrega productos antes de continuar.')
        return redirect('lista_productos')
    
    # Verificar stock de todos los items
    for item in items:
        if not item.hay_stock_disponible():
            messages.error(request, f'Stock insuficiente para "{item.id_producto.nombre}".')
            return redirect('ver_carrito')
    
    if request.method == 'POST':
        form = CrearPedidoForm(request.POST)
        if form.is_valid():
            # Usar transacción para garantizar integridad
            with transaction.atomic():
                # Crear el pedido
                pedido = Pedido.objects.create(
                    id_usuario=request.user,
                    total=carrito.obtener_total(),
                    direccion_envio=form.cleaned_data['direccion_envio'],
                    estado='pendiente'
                )
                
                # Crear los detalles y actualizar stock
                for item in items:
                    DetallePedido.objects.create(
                        id_pedido=pedido,
                        id_producto=item.id_producto,
                        cantidad=item.cantidad,
                        precio_unitario=item.id_producto.precio
                    )
                    
                    # Actualizar stock
                    item.id_producto.stock -= item.cantidad
                    item.id_producto.save()
                
                # Vaciar el carrito
                carrito.carritoitem_set.all().delete()
            
            messages.success(request, f'¡Pedido creado exitosamente! Número: {pedido.numero_pedido}')
            return redirect('detalle_pedido', pk=pedido.pk)
    else:
        form = CrearPedidoForm()
    
    # Calcular total
    total = carrito.obtener_total()
    
    context = {
        'form': form,
        'items': items,
        'total': total,
    }
    return render(request, 'pedidos/crear_pedido.html', context)


@login_required
def cancelar_pedido(request, pk):
    """Vista para cancelar un pedido (solo si está pendiente o confirmado)"""
    pedido = get_object_or_404(Pedido, pk=pk)
    
    # Verificar permisos
    if not request.user.es_admin() and pedido.id_usuario != request.user:
        messages.error(request, 'No tienes permisos para cancelar este pedido.')
        return redirect('lista_pedidos')
    
    # Verificar estado
    if pedido.estado not in ['pendiente', 'confirmado']:
        messages.error(request, 'No se puede cancelar un pedido que ya fue enviado o entregado.')
        return redirect('detalle_pedido', pk=pk)
    
    if request.method == 'POST':
        if pedido.cancelar_pedido():
            messages.success(request, 'Pedido cancelado exitosamente.')
        else:
            messages.error(request, 'No se pudo cancelar el pedido.')
        return redirect('lista_pedidos')
    
    context = {'pedido': pedido}
    return render(request, 'pedidos/confirmar_cancelacion.html', context)


@login_required
def actualizar_estado_pedido(request, pk):
    """Vista para actualizar el estado de un pedido (solo admin)"""
    if not request.user.es_admin():
        messages.error(request, 'Acceso denegado.')
        return redirect('inicio')
    
    pedido = get_object_or_404(Pedido, pk=pk)
    
    if request.method == 'POST':
        nuevo_estado = request.POST.get('estado')
        if nuevo_estado in dict(Pedido.ESTADOS):
            pedido.estado = nuevo_estado
            pedido.save()
            messages.success(request, f'Estado del pedido actualizado a: {pedido.get_estado_display()}')
        else:
            messages.error(request, 'Estado inválido.')
        return redirect('detalle_pedido', pk=pk)
    
    context = {'pedido': pedido}
    return render(request, 'pedidos/actualizar_estado.html', context)
