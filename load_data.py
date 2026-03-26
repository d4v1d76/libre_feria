#!/usr/bin/env python
"""
Script para cargar datos de prueba en Libre_Feria
Ejecutar: python load_data.py
"""

import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth.hashers import make_password
from apps.usuarios.models import Usuario
from apps.catalogo.models import Categoria, Producto

def crear_usuarios():
    print("Creando usuarios...")
    
    usuarios_data = [
        {'email': 'admin@libreferia.cl', 'nombre': 'Admin', 'apellido': 'Principal', 'rol': 'admin', 'password': 'admin123'},
        {'email': 'juan.perez@email.com', 'nombre': 'Juan', 'apellido': 'Pérez', 'rol': 'cliente', 'password': 'admin123'},
        {'email': 'maria.gonzalez@email.com', 'nombre': 'María', 'apellido': 'González', 'rol': 'cliente', 'password': 'admin123'},
        {'email': 'carlos.rodriguez@email.com', 'nombre': 'Carlos', 'apellido': 'Rodríguez', 'rol': 'vendedor', 'password': 'admin123'},
        {'email': 'ana.martinez@email.com', 'nombre': 'Ana', 'apellido': 'Martínez', 'rol': 'vendedor', 'password': 'admin123'},
    ]
    
    for data in usuarios_data:
        usuario, created = Usuario.objects.get_or_create(
            email=data['email'],
            defaults={
                'nombre': data['nombre'],
                'apellido': data['apellido'],
                'rol': data['rol'],
                'password': make_password(data['password']),
            }
        )
        if created:
            print(f"  ✓ Usuario creado: {usuario.email} ({data['rol']})")
        else:
            print(f"  ⚠ Usuario ya existe: {usuario.email}")
    
    print()

def crear_categorias():
    print("Creando categorías...")
    
    categorias_data = [
        {'nombre': 'Tecnología', 'descripcion': 'Productos tecnológicos, gadgets y accesorios electrónicos'},
        {'nombre': 'Hogar', 'descripcion': 'Artículos para el hogar y decoración'},
        {'nombre': 'Deportes', 'descripcion': 'Equipamiento y ropa deportiva'},
        {'nombre': 'Alimentos', 'descripcion': 'Alimentos y bebidas'},
        {'nombre': 'Libros', 'descripcion': 'Libros físicos y digitales'},
        {'nombre': 'Ropa', 'descripcion': 'Vestuario y accesorios de moda'},
        {'nombre': 'Juguetes', 'descripcion': 'Juguetes y juegos para todas las edades'},
        {'nombre': 'Salud', 'descripcion': 'Productos de salud y cuidado personal'},
    ]
    
    for data in categorias_data:
        categoria, created = Categoria.objects.get_or_create(
            nombre=data['nombre'],
            defaults={'descripcion': data['descripcion']}
        )
        if created:
            print(f"  ✓ Categoría creada: {categoria.nombre}")
        else:
            print(f"  ⚠ Categoría ya existe: {categoria.nombre}")
    
    print()

