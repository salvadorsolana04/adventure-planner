from datetime import timedelta

from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response

from .models import (
    Cuota, Division, Entrenamiento, Habilitacion,
    MensajePersonal, Noticia, Partido, PublicacionTablon,
    TurnoGimnasio,
)
from .serializers import (
    CuotaSerializer, DivisionSerializer, EntrenamientoSerializer,
    HabilitacionSerializer, MensajePersonalSerializer,
    NoticiaSerializer, PartidoSerializer, PerfilSerializer,
    PublicacionTablonSerializer, TurnoGimnasioSerializer,
)
from .services import calcular_tabla


# ── Perfil ────────────────────────────────────────────────────────────────────

@api_view(['GET'])
def api_perfil(request):
    """Datos del usuario autenticado + cuotas + habilitación."""
    try:
        habilitacion = HabilitacionSerializer(request.user.habilitacion).data
    except Habilitacion.DoesNotExist:
        habilitacion = None

    cuotas = CuotaSerializer(
        Cuota.objects.filter(usuario=request.user).order_by('-periodo')[:6],
        many=True,
    ).data

    return Response({
        'usuario': PerfilSerializer(request.user).data,
        'habilitacion': habilitacion,
        'cuotas': cuotas,
    })


# ── Noticias ──────────────────────────────────────────────────────────────────

class NoticiaListView(generics.ListAPIView):
    serializer_class = NoticiaSerializer
    queryset = Noticia.objects.filter(activa=True).select_related('autor')


# ── Fixture ───────────────────────────────────────────────────────────────────

class PartidoListView(generics.ListAPIView):
    serializer_class = PartidoSerializer

    def get_queryset(self):
        qs = (
            Partido.objects
            .select_related(
                'torneo', 'torneo__deporte',
                'equipo_local', 'equipo_visitante',
            )
            .order_by('fecha', 'hora')
        )
        division_id = self.request.query_params.get('division')
        torneo_id = self.request.query_params.get('torneo')
        estado = self.request.query_params.get('estado')

        if torneo_id:
            qs = qs.filter(torneo_id=torneo_id)
        elif division_id:
            qs = (
                qs.filter(equipo_local__division_id=division_id)
                | qs.filter(equipo_visitante__division_id=division_id)
            )
        if estado:
            qs = qs.filter(estado=estado)
        return qs


# ── Divisiones ────────────────────────────────────────────────────────────────

class MisDivisionesView(generics.ListAPIView):
    serializer_class = DivisionSerializer

    def get_queryset(self):
        ids = self.request.user.membresias.values_list('division_id', flat=True)
        return Division.objects.filter(id__in=ids).select_related('deporte')


@api_view(['GET'])
def api_division_detalle(request, pk):
    try:
        division = Division.objects.select_related('deporte').get(pk=pk)
    except Division.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    es_miembro = request.user.is_staff or request.user.membresias.filter(division=division).exists()
    if not es_miembro:
        return Response(status=status.HTTP_403_FORBIDDEN)

    hoy = timezone.localdate()
    entrenamientos = Entrenamiento.objects.filter(
        division=division, fecha__gte=hoy
    ).order_by('fecha', 'hora_inicio')[:5]

    from .models import Torneo
    torneos = Torneo.objects.filter(equipos__division=division).distinct()
    tablas = []
    for torneo in torneos:
        filas = calcular_tabla(torneo)
        tablas.append({
            'torneo_id': torneo.id,
            'torneo_nombre': torneo.nombre,
            'temporada': torneo.temporada,
            'filas': [
                {
                    'equipo_id': f['equipo'].id,
                    'equipo_nombre': f['equipo'].nombre,
                    'es_del_club': f['equipo'].es_del_club,
                    'pj': f['pj'], 'pg': f['pg'], 'pe': f['pe'], 'pp': f['pp'],
                    'pf': f['pf'], 'pc': f['pc'],
                    'bonus': f['bonus_of'] + f['bonus_def'],
                    'puntos': f['puntos'],
                }
                for f in filas
            ],
        })

    return Response({
        'division': DivisionSerializer(division).data,
        'entrenamientos': EntrenamientoSerializer(entrenamientos, many=True).data,
        'tablas': tablas,
    })


# ── Tablón ────────────────────────────────────────────────────────────────────

class TablonListCreateView(generics.ListCreateAPIView):
    serializer_class = PublicacionTablonSerializer

    def _division(self):
        from django.shortcuts import get_object_or_404
        return get_object_or_404(Division, pk=self.kwargs['pk'])

    def _puede_publicar(self, division):
        user = self.request.user
        if user.rol_club in ('administrador', 'secretaria'):
            return True
        return user.membresias.filter(
            division=division, rol__in=('entrenador', 'manager')
        ).exists()

    def get_queryset(self):
        division = self._division()
        es_miembro = self.request.user.is_staff or self.request.user.membresias.filter(division=division).exists()
        if not es_miembro:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied
        return (
            PublicacionTablon.objects
            .filter(division=division)
            .select_related('autor')
            .prefetch_related('adjuntos')
        )

    def perform_create(self, serializer):
        division = self._division()
        if not self._puede_publicar(division):
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied
        serializer.save(autor=self.request.user, division=division)


# ── Mensajes ──────────────────────────────────────────────────────────────────

class MensajesView(generics.ListAPIView):
    serializer_class = MensajePersonalSerializer

    def get_queryset(self):
        qs = MensajePersonal.objects.filter(
            destinatario=self.request.user
        ).select_related('autor').order_by('-fecha')
        # Marcar como leídos al listar
        qs.filter(leido=False).update(leido=True)
        return qs


@api_view(['GET'])
def api_mensajes_no_leidos(request):
    count = MensajePersonal.objects.filter(
        destinatario=request.user, leido=False
    ).count()
    return Response({'no_leidos': count})


# ── Entrenamientos ────────────────────────────────────────────────────────────

class EntrenamientoListView(generics.ListAPIView):
    serializer_class = EntrenamientoSerializer

    def get_queryset(self):
        hoy = timezone.localdate()
        ids = self.request.user.membresias.values_list('division_id', flat=True)
        return (
            Entrenamiento.objects
            .filter(division_id__in=ids, fecha__gte=hoy)
            .select_related('division', 'division__deporte')
            .order_by('fecha', 'hora_inicio')
        )


# ── Gimnasio ──────────────────────────────────────────────────────────────────

class GimnasioSemanaView(generics.ListAPIView):
    serializer_class = TurnoGimnasioSerializer

    def get_queryset(self):
        hoy = timezone.localdate()
        offset = int(self.request.query_params.get('semana', 0))
        inicio = hoy - timedelta(days=hoy.weekday()) + timedelta(weeks=offset)
        fin = inicio + timedelta(days=6)
        return (
            TurnoGimnasio.objects
            .filter(fecha__range=(inicio, fin))
            .select_related('division', 'division__deporte')
            .order_by('fecha', 'hora_inicio')
        )
