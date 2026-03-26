from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from datetime import timedelta
from apps.catalogo.models import Producto
from apps.pedidos.models import Pedido, DetallePedido
from apps.reviews.models import Resena
from apps.usuarios.models import Usuario


@login_required
def dashboard_vendedor(request):
    """Vista principal del dashboard para vendedores"""
    
    # Verificar que sea vendedor o admin
    if not request.user.es_vendedor() and not request.user.es_admin():
        return render(request, 'dashboard/acceso_denegado.html')
    
    # Filtros de fecha
    dias = request.GET.get('dias', 30)
    fecha_inicio = timezone.now() - timedelta(days=int(dias))
    
    # Productos del vendedor
    productos = request.user.productos_vendidos.filter(activo=True)
    
    # Estadísticas generales
    total_productos = productos.count()
    total_stock = productos.aggregate(Sum('stock'))['stock__sum'] or 0
    stock_critico = productos.filter(stock__lt=5).count()
    
    # Pedidos relacionados con productos del vendedor
    pedidos = Pedido.objects.filter(
        detalles__id_producto__in=productos,
        fecha_pedido__gte=fecha_inicio
    ).distinct()
    
    # Ventas del período
    ventas_periodo = pedidos.count()
    total_vendido = DetallePedido.objects.filter(
        id_pedido__in=pedidos
    ).aggregate(Sum('subtotal'))['subtotal__sum'] or 0
    
    # Calcular ganancias (asumiendo 70% del precio es ganancia)
    ganancias = total_vendido * 0.7
    
    # Productos más vendidos
    productos_mas_vendidos = Producto.objects.filter(
        id__in=productos,
        detalle_pedido__isnull=False
    ).annotate(
        total_vendido=Sum('detalle_pedido__cantidad'),
        total_ingresos=Sum('detalle_pedido__subtotal')
    ).order_by('-total_vendido')[:5]
    
    # Reseñas recientes de productos del vendedor
    resenas_recientes = Resena.objects.filter(
        producto__in=productos,
        aprobada=True
    ).select_related('usuario', 'producto').order_by('-fecha_creacion')[:5]
    
    # Promedio de calificación
    promedio_calificacion = Resena.objects.filter(
        producto__in=productos,
        aprobada=True
    ).aggregate(Avg('calificacion'))['calificacion__avg'] or 0
    
    # Últimos pedidos
    ultimos_pedidos = Pedido.objects.filter(
        detalles__id_producto__in=productos
    ).distinct().order_by('-fecha_pedido')[:10]
    
    # Ventas por día (últimos 7 días)
    ventas_por_dia = []
    for i in range(6, -1, -1):
        fecha = timezone.now() - timedelta(days=i)
        ventas_dia = DetallePedido.objects.filter(
            id_pedido__in=pedidos,
            id_pedido__fecha_pedido__date=fecha.date()
        ).aggregate(Sum('subtotal'))['subtotal__sum'] or 0
        ventas_por_dia.append({
            'fecha': fecha.strftime('%d/%m'),
            'ventas': float(ventas_dia)
        })
    
    context = {
        'total_productos': total_productos,
        'total_stock': total_stock,
        'stock_critico': stock_critico,
        'ventas_periodo': ventas_periodo,
        'total_vendido': total_vendido,
        'ganancias': ganancias,
        'productos_mas_vendidos': productos_mas_vendidos,
        'resenas_recientes': resenas_recientes,
        'promedio_calificacion': promedio_calificacion,
        'ultimos_pedidos': ultimos_pedidos,
        'ventas_por_dia': ventas_por_dia,
        'dias': dias,
    }
    
    return render(request, 'dashboard/vendedor.html', context)


@login_required
def dashboard_admin(request):
    """Vista del dashboard para administradores"""
    
    if not request.user.es_admin():
        return render(request, 'dashboard/acceso_denegado.html')
    
    # Estadísticas generales de la plataforma
    total_usuarios = Usuario.objects.count()
    total_clientes = Usuario.objects.filter(rol='cliente').count()
    total_vendedores = Usuario.objects.filter(rol='vendedor').count()
    
    total_productos = Producto.objects.filter(activo=True).count()
    total_categorias = Producto.objects.filter(activo=True).values('categoria').distinct().count()
    
    # Pedidos
    pedidos_pendientes = Pedido.objects.filter(estado='pendiente').count()
    pedidos_mes = Pedido.objects.filter(
        fecha_pedido__gte=timezone.now() - timedelta(days=30)
    ).count()
    
    # Ventas del mes
    ventas_mes = Pedido.objects.filter(
        fecha_pedido__gte=timezone.now() - timedelta(days=30)
    ).aggregate(Sum('total'))['total__sum'] or 0
    
    # Reseñas pendientes de aprobación
    resenas_pendientes = Resena.objects.filter(aprobada=False).count()
    
    # Top vendedores
    top_vendedores = Usuario.objects.filter(rol='vendedor').annotate(
        total_productos=Count('productos_vendidos'),
        total_ventas=Sum('productos_vendidos__detalle_pedido__subtotal')
    ).order_by('-total_ventas')[:5]
    
    # Productos con stock crítico
    stock_critico = Producto.objects.filter(activo=True, stock__lt=5).count()
    
    context = {
        'total_usuarios': total_usuarios,
        'total_clientes': total_clientes,
        'total_vendedores': total_vendedores,
        'total_productos': total_productos,
        'pedidos_pendientes': pedidos_pendientes,
        'pedidos_mes': pedidos_mes,
        'ventas_mes': ventas_mes,
        'resenas_pendientes': resenas_pendientes,
        'top_vendedores': top_vendedores,
        'stock_critico': stock_critico,
    }
    
    return render(request, 'dashboard/admin.html', context)
