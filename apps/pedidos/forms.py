from django import forms
from .models import Pedido, DetallePedido


class CrearPedidoForm(forms.Form):
    """Formulario para crear un pedido desde el carrito"""
    direccion_envio = forms.CharField(
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Ingresa tu dirección de envío completa'
        }),
        label='Dirección de Envío'
    )
    
    aceptar_terminos = forms.BooleanField(
        required=True,
        widget=forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        label='Acepto los términos y condiciones'
    )


class ActualizarEstadoPedidoForm(forms.ModelForm):
    """Formulario para actualizar el estado de un pedido (admin)"""
    
    class Meta:
        model = Pedido
        fields = ['estado', 'direccion_envio']
        widgets = {
            'estado': forms.Select(attrs={'class': 'form-control'}),
            'direccion_envio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
