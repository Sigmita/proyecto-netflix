from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Usuario, Pelicula, Serie, Suscripcion, Calificacion, Visualizacion
from datetime import timedelta, date
from django.contrib.auth.hashers import make_password, check_password

# --- INICIO Y AUTENTICACIÓN ---
def inicio(request):
    return render(request, 'inicio.html')

def registro(request):
    if request.method == 'POST':
        nombre = request.POST['nombre']
        apellido = request.POST['apellido']
        email = request.POST['email']
        pwd = make_password(request.POST['password']) # Encriptar
        
        if Usuario.objects.filter(email=email).exists():
            messages.error(request, "El correo ya existe")
        else:
            Usuario.objects.create(nombre=nombre, apellido=apellido, email=email, password=pwd)
            messages.success(request, "Usuario creado. Inicia sesión.")
            return redirect('login')
    return render(request, 'registro.html')

def login_view(request):
    if request.method == 'POST':
        email = request.POST['email']
        pwd = request.POST['password']
        try:
            usuario = Usuario.objects.get(email=email)
            if check_password(pwd, usuario.password):
                # Crear Sesión manual
                request.session['id_usuario'] = usuario.id_usuario
                request.session['nombre'] = usuario.nombre
                request.session['rol'] = usuario.rol
                request.session['tipo_membresia'] = usuario.tipo_membresia
                
                if usuario.rol == 'admin':
                    return redirect('admin_dashboard')
                else:
                    return redirect('catalogo')
            else:
                messages.error(request, "Contraseña incorrecta")
        except Usuario.DoesNotExist:
            messages.error(request, "Usuario no encontrado")
    return render(request, 'login.html')

def logout_view(request):
    request.session.flush()
    return redirect('inicio')

# --- SECCIÓN ADMIN ---
def admin_dashboard(request):
    if request.session.get('rol') != 'admin': return redirect('login')
    peliculas = Pelicula.objects.all()
    series = Serie.objects.all()
    return render(request, 'admin/dashboard.html', {'peliculas': peliculas, 'series': series})

def agregar_pelicula(request):
    if request.session.get('rol') != 'admin': return redirect('login')
    if request.method == 'POST':
        Pelicula.objects.create(
            titulo=request.POST['titulo'],
            ano_lanzamiento=request.POST['ano'],
            genero=request.POST['genero'],
            clasificacion_edad=request.POST['clasificacion'],
            duracion_minutos=request.POST['duracion'],
            imagen=request.POST['imagen']
        )
        return redirect('admin_dashboard')
    return render(request, 'admin/agregar_pelicula.html')

def borrar_pelicula(request, id):
    if request.session.get('rol') != 'admin': return redirect('login')
    pelicula = get_object_or_404(Pelicula, id_pelicula=id)
    pelicula.delete()
    return redirect('admin_dashboard')

def ver_pelicula_admin(request, id):
    if request.session.get('rol') != 'admin': return redirect('login')
    pelicula = get_object_or_404(Pelicula, id_pelicula=id)
    return render(request, 'admin/ver_pelicula.html', {'pelicula': pelicula})

def agregar_serie(request):
    if request.session.get('rol') != 'admin': return redirect('login')
    if request.method == 'POST':
        Serie.objects.create(
            titulo=request.POST['titulo'],
            ano_lanzamiento=request.POST['ano'],
            genero=request.POST['genero'],
            clasificacion_edad=request.POST['clasificacion'],
            temporadas=request.POST['temporadas'],
            episodios_totales=request.POST['episodios'],
            imagen=request.POST['imagen']
        )
        messages.success(request, "Serie agregada correctamente.")
        return redirect('admin_dashboard')
    return render(request, 'admin/agregar_serie.html')

def editar_serie(request, id):
    if request.session.get('rol') != 'admin': return redirect('login')

    serie = get_object_or_404(Serie, id_serie=id)

    if request.method == 'POST':
        serie.titulo = request.POST['titulo']
        serie.ano_lanzamiento = request.POST['ano']
        serie.genero = request.POST['genero']
        serie.clasificacion_edad = request.POST['clasificacion']
        serie.temporadas = request.POST['temporadas']
        serie.episodios_totales = request.POST['episodios']
        serie.imagen = request.POST['imagen']
        serie.save()
        messages.success(request, "Serie actualizada correctamente.")
        return redirect('admin_dashboard')

    return render(request, 'admin/editar_serie.html', {'s': serie})

