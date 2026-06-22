from .models import MensajePersonal


def mensajes_no_leidos(request):
    if not request.user.is_authenticated:
        return {'mensajes_no_leidos': 0}
    count = MensajePersonal.objects.filter(
        destinatario=request.user, leido=False
    ).count()
    return {'mensajes_no_leidos': count}
