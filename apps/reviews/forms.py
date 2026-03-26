from django import forms
from .models import Resena, RespuestaResena


class ResenaForm(forms.ModelForm):
    """Formulario para crear reseñas"""
    
    class Meta:
        model = Resena
        fields = ['calificacion', 'titulo', 'comentario']
        widgets = {
            'calificacion': forms.Select(attrs={'class': 'form-control'}),
            'titulo': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Título de tu reseña'
            }),
            'comentario': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Cuéntanos tu experiencia con este producto...'
            }),
        }
    
    def clean_calificacion(self):
        calificacion = self.cleaned_data.get('calificacion')
        if calificacion and (calificacion < 1 or calificacion > 5):
            raise forms.ValidationError('La calificación debe estar entre 1 y 5')
        return calificacion


class RespuestaResenaForm(forms.ModelForm):
    """Formulario para responder reseñas (vendedores)"""
    
    class Meta:
        model = RespuestaResena
        fields = ['respuesta']
        widgets = {
            'respuesta': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Responde a esta reseña...'
            }),
        }


class ResenaUtilForm(forms.Form):
    """Formulario para marcar reseña como útil"""
    util = forms.BooleanField(required=False)