def ver_serie_admin(request, id):
    if request.session.get('rol') != 'admin': return redirect('login')
    serie = get_object_or_404(Serie, id_serie=id)
    return render(request, 'admin/ver_serie.html', {'serie': serie})

def borrar_serie(request, id):
    if request.session.get('rol') != 'admin': return redirect('login')
    serie = get_object_or_404(Serie, id_serie=id)
    serie.delete()
    messages.success(request, "Serie eliminada correctamente.")
    return redirect('admin_dashboard')

def ver_usuarios(request):
    if request.session.get('rol') != 'admin': return redirect('login')
    usuarios = Usuario.objects.all()
    return render(request, 'admin/usuarios.html', {'usuarios': usuarios})

def reporte_visualizaciones(request):
    if request.session.get('rol') != 'admin': return redirect('login')
    vistas = Visualizacion.objects.select_related('usuario', 'pelicula', 'serie').all()
    return render(request, 'admin/visualizaciones.html', {'vistas': vistas})

# --- SECCIÓN USUARIO ---
# ... (Mantén los imports y la sección de Autenticación y Admin igual) ...

# --- SECCIÓN USUARIO ---

def catalogo(request):
    if 'id_usuario' not in request.session: return redirect('login')

    # Obtenemos al usuario para saber su membresía
    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])

    # Géneros excluidos (solo mantener Comedia, Terror, Ciencia Ficción y Romance)
    generos_excluidos = ['Acción', 'Aventura', 'Drama', 'Animación', 'Documental', 'Fantasía', 'Misterio', 'Thriller', 'Western', 'Biográfico', 'Musical']

    # Filtrar películas y series excluyendo los géneros no deseados
    peliculas = Pelicula.objects.exclude(genero__in=generos_excluidos)
    series = Serie.objects.exclude(genero__in=generos_excluidos)

    # Verificamos membresía activa
    membresia_activa = (
        usuario.tipo_membresia in ['Estandar', 'Premium'] and
        Suscripcion.objects.filter(usuario=usuario, fecha_fin__gte=date.today()).exists()
    )

    # Determinamos qué contenido mostrar basado en el plan
    puede_ver_peliculas = membresia_activa
    puede_ver_series = membresia_activa and usuario.tipo_membresia == 'Premium'

    return render(request, 'usuario/catalogo.html', {
        'peliculas': peliculas,
        'series': series,
        'membresia_activa': membresia_activa,
        'puede_ver_peliculas': puede_ver_peliculas,
        'puede_ver_series': puede_ver_series,
        'tipo_membresia': usuario.tipo_membresia
    })

def ver_pelicula_accion(request, id_pelicula):
    """Esta función simula ver la película y registra la visualización para el Admin"""
    if 'id_usuario' not in request.session: return redirect('login')

    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])

    # 1. VALIDACIÓN DE MEMBRESÍA
    if usuario.tipo_membresia not in ['Basico', 'Premium']:
        messages.warning(request, "⚠️ Acceso denegado. Necesitas una Membresía activa para ver películas.")
        return redirect('comprar_membresia') # Redirige a pagar

    # 2. SI TIENE MEMBRESÍA:
    pelicula = get_object_or_404(Pelicula, id_pelicula=id_pelicula)

    # 3. GUARDAR EL REPORTE PARA EL ADMIN (Tabla Visualizaciones)
    # Simulamos que vio el 10% al iniciar
    Visualizacion.objects.create(
        usuario=usuario,
        pelicula=pelicula,
        serie=None,
        tipo_contenido="Pelicula",
        progreso_porcentaje=10.00
    )

    # Renderizamos una pantalla de "Player" simulado
    return render(request, 'usuario/player.html', {'pelicula': pelicula})

