from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.http import HttpResponse
from .models import Producto, Categoria
from .forms import ProductoForm, CategoriaForm
import csv


def inicio(request):
    """Vista de página de inicio"""
    productos_destacados = Producto.objects.filter(activo=True, stock__gt=0)[:6]
    categorias = Categoria.objects.filter(activa=True).annotate(
        num_productos=Count('productos')
    )[:5]
    
    context = {
        'productos_destacados': productos_destacados,
        'categorias': categorias,
    }
    return render(request, 'catalogo/inicio.html', context)


def lista_productos(request):
    """Vista para listar todos los productos activos"""
    productos = Producto.objects.filter(
        activo=True
    ).select_related('categoria', 'vendedor')
    
    # Filtros opcionales
    categoria_id = request.GET.get('categoria')
    if categoria_id:
        productos = productos.filter(categoria_id=categoria_id)
    
    # Filtro por precio
    precio_max = request.GET.get('precio_max')
    if precio_max:
        productos = productos.filter(precio__lte=precio_max)
    
    # Ordenamiento
    orden = request.GET.get('orden', '-fecha_creacion')
    if orden in ['precio', '-precio', 'nombre', '-nombre', 'stock', '-stock']:
        productos = productos.order_by(orden)
    
    context = {
        'productos': productos,
        'categorias': Categoria.objects.filter(activa=True),
    }
    return render(request, 'catalogo/lista_productos.html', context)


def detalle_producto(request, pk):
    """Vista para ver detalle de un producto"""
    producto = get_object_or_404(Producto.objects.select_related('categoria', 'vendedor'), pk=pk)
    productos_relacionados = Producto.objects.filter(
        categoria=producto.categoria,
        activo=True
    ).exclude(pk=pk)[:4]
    
    context = {
        'producto': producto,
        'productos_relacionados': productos_relacionados,
    }
    return render(request, 'catalogo/detalle_producto.html', context)


@login_required
def crear_producto(request):
    """Vista para crear un nuevo producto (solo vendedores y admin)"""
    if not request.user.es_vendedor() and not request.user.es_admin():
        messages.error(request, 'No tienes permisos para crear productos.')
        return redirect('inicio')
    
    if request.method == 'POST':
        form = ProductoForm(request.POST)
        if form.is_valid():
            producto = form.save(commit=False)
            producto.vendedor = request.user
            producto.save()
            messages.success(request, 'Producto creado exitosamente.')
            return redirect('detalle_producto', pk=producto.pk)
    else:
        form = ProductoForm()
    
    return render(request, 'catalogo/formulario_producto.html', {'form': form, 'titulo': 'Crear Producto'})


@login_required
def editar_producto(request, pk):
    """Vista para editar un producto"""
    producto = get_object_or_404(Producto, pk=pk)
    
    # Verificar permisos
    if not request.user.es_admin() and producto.vendedor != request.user:
        messages.error(request, 'No tienes permisos para editar este producto.')
        return redirect('detalle_producto', pk=pk)
    
    if request.method == 'POST':
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto actualizado exitosamente.')
            return redirect('detalle_producto', pk=producto.pk)
    else:
        form = ProductoForm(instance=producto)
    
    return render(request, 'catalogo/formulario_producto.html', {'form': form, 'titulo': 'Editar Producto'})


@login_required
def eliminar_producto(request, pk):
    """Vista para eliminar un producto (soft delete)"""
    producto = get_object_or_404(Producto, pk=pk)
    
    # Verificar permisos
    if not request.user.es_admin() and producto.vendedor != request.user:
        messages.error(request, 'No tienes permisos para eliminar este producto.')
        return redirect('detalle_producto', pk=pk)
    
    if request.method == 'POST':
        producto.activo = False
        producto.save()
        messages.success(request, 'Producto eliminado exitosamente.')
        return redirect('lista_productos')
    
    return render(request, 'catalogo/confirmar_eliminacion.html', {'producto': producto})


def lista_categorias(request):
    """Vista para listar todas las categorías"""
    categorias = Categoria.objects.filter(activa=True).annotate(
        num_productos=Count('productos')
    )
    return render(request, 'catalogo/lista_categorias.html', {'categorias': categorias})


def productos_por_categoria(request, pk):
    """Vista para mostrar productos de una categoría específica"""
    categoria = get_object_or_404(Categoria, pk=pk)
    productos = Producto.objects.filter(categoria=categoria, activo=True)
    
    context = {
        'categoria': categoria,
        'productos': productos,
    }
    return render(request, 'catalogo/productos_por_categoria.html', context)


def buscar_productos(request):
    """Vista para buscar productos por nombre o descripción"""
    query = request.GET.get('q', '').strip()
    productos = None
    
    if query:
        productos = Producto.objects.filter(
            Q(nombre__icontains=query) |
            Q(descripcion__icontains=query) |
            Q(categoria__nombre__icontains=query),
            activo=True
        ).select_related('categoria')
    
    context = {
        'query': query,
        'productos': productos,
    }
    return render(request, 'catalogo/busqueda.html', context)


@login_required
def exportar_pedidos_csv(request):
    """Vista para exportar pedidos a CSV (vendedores/admin)"""
    
    if not request.user.es_vendedor() and not request.user.es_admin():
        messages.error(request, 'No tienes permisos para exportar pedidos.')
        return redirect('inicio')
    
    # Obtener productos del vendedor
    if request.user.es_admin():
        productos = Producto.objects.filter(activo=True)
    else:
        productos = request.user.productos_vendidos.filter(activo=True)
    
    # Crear respuesta HTTP con CSV
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="pedidos_export.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Fecha', 'Número Pedido', 'Cliente', 'Producto', 'Cantidad', 'Precio Unit.', 'Subtotal'])
    
    # Obtener detalles de pedidos
    from apps.pedidos.models import DetallePedido
    detalles = DetallePedido.objects.filter(
        id_producto__in=productos,
        id_pedido__estado__in=['confirmado', 'enviado', 'entregado']
    ).select_related(
        'id_pedido', 'id_producto', 'id_pedido__id_usuario'
    ).order_by('-id_pedido__fecha_pedido')
    
    for detalle in detalles:
        writer.writerow([
            detalle.id_pedido.fecha_pedido.strftime('%d/%m/%Y'),
            detalle.id_pedido.numero_pedido,
            detalle.id_pedido.id_usuario.get_full_name(),
            detalle.id_producto.nombre,
            detalle.cantidad,
            f"${detalle.precio_unitario}",
            f"${detalle.subtotal}"
        ])
    
    return response
