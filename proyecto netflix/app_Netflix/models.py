from django.db import models

# Opciones de géneros
GENEROS_CHOICES = [
    ('Acción', 'Acción'),
    ('Aventura', 'Aventura'),
    ('Comedia', 'Comedia'),
    ('Drama', 'Drama'),
    ('Terror', 'Terror'),
    ('Ciencia Ficción', 'Ciencia Ficción'),
    ('Romance', 'Romance'),
    ('Animación', 'Animación'),
    ('Documental', 'Documental'),
    ('Fantasía', 'Fantasía'),
    ('Misterio', 'Misterio'),
    ('Thriller', 'Thriller'),
    ('Western', 'Western'),
    ('Biográfico', 'Biográfico'),
    ('Musical', 'Musical'),
]

# TABLA USUARIOS (Login y Datos)
class Usuario(models.Model):
    id_usuario = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=255)
    apellido = models.CharField(max_length=255)
    email = models.CharField(max_length=255, unique=True)
    password = models.CharField(max_length=255) # Para guardar contraseña
    rol = models.CharField(max_length=20, default='usuario') # 'admin' o 'usuario'
    fecha_registro = models.DateField(auto_now_add=True)
    tipo_membresia = models.CharField(max_length=100, default='Ninguna')

    def __str__(self):
        return f"{self.nombre} ({self.rol})"

# TABLA PELICULAS (El CRUD del Admin)
class Pelicula(models.Model):
    id_pelicula = models.AutoField(primary_key=True)
    titulo = models.CharField(max_length=255)
    ano_lanzamiento = models.IntegerField()
    genero = models.CharField(max_length=100, choices=GENEROS_CHOICES)
    clasificacion_edad = models.CharField(max_length=50)
    duracion_minutos = models.IntegerField()
    imagen = models.URLField(default='https://via.placeholder.com/300x450') # URL de imagen

# TABLA SERIES (Similar a Películas)
class Serie(models.Model):
    id_serie = models.AutoField(primary_key=True)
    titulo = models.CharField(max_length=255)
    ano_lanzamiento = models.IntegerField()
    genero = models.CharField(max_length=100, choices=GENEROS_CHOICES)
    clasificacion_edad = models.CharField(max_length=50)
    temporadas = models.IntegerField()
    episodios_totales = models.IntegerField()
    imagen = models.URLField(default='https://via.placeholder.com/300x450') # URL de imagen

# TABLA SUSCRIPCIONES (Carrito/Pago)
class Suscripcion(models.Model):
    id_suscripcion = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    fecha_inicio = models.DateField(auto_now_add=True)
    fecha_fin = models.DateField()
    metodo_pago = models.CharField(max_length=100)
    costo_mensual = models.DecimalField(max_digits=10, decimal_places=2)

# TABLA VISUALIZACIONES (Estadísticas)
class Visualizacion(models.Model):
    id_visualizacion = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    pelicula = models.ForeignKey(Pelicula, on_delete=models.CASCADE, null=True, blank=True)
    serie = models.ForeignKey(Serie, on_delete=models.CASCADE, null=True, blank=True)
    tipo_contenido = models.CharField(max_length=50, choices=[('Pelicula', 'Pelicula'), ('Serie', 'Serie')])
    fecha_visualizacion = models.DateTimeField(auto_now_add=True)
    progreso_porcentaje = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)

# TABLA CALIFICACIONES (Favoritos/Reviews)
class Calificacion(models.Model):
    id_calificacion = models.AutoField(primary_key=True)
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    pelicula = models.ForeignKey(Pelicula, on_delete=models.CASCADE, null=True, blank=True)
    serie = models.ForeignKey(Serie, on_delete=models.CASCADE, null=True, blank=True)
    tipo_contenido = models.CharField(max_length=50, choices=[('Pelicula', 'Pelicula'), ('Serie', 'Serie')])
    puntuacion = models.IntegerField() # 1 a 5
    es_favorito = models.BooleanField(default=False) # Para "Lista de Favoritos"