def ver_serie_accion(request, id_serie):
    """Esta función simula ver la serie y registra la visualización para el Admin"""
    if 'id_usuario' not in request.session: return redirect('login')

    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])

    # 1. VALIDACIÓN DE MEMBRESÍA PREMIUM
    if usuario.tipo_membresia != 'Premium':
        messages.warning(request, "⚠️ Acceso denegado. Necesitas una Membresía Premium para ver series.")
        return redirect('comprar_membresia') # Redirige a pagar

    # 2. SI TIENE MEMBRESÍA PREMIUM:
    serie = get_object_or_404(Serie, id_serie=id_serie)

    # 3. GUARDAR EL REPORTE PARA EL ADMIN (Tabla Visualizaciones)
    # Simulamos que vio el 10% al iniciar
    Visualizacion.objects.create(
        usuario=usuario,
        pelicula=None,
        serie=serie,
        tipo_contenido="Serie",
        progreso_porcentaje=10.00
    )

    # Renderizamos una pantalla de "Player" simulado
    return render(request, 'usuario/player.html', {'serie': serie})

def agregar_favorito_pelicula(request, id_pelicula):
    if 'id_usuario' not in request.session: return redirect('login')

    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])

    # 1. VALIDACIÓN DE MEMBRESÍA ACTIVA
    membresia_activa = (
        usuario.tipo_membresia in ['Estandar', 'Premium'] and
        Suscripcion.objects.filter(usuario=usuario, fecha_fin__gte=date.today()).exists()
    )

    if not membresia_activa:
        messages.warning(request, "🔒 Compra una membresía para crear tu lista de favoritos.")
        return redirect('comprar_membresia')

    pelicula = Pelicula.objects.get(id_pelicula=id_pelicula)

    # Evitar duplicados
    existe = Calificacion.objects.filter(
        usuario=usuario,
        pelicula=pelicula,
        es_favorito=True
    ).exists()

    if not existe:
        Calificacion.objects.create(
            usuario=usuario,
            pelicula=pelicula,
            serie=None,
            tipo_contenido='Pelicula',
            puntuacion=5,
            es_favorito=True
        )
        messages.success(request, f"Agregada a favoritos: {pelicula.titulo}")
    else:
        messages.info(request, "Esta película ya está en tus favoritos.")

    return redirect('lista_favoritos')

def agregar_favorito_serie(request, id_serie):
    if 'id_usuario' not in request.session: return redirect('login')

    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])

    # 1. VALIDACIÓN DE MEMBRESÍA
    if usuario.tipo_membresia not in ['Basico', 'Premium']:
        messages.warning(request, "🔒 Compra una membresía para crear tu lista de favoritos.")
        return redirect('comprar_membresia')

    serie = Serie.objects.get(id_serie=id_serie)

    # Evitar duplicados
    existe = Calificacion.objects.filter(
        usuario=usuario,
        serie=serie,
        es_favorito=True
    ).exists()

    if not existe:
        Calificacion.objects.create(
            usuario=usuario,
            serie=serie,
            tipo_contenido='Serie',
            puntuacion=5,
            es_favorito=True
        )
        messages.success(request, f"Agregada a favoritos: {serie.titulo}")
    else:
        messages.info(request, "Esta serie ya está en tus favoritos.")

    return redirect('lista_favoritos')

def quitar_favorito_pelicula(request, id_pelicula):
    if 'id_usuario' not in request.session: return redirect('login')

    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])
    pelicula = get_object_or_404(Pelicula, id_pelicula=id_pelicula)

    # Eliminar el favorito
    Calificacion.objects.filter(
        usuario=usuario,
        pelicula=pelicula,
        es_favorito=True
    ).delete()

    messages.success(request, f"Eliminada de favoritos: {pelicula.titulo}")
    return redirect('lista_favoritos')

def quitar_favorito_serie(request, id_serie):
    if 'id_usuario' not in request.session: return redirect('login')

    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])
    serie = get_object_or_404(Serie, id_serie=id_serie)

    # Eliminar el favorito
    Calificacion.objects.filter(
        usuario=usuario,
        serie=serie,
        es_favorito=True
    ).delete()

    messages.success(request, f"Eliminada de favoritos: {serie.titulo}")
    return redirect('lista_favoritos')

def lista_series(request):
    if 'id_usuario' not in request.session: return redirect('login')

    # Verificar que tenga membresía Premium
    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])
    if usuario.tipo_membresia != 'Premium':
        messages.warning(request, "Necesitas una membresía Premium para ver series.")
        return redirect('comprar_membresia')

    series = Serie.objects.all()
    return render(request, 'usuario/series.html', {'series': series})

