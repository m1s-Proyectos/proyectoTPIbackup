from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Notificacion

@login_required
def api_nuevas_notificaciones(request):
    user = request.user
    notis_no_leidas = Notificacion.objects.filter(usuario=user, leida=False)

    detalles = [{
        "id": n.id,
        "tipo": n.tipo,
        "mensaje": n.mensaje,
        "fecha": n.fecha.strftime("%d/%m/%Y %H:%M")
    } for n in notis_no_leidas]

    return JsonResponse({
        "nuevas": notis_no_leidas.count(),
        "detalles": detalles
    })
