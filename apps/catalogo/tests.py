"""
Tests para la app de Catálogo
"""

from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from apps.catalogo.models import Categoria, Producto

Usuario = get_user_model()


class CategoriaModelTest(TestCase):
    """Tests para el modelo Categoria"""
    
    def setUp(self):
        self.categoria = Categoria.objects.create(
            nombre='Test Categoría',
            descripcion='Descripción de test'
        )
    
    def test_crear_categoria(self):
        """Test para crear una categoría"""
        self.assertEqual(self.categoria.nombre, 'Test Categoría')
        self.assertEqual(self.categoria.descripcion, 'Descripción de test')
        self.assertTrue(self.categoria.activa)
    
    def test_categoria_str(self):
        """Test para el método __str__"""
        self.assertEqual(str(self.categoria), 'Test Categoría')
    
    def test_categoria_nombre_unico(self):
        """Test que el nombre de categoría es único"""
        with self.assertRaises(Exception):
            Categoria.objects.create(
                nombre='Test Categoría',
                descripcion='Otra descripción'
            )
    
    def test_cantidad_productos(self):
        """Test para contar productos de una categoría"""
        usuario = Usuario.objects.create_user(
            email='vendedor@test.com',
            password='test123',
            nombre='Vendedor',
            apellido='Test',
            rol='vendedor'
        )
        
        Producto.objects.create(
            nombre='Producto 1',
            descripcion='Desc 1',
            precio=100,
            stock=10,
            categoria=self.categoria,
            vendedor=usuario
        )
        
        self.assertEqual(self.categoria.cantidad_productos(), 1)


class ProductoModelTest(TestCase):
    """Tests para el modelo Producto"""
    
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email='vendedor@test.com',
            password='test123',
            nombre='Vendedor',
            apellido='Test',
            rol='vendedor'
        )
        
        self.categoria = Categoria.objects.create(
            nombre='Test Categoría',
            descripcion='Descripción'
        )
        
        self.producto = Producto.objects.create(
            nombre='Producto Test',
            descripcion='Descripción del producto',
            precio=99.99,
            stock=50,
            categoria=self.categoria,
            vendedor=self.usuario
        )
    
    def test_crear_producto(self):
        """Test para crear un producto"""
        self.assertEqual(self.producto.nombre, 'Producto Test')
        self.assertEqual(self.producto.precio, 99.99)
        self.assertEqual(self.producto.stock, 50)
        self.assertTrue(self.producto.activo)
    
    def test_producto_str(self):
        """Test para el método __str__"""
        self.assertEqual(str(self.producto), f'Producto Test - ${self.producto.precio}')
    
    def test_precio_positivo(self):
        """Test que el precio es positivo"""
        with self.assertRaises(Exception):
            Producto.objects.create(
                nombre='Producto Invalido',
                descripcion='Desc',
                precio=-10,
                stock=10,
                categoria=self.categoria,
                vendedor=self.usuario
            )
    
    def test_en_stock(self):
        """Test para verificar si hay stock"""
        self.assertTrue(self.producto.en_stock())
        
        self.producto.stock = 0
        self.producto.save()
        self.assertFalse(self.producto.en_stock())
    
    def test_stock_critico(self):
        """Test para verificar stock crítico"""
        self.assertFalse(self.producto.stock_critico())
        
        self.producto.stock = 3
        self.producto.save()
        self.assertTrue(self.producto.stock_critico())


class CatalogoVistasTest(TestCase):
    """Tests para las vistas del catálogo"""
    
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            email='vendedor@test.com',
            password='test123',
            nombre='Vendedor',
            apellido='Test',
            rol='vendedor'
        )
        
        self.categoria = Categoria.objects.create(
            nombre='Test Categoría',
            descripcion='Descripción'
        )
        
        self.producto = Producto.objects.create(
            nombre='Producto Test',
            descripcion='Descripción del producto',
            precio=99.99,
            stock=50,
            categoria=self.categoria,
            vendedor=self.usuario
        )
    
    def test_inicio(self):
        """Test para la vista de inicio"""
        response = self.client.get(reverse('inicio'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogo/inicio.html')
    
    def test_lista_productos(self):
        """Test para la vista de lista de productos"""
        response = self.client.get(reverse('lista_productos'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogo/lista_productos.html')
        self.assertIn(self.producto, response.context['productos'])
    
    def test_detalle_producto(self):
        """Test para la vista de detalle de producto"""
        response = self.client.get(reverse('detalle_producto', args=[self.producto.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogo/detalle_producto.html')
        self.assertEqual(response.context['producto'], self.producto)
    
    def test_lista_categorias(self):
        """Test para la vista de lista de categorías"""
        response = self.client.get(reverse('lista_categorias'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'catalogo/lista_categorias.html')
        self.assertIn(self.categoria, response.context['categorias'])
    
    def test_buscar_productos(self):
        """Test para la vista de búsqueda"""
        response = self.client.get(reverse('buscar_productos'), {'q': 'Producto'})
        self.assertEqual(response.status_code, 200)
        self.assertIn(self.producto, response.context['productos'])
    
    def test_buscar_productos_sin_resultados(self):
        """Test para búsqueda sin resultados"""
        response = self.client.get(reverse('buscar_productos'), {'q': 'XYZ123'})
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['productos'])
