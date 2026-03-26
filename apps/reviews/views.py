from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
from apps.catalogo.models import Producto
from .models import Resena, RespuestaResena
from .forms import ResenaForm, RespuestaResenaForm


def crear_resena(request, producto_id):
    """Vista para crear una reseña de producto"""
    producto = get_object_or_404(Producto, pk=producto_id, activo=True)
    
    if not request.user.is_authenticated:
        messages.error(request, 'Debes iniciar sesión para dejar una reseña.')
        return redirect('login')
    
    # Verificar si el usuario ya compró el producto
    pedido_compra = request.user.pedidos.filter(
        detalles__id_producto=producto,
        estado__in=['entregado', 'confirmado']
    ).exists()
    
    if not pedido_compra and not request.user.es_admin():
        messages.error(request, 'Solo puedes dejar reseñas de productos que has comprado.')
        return redirect('detalle_producto', pk=producto_id)
    
    # Verificar si ya existe una reseña
    if Resena.objects.filter(producto=producto, usuario=request.user).exists():
        messages.error(request, 'Ya has dejado una reseña para este producto.')
        return redirect('detalle_producto', pk=producto_id)
    
    if request.method == 'POST':
        form = ResenaForm(request.POST)
        if form.is_valid():
            resena = form.save(commit=False)
            resena.producto = producto
            resena.usuario = request.user
            # Auto-aprobar si es admin
            resena.aprobada = request.user.es_admin()
            resena.save()
            
            messages.success(request, '¡Gracias por tu reseña!')
            return redirect('detalle_producto', pk=producto_id)
    else:
        form = ResenaForm()
    
    context = {
        'producto': producto,
        'form': form,
    }
    return render(request, 'reviews/crear_resena.html', context)


def marcar_util(request, resena_id):
    """Vista para marcar una reseña como útil"""
    resena = get_object_or_404(Resena, pk=resena_id)
    
    if request.method == 'POST':
        resena.util += 1
        resena.save()
        messages.success(request, 'Reseña marcada como útil.')
    
    # Redirigir de vuelta al producto
    return redirect('detalle_producto', pk=resena.producto.pk)


@login_required
def aprobar_resena(request, resena_id):
    """Vista para aprobar reseñas (solo admin)"""
    if not request.user.es_admin():
        messages.error(request, 'No tienes permisos para aprobar reseñas.')
        return redirect('inicio')
    
    resena = get_object_or_404(Resena, pk=resena_id)
    resena.aprobada = True
    resena.save()
    
    messages.success(request, 'Reseña aprobada.')
    return redirect('detalle_producto', pk=resena.producto.pk)


@login_required
def responder_resena(request, resena_id):
    """Vista para responder a una reseña (vendedores)"""
    resena = get_object_or_404(Resena, pk=resena_id)
    
    # Verificar que el usuario es el vendedor del producto
    if not request.user.es_vendedor() and resena.producto.vendedor != request.user:
        messages.error(request, 'No tienes permisos para responder esta reseña.')
        return redirect('inicio')
    
    if request.method == 'POST':
        form = RespuestaResenaForm(request.POST)
        if form.is_valid():
            respuesta = form.save(commit=False)
            respuesta.resena = resena
            respuesta.vendedor = request.user
            respuesta.save()
            
            messages.success(request, 'Respuesta publicada.')
            return redirect('detalle_producto', pk=resena.producto.pk)
    else:
        form = RespuestaResenaForm()
    
    context = {
        'resena': resena,
        'form': form,
    }
    return render(request, 'reviews/responder_resena.html', context)


def get_resenas_producto(producto):
    """Función auxiliar para obtener reseñas de un producto"""
    return Resena.objects.filter(
        producto=producto,
        aprobada=True
    ).select_related('usuario').prefetch_related('respuestas')