def lista_favoritos(request):
    if 'id_usuario' not in request.session: return redirect('login')

    # Filtramos SOLO los favoritos del usuario conectado
    favs = Calificacion.objects.filter(
        usuario_id=request.session['id_usuario'],
        es_favorito=True
    ).select_related('pelicula', 'serie')

    return render(request, 'usuario/favoritos.html', {'favs': favs})

# ... (El resto de funciones como comprar_membresia déjalas igual) ...

def comprar_membresia(request):
    if 'id_usuario' not in request.session: return redirect('login')
    if request.method == 'POST':
        usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])
        # Simulación de pago
        plan = request.POST['plan']
        if plan == 'Estandar':
            costo = 199.00
            duracion_dias = 30  # 1 mes
        elif plan == 'Premium':
            costo = 399.00
            duracion_dias = 60  # 2 meses
        else:
            messages.error(request, "Plan no válido.")
            return redirect('comprar_membresia')

        Suscripcion.objects.create(
            usuario=usuario,
            fecha_fin=date.today() + timedelta(days=duracion_dias),
            metodo_pago="Tarjeta Simulada",
            costo_mensual=costo
        )
        usuario.tipo_membresia = plan
        usuario.save()
        messages.success(request, f"¡Membresía {plan} comprada con éxito!")
        return redirect('catalogo')
    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])
    return render(request, 'usuario/suscripcion.html', {'usuario': usuario})

# Cancelar membresía (POST-only)
def cancelar_membresia(request):
    if 'id_usuario' not in request.session:
        return redirect('login')
    if request.method != 'POST':
        return redirect('catalogo')

    usuario = Usuario.objects.get(id_usuario=request.session['id_usuario'])

    # Invalidar suscripciones vigentes y resetear tipo de membresía
    Suscripcion.objects.filter(usuario=usuario, fecha_fin__gte=date.today()).update(
        fecha_fin=date.today() - timedelta(days=1)
    )
    usuario.tipo_membresia = 'Ninguna'
    usuario.save(update_fields=['tipo_membresia'])

    messages.success(request, 'Tu suscripción ha sido cancelada. El acceso ha sido bloqueado.')
    return redirect('catalogo')

# --- EN app_Netflix/views.py ---

# 1. EDITAR PELÍCULA (Update)
def editar_pelicula(request, id):
    if request.session.get('rol') != 'admin': return redirect('login')

    pelicula = get_object_or_404(Pelicula, id_pelicula=id)

    if request.method == 'POST':
        pelicula.titulo = request.POST['titulo']
        pelicula.ano_lanzamiento = request.POST['ano']
        pelicula.genero = request.POST['genero']
        pelicula.clasificacion_edad = request.POST['clasificacion']
        pelicula.duracion_minutos = request.POST['duracion']
        pelicula.imagen = request.POST['imagen']
        pelicula.save() # Guarda los cambios
        messages.success(request, "Película actualizada correctamente.")
        return redirect('admin_dashboard')

    return render(request, 'admin/editar_pelicula.html', {'p': pelicula})

# 2. EDITAR USUARIO (Update)
def editar_usuario(request, id):
    if request.session.get('rol') != 'admin': return redirect('login')
    
    usuario = get_object_or_404(Usuario, id_usuario=id)
    
    if request.method == 'POST':
        usuario.nombre = request.POST['nombre']
        usuario.apellido = request.POST['apellido']
        usuario.email = request.POST['email']
        usuario.rol = request.POST['rol']
        usuario.tipo_membresia = request.POST['membresia']
        usuario.save()
        messages.success(request, "Usuario actualizado correctamente.")
        return redirect('ver_usuarios')
        
    return render(request, 'admin/editar_usuario.html', {'u': usuario})

# 3. BORRAR USUARIO (Delete)
def borrar_usuario(request, id):
    if request.session.get('rol') != 'admin': return redirect('login')
    
    usuario = get_object_or_404(Usuario, id_usuario=id)
    usuario.delete() # Se borrará el usuario y sus suscripciones (Cascade)
    messages.success(request, "Usuario eliminado permanentemente.")
    return redirect('ver_usuarios')