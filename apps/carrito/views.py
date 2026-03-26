from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from .models import Carrito, CarritoItem
from apps.catalogo.models import Producto


def obtener_o_crear_carrito(request):
    """
    Función auxiliar para obtener o crear un carrito
    Para usuarios autenticados: usa el usuario
    Para usuarios anónimos: usa la sesión
    """
    if request.user.is_authenticated:
        carrito, creado = Carrito.objects.get_or_create(
            id_usuario=request.user,
            activo=True
        )
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        
        carrito, creado = Carrito.objects.get_or_create(
            session_key=session_key,
            defaults={'activo': True}
        )
    
    return carrito


def ver_carrito(request):
    """Vista para ver el contenido del carrito"""
    carrito = obtener_o_crear_carrito(request)
    items = carrito.carritoitem_set.select_related('id_producto').all()
    
    total = carrito.obtener_total()
    cantidad_items = carrito.obtener_cantidad_items()
    
    context = {
        'carrito': carrito,
        'items': items,
        'total': total,
        'cantidad_items': cantidad_items,
    }
    return render(request, 'carrito/ver_carrito.html', context)


def agregar_al_carrito(request, producto_id):
    """Vista para agregar un producto al carrito"""
    producto = get_object_or_404(Producto, pk=producto_id, activo=True)
    
    if request.method == 'POST':
        cantidad = int(request.POST.get('cantidad', 1))
        
        # Verificar stock
        if cantidad > producto.stock:
            messages.error(request, f'Stock insuficiente. Solo hay {producto.stock} unidades disponibles.')
            return redirect('detalle_producto', pk=producto_id)
        
        carrito = obtener_o_crear_carrito(request)
        
        # Buscar si el producto ya está en el carrito
        item, creado = CarritoItem.objects.get_or_create(
            id_carrito=carrito,
            id_producto=producto,
            defaults={'cantidad': cantidad}
        )
        
        if not creado:
            # Si ya existe, actualizar cantidad
            nueva_cantidad = item.cantidad + cantidad
            if nueva_cantidad > producto.stock:
                messages.error(request, f'Stock insuficiente. Máximo {producto.stock} unidades.')
                return redirect('ver_carrito')
            item.cantidad = nueva_cantidad
            item.save()
            messages.success(request, f'Se actualizó la cantidad de "{producto.nombre}" en el carrito.')
        else:
            messages.success(request, f'"{producto.nombre}" agregado al carrito.')
        
        return redirect('ver_carrito')
    
    # Si es GET, mostrar formulario
    from .forms import AgregarAlCarritoForm
    form = AgregarAlCarritoForm(producto=producto)
    
    context = {
        'producto': producto,
        'form': form,
    }
    return render(request, 'carrito/agregar_al_carrito.html', context)


def eliminar_del_carrito(request, item_id):
    """Vista para eliminar un item del carrito"""
    item = get_object_or_404(CarritoItem, pk=item_id)
    
    if request.method == 'POST':
        producto_nombre = item.id_producto.nombre
        item.delete()
        messages.success(request, f'"{producto_nombre}" eliminado del carrito.')
        return redirect('ver_carrito')
    
    context = {'item': item}
    return render(request, 'carrito/confirmar_eliminacion.html', context)


def actualizar_carrito(request, item_id):
    """Vista para actualizar la cantidad de un item"""
    item = get_object_or_404(CarritoItem, pk=item_id)
    
    if request.method == 'POST':
        cantidad = int(request.POST.get('cantidad', 1))
        
        if cantidad <= 0:
            messages.error(request, 'La cantidad debe ser mayor a 0.')
            return redirect('ver_carrito')
        
        if cantidad > item.id_producto.stock:
            messages.error(request, f'Stock insuficiente. Máximo {item.id_producto.stock} unidades.')
            return redirect('ver_carrito')
        
        item.cantidad = cantidad
        item.save()
        messages.success(request, 'Carrito actualizado exitosamente.')
        return redirect('ver_carrito')
    
    context = {'item': item}
    return render(request, 'carrito/actualizar_carrito.html', context)


def vaciar_carrito(request):
    """Vista para vaciar completamente el carrito"""
    if request.method == 'POST':
        carrito = obtener_o_crear_carrito(request)
        carrito.carritoitem_set.all().delete()
        messages.success(request, 'El carrito ha sido vaciado.')
        return redirect('inicio')
    
    return redirect('ver_carrito')
