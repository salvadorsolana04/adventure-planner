from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import (
    Adjunto, Cuota, Division, Entrenamiento, Habilitacion,
    MensajePersonal, Noticia, Partido, PublicacionTablon, Torneo, TurnoGimnasio,
)
from .services import calcular_tabla


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')


@login_required
def dashboard(request):
    hoy = timezone.localdate()
    divisiones_ids = request.user.membresias.values_list('division_id', flat=True)
    proximos_entrenamientos = (
        Entrenamiento.objects
        .filter(division_id__in=divisiones_ids, fecha__gte=hoy)
        .select_related('division', 'division__deporte')
        .order_by('fecha', 'hora_inicio')[:3]
    )
    return render(request, 'core/dashboard.html', {
        'proximos_entrenamientos': proximos_entrenamientos,
    })


# ── Feed ──────────────────────────────────────────────────────────────────────

@login_required
def feed(request):
    noticias = Noticia.objects.filter(activa=True).select_related('autor')[:20]
    return render(request, 'core/feed.html', {'noticias': noticias})


# ── Fixture ───────────────────────────────────────────────────────────────────

@login_required
def calendario(request):
    hoy = timezone.localdate()
    division_id = request.GET.get('division')
    torneo_id = request.GET.get('torneo')

    partidos = (
        Partido.objects
        .select_related(
            'torneo', 'torneo__deporte',
            'equipo_local', 'equipo_local__division',
            'equipo_visitante', 'equipo_visitante__division',
        )
        .order_by('fecha', 'hora')
    )

    if torneo_id:
        partidos = partidos.filter(torneo_id=torneo_id)
    elif division_id:
        partidos = (
            partidos.filter(equipo_local__division_id=division_id)
            | partidos.filter(equipo_visitante__division_id=division_id)
        )

    proximos = partidos.filter(fecha__gte=hoy, estado='programado')[:30]
    jugados = partidos.filter(estado='con_resultado').order_by('-fecha', '-hora')[:20]
    divisiones = Division.objects.select_related('deporte').order_by('deporte__nombre', 'nombre')
    torneos = Torneo.objects.select_related('deporte').order_by('deporte__nombre', 'nombre')

    return render(request, 'core/calendario.html', {
        'proximos': proximos,
        'jugados': jugados,
        'divisiones': divisiones,
        'torneos': torneos,
        'filtro_division': division_id,
        'filtro_torneo': torneo_id,
    })


# ── Mi División ───────────────────────────────────────────────────────────────

@login_required
def mis_divisiones(request):
    ids = list(request.user.membresias.values_list('division_id', flat=True).distinct())
    if len(ids) == 1:
        return redirect('division', pk=ids[0])
    divisiones = Division.objects.filter(id__in=ids).select_related('deporte')
    return render(request, 'core/mis_divisiones.html', {'divisiones': divisiones})


def _puede_publicar(user, division):
    """Entrenador/manager de la división, secretaría o administrador."""
    if user.rol_club in ('administrador', 'secretaria'):
        return True
    return user.membresias.filter(
        division=division, rol__in=('entrenador', 'manager')
    ).exists()


@login_required
def division_detalle(request, pk):
    division = get_object_or_404(Division, pk=pk)
    es_miembro = request.user.is_staff or request.user.membresias.filter(division=division).exists()
    if not es_miembro:
        raise Http404

    hoy = timezone.localdate()
    entrenamientos = (
        Entrenamiento.objects
        .filter(division=division, fecha__gte=hoy)
        .order_by('fecha', 'hora_inicio')[:5]
    )
    torneos = Torneo.objects.filter(equipos__division=division).distinct()
    tablas = {torneo: calcular_tabla(torneo) for torneo in torneos}

    publicaciones = (
        PublicacionTablon.objects
        .filter(division=division)
        .select_related('autor')
        .prefetch_related('adjuntos')
        .order_by('-fecha')[:30]
    )

    puede_publicar = _puede_publicar(request.user, division)

    return render(request, 'core/division.html', {
        'division': division,
        'entrenamientos': entrenamientos,
        'tablas': tablas,
        'publicaciones': publicaciones,
        'puede_publicar': puede_publicar,
    })


@login_required
def publicar_tablon(request, pk):
    division = get_object_or_404(Division, pk=pk)

    if not _puede_publicar(request.user, division):
        raise Http404

    if request.method != 'POST':
        return redirect('division', pk=pk)

    contenido = request.POST.get('contenido', '').strip()
    if not contenido:
        messages.error(request, 'El mensaje no puede estar vacío.')
        return redirect('division', pk=pk)

    pub = PublicacionTablon.objects.create(
        division=division,
        autor=request.user,
        contenido=contenido,
    )

    # Adjunto opcional: un solo URL por publicación en este MVP
    url_adj = request.POST.get('adjunto_url', '').strip()
    tipo_adj = request.POST.get('adjunto_tipo', 'link')
    desc_adj = request.POST.get('adjunto_desc', '').strip()
    if url_adj:
        Adjunto.objects.create(
            publicacion=pub,
            tipo=tipo_adj,
            url=url_adj,
            descripcion=desc_adj,
        )

    messages.success(request, 'Publicación enviada.')
    return redirect('division', pk=pk)


# ── Mensajes personales ───────────────────────────────────────────────────────

@login_required
def mensajes(request):
    recibidos = (
        MensajePersonal.objects
        .filter(destinatario=request.user)
        .select_related('autor')
        .order_by('-fecha')
    )
    # Marcar como leídos todos los no leídos al abrir la bandeja
    recibidos.filter(leido=False).update(leido=True)

    return render(request, 'core/mensajes.html', {'recibidos': recibidos})


# ── Gimnasio ──────────────────────────────────────────────────────────────────

@login_required
def gimnasio(request):
    from datetime import timedelta
    hoy = timezone.localdate()
    semana_offset = int(request.GET.get('semana', 0))
    inicio_semana = hoy - timezone.timedelta(days=hoy.weekday()) + timedelta(weeks=semana_offset)
    fin_semana = inicio_semana + timedelta(days=6)

    turnos = (
        TurnoGimnasio.objects
        .filter(fecha__range=(inicio_semana, fin_semana))
        .select_related('division', 'division__deporte')
        .order_by('fecha', 'hora_inicio')
    )
    dias = {}
    for i in range(7):
        dia = inicio_semana + timedelta(days=i)
        dias[dia] = []
    for turno in turnos:
        if turno.fecha in dias:
            dias[turno.fecha].append(turno)

    return render(request, 'core/gimnasio.html', {
        'dias': dias,
        'inicio_semana': inicio_semana,
        'fin_semana': fin_semana,
        'semana_offset': semana_offset,
        'semana_anterior': semana_offset - 1,
        'semana_siguiente': semana_offset + 1,
    })


# ── Perfil ────────────────────────────────────────────────────────────────────

@login_required
def perfil(request):
    cuotas = Cuota.objects.filter(usuario=request.user).order_by('-periodo')[:6]
    try:
        habilitacion = request.user.habilitacion
    except Habilitacion.DoesNotExist:
        habilitacion = None
    return render(request, 'core/perfil.html', {
        'cuotas': cuotas,
        'habilitacion': habilitacion,
    })
