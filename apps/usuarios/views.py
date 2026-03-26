from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Usuario
from .forms import RegistroForm, LoginForm, PerfilForm, AvatarForm


def registro(request):
    """Vista para registro de nuevos usuarios"""
    if request.user.is_authenticated:
        return redirect('inicio')
    
    if request.method == 'POST':
        form = RegistroForm(request.POST)
        if form.is_valid():
            usuario = form.save()
            login(request, usuario)
            messages.success(request, f'¡Bienvenido/a {usuario.nombre}! Tu cuenta ha sido creada.')
            return redirect('inicio')
    else:
        form = RegistroForm()
    
    return render(request, 'usuarios/registro.html', {'form': form})


def login_usuario(request):
    """Vista para login de usuarios"""
    if request.user.is_authenticated:
        return redirect('inicio')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            email = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            usuario = authenticate(email=email, password=password)
            
            if usuario is not None:
                login(request, usuario)
                messages.success(request, f'¡Hola {usuario.nombre}! Has iniciado sesión.')
                return redirect('inicio')
    else:
        form = LoginForm()
    
    return render(request, 'usuarios/login.html', {'form': form})


def logout_usuario(request):
    """Vista para logout de usuarios"""
    logout(request)
    messages.info(request, 'Has cerrado sesión correctamente.')
    return redirect('inicio')


@login_required
def perfil(request):
    """Vista para ver el perfil del usuario"""
    return render(request, 'usuarios/perfil.html', {'usuario': request.user})


@login_required
def editar_perfil(request):
    """Vista para editar el perfil del usuario"""
    if request.method == 'POST':
        form = PerfilForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tu perfil ha sido actualizado.')
            return redirect('perfil')
    else:
        form = PerfilForm(instance=request.user)
    
    return render(request, 'usuarios/editar_perfil.html', {'form': form})


@login_required
def cambiar_avatar(request):
    """Vista para cambiar el avatar del usuario"""
    if request.method == 'POST':
        form = AvatarForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Tu avatar ha sido actualizado.')
            return redirect('perfil')
    else:
        form = AvatarForm(instance=request.user)
    
    return render(request, 'usuarios/cambiar_avatar.html', {'form': form})
