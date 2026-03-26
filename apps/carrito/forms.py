from django import forms
from .models import Carrito, CarritoItem


class AgregarAlCarritoForm(forms.Form):
    """Formulario para agregar productos al carrito"""
    cantidad = forms.IntegerField(
        min_value=1,
        initial=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1',
            'value': '1'
        })
    )
    
    def __init__(self, *args, **kwargs):
        producto = kwargs.pop('producto', None)
        super().__init__(*args, **kwargs)
        if producto:
            max_stock = producto.stock if producto.stock > 0 else 1
            self.fields['cantidad'] = forms.IntegerField(
                min_value=1,
                max_value=max_stock,
                initial=1,
                widget=forms.NumberInput(attrs={
                    'class': 'form-control',
                    'min': '1',
                    'max': str(max_stock),
                    'value': '1'
                })
            )


class ActualizarCarritoForm(forms.Form):
    """Formulario para actualizar cantidad de items en el carrito"""
    cantidad = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'min': '1'
        })
    )