def crear_productos():
    print("Creando productos...")
    
    # Obtener vendedores
    vendedor1 = Usuario.objects.filter(rol='vendedor').first()
    vendedor2 = Usuario.objects.filter(rol='vendedor').last()
    
    if not vendedor1 or not vendedor2:
        print("  ❌ No hay vendedores creados. Ejecuta primero crear_usuarios()")
        return
    
    # Obtener categorías
    categorias = {cat.nombre: cat for cat in Categoria.objects.all()}
    
    productos_data = [
        # Tecnología
        {'nombre': 'Auriculares Bluetooth Pro', 'descripcion': 'Auriculares inalámbricos con cancelación de ruido y 30 horas de batería', 'precio': 79990, 'stock': 50, 'categoria': 'Tecnología'},
        {'nombre': 'Teclado Mecánico RGB', 'descripcion': 'Teclado mecánico gaming con switches azules y retroiluminación RGB', 'precio': 45990, 'stock': 30, 'categoria': 'Tecnología'},
        {'nombre': 'Mouse Gaming Inalámbrico', 'descripcion': 'Mouse ergonómico de alta precisión con 16000 DPI', 'precio': 35990, 'stock': 40, 'categoria': 'Tecnología'},
        
        # Hogar
        {'nombre': 'Lámpara LED de Escritorio', 'descripcion': 'Lámpara ajustable con 5 niveles de brillo y puerto USB', 'precio': 15990, 'stock': 100, 'categoria': 'Hogar'},
        {'nombre': 'Cojín Decorativo Nórdico', 'descripcion': 'Cojín de 45x45cm con diseños nórdicos', 'precio': 8990, 'stock': 200, 'categoria': 'Hogar'},
        
        # Deportes
        {'nombre': 'Mat de Yoga Antideslizante', 'descripcion': 'Mat de 6mm de espesor con superficie antideslizante', 'precio': 19990, 'stock': 70, 'categoria': 'Deportes'},
        {'nombre': 'Pesas Ajustables 5kg', 'descripcion': 'Set de pesas ajustables de 2.5kg a 5kg', 'precio': 34990, 'stock': 45, 'categoria': 'Deportes'},
        
        # Alimentos
        {'nombre': 'Café de Especialidad 500g', 'descripcion': 'Café de origen único, tostado medio', 'precio': 12990, 'stock': 100, 'categoria': 'Alimentos'},
        {'nombre': 'Mix de Frutos Secos 1kg', 'descripcion': 'Mix premium con almendras, nueces, castañas y arándanos', 'precio': 18990, 'stock': 80, 'categoria': 'Alimentos'},
        
        # Libros
        {'nombre': 'Python para Todos', 'descripcion': 'Libro introductorio de programación en Python', 'precio': 24990, 'stock': 60, 'categoria': 'Libros'},
        {'nombre': 'Clean Code', 'descripcion': 'Libro sobre buenas prácticas de programación', 'precio': 32990, 'stock': 40, 'categoria': 'Libros'},
        
        # Ropa
        {'nombre': 'Polera Básica Algodón', 'descripcion': 'Polera 100% algodón, disponible en varios colores', 'precio': 12990, 'stock': 200, 'categoria': 'Ropa'},
        {'nombre': 'Jeans Slim Fit', 'descripcion': 'Jeans de mezclilla stretch, corte slim fit', 'precio': 29990, 'stock': 100, 'categoria': 'Ropa'},
        
        # Juguetes
        {'nombre': 'LEGO Star Wars Millennium Falcon', 'descripcion': 'Set de 1351 piezas para mayores de 16 años', 'precio': 89990, 'stock': 25, 'categoria': 'Juguetes'},
        
        # Salud
        {'nombre': 'Vitamina C 1000mg', 'descripcion': 'Complemento de vitamina C, 60 tabletas', 'precio': 9990, 'stock': 150, 'categoria': 'Salud'},
    ]
    
    for data in productos_data:
        producto, created = Producto.objects.get_or_create(
            nombre=data['nombre'],
            defaults={
                'descripcion': data['descripcion'],
                'precio': data['precio'],
                'stock': data['stock'],
                'categoria': categorias.get(data['categoria']),
                'vendedor': vendedor1 if data['categoria'] in ['Tecnología', 'Hogar', 'Alimentos', 'Juguetes'] else vendedor2,
            }
        )
        if created:
            print(f"  ✓ Producto creado: {producto.nombre} - ${producto.precio}")
        else:
            print(f"  ⚠ Producto ya existe: {producto.nombre}")
    
    print()

def main():
    print("=" * 60)
    print("LIBRE_FERIA - Carga de Datos de Prueba")
    print("=" * 60)
    print()
    
    crear_usuarios()
    crear_categorias()
    crear_productos()
    
    print("=" * 60)
    print("¡Datos cargados exitosamente!")
    print("=" * 60)
    print()
    print("Usuarios de prueba:")
    print("  - admin@libreferia.cl / admin123 (Admin)")
    print("  - juan.perez@email.com / admin123 (Cliente)")
    print("  - carlos.rodriguez@email.com / admin123 (Vendedor)")
    print()
    print("¡Ahora puedes ejecutar: python manage.py runserver")

if __name__ == '__main__':
    main()
