from .models import Usuario, Visualizacion

def admin_counts(request):
    if request.session.get('rol') == 'admin':
        return {
            'usuarios_count': Usuario.objects.count(),
            'visualizaciones_count': Visualizacion.objects.count(),
        }
    return {}
