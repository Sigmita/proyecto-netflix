from django.urls import path
from . import views

urlpatterns = [
    path('', views.inicio, name='inicio'),
    path('registro/', views.registro, name='registro'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('ver-pelicula/<int:id_pelicula>/', views.ver_pelicula_accion, name='ver_pelicula'),
    path('ver-serie/<int:id_serie>/', views.ver_serie_accion, name='ver_serie'),
    path('editar-peli/<int:id>/', views.editar_pelicula, name='editar_pelicula'),

    # Rutas para CRUD Usuarios (AGREGAR ESTAS)
    path('editar-usuario/<int:id>/', views.editar_usuario, name='editar_usuario'),
    path('borrar-usuario/<int:id>/', views.borrar_usuario, name='borrar_usuario'),

    # Admin
    path('admin-dash/', views.admin_dashboard, name='admin_dashboard'),
    path('agregar-peli/', views.agregar_pelicula, name='agregar_pelicula'),
    path('ver-peli/<int:id>/', views.ver_pelicula_admin, name='ver_pelicula_admin'),
    path('borrar-peli/<int:id>/', views.borrar_pelicula, name='borrar_pelicula'),
    path('agregar-serie/', views.agregar_serie, name='agregar_serie'),
    path('ver-serie/<int:id>/', views.ver_serie_admin, name='ver_serie_admin'),
    path('editar-serie/<int:id>/', views.editar_serie, name='editar_serie'),
    path('borrar-serie/<int:id>/', views.borrar_serie, name='borrar_serie'),
    path('ver-usuarios/', views.ver_usuarios, name='ver_usuarios'),
    path('reportes/', views.reporte_visualizaciones, name='reporte_visualizaciones'),

    # Usuario
    path('catalogo/', views.catalogo, name='catalogo'),
    path('membresia/', views.comprar_membresia, name='comprar_membresia'),
    path('favorito-pelicula/<int:id_pelicula>/', views.agregar_favorito_pelicula, name='agregar_favorito_pelicula'),
    path('favorito-serie/<int:id_serie>/', views.agregar_favorito_serie, name='agregar_favorito_serie'),
    path('quitar-favorito-pelicula/<int:id_pelicula>/', views.quitar_favorito_pelicula, name='quitar_favorito_pelicula'),
    path('quitar-favorito-serie/<int:id_serie>/', views.quitar_favorito_serie, name='quitar_favorito_serie'),
    path('series/', views.lista_series, name='series'),
    path('mis-favoritos/', views.lista_favoritos, name='lista_favoritos'),
    path('cancelar-membresia/', views.cancelar_membresia, name='cancelar_membresia'),
]
