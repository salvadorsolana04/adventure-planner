from rest_framework import serializers

from .models import (
    Adjunto, Cuota, Division, Entrenamiento, Habilitacion,
    MensajePersonal, Noticia, Partido, PublicacionTablon,
    Torneo, TurnoGimnasio, Usuario,
)


class UsuarioResumenSerializer(serializers.ModelSerializer):
    nombre_completo = serializers.SerializerMethodField()

    class Meta:
        model = Usuario
        fields = ('id', 'username', 'nombre_completo', 'rol_club')

    def get_nombre_completo(self, obj):
        return obj.get_full_name() or obj.username


class PerfilSerializer(serializers.ModelSerializer):
    nombre_completo = serializers.SerializerMethodField()
    rol_club_display = serializers.CharField(source='get_rol_club_display', read_only=True)

    class Meta:
        model = Usuario
        fields = (
            'id', 'username', 'nombre_completo', 'email',
            'telefono', 'fecha_nacimiento', 'rol_club', 'rol_club_display',
        )

    def get_nombre_completo(self, obj):
        return obj.get_full_name() or obj.username


class NoticiaSerializer(serializers.ModelSerializer):
    autor = UsuarioResumenSerializer(read_only=True)

    class Meta:
        model = Noticia
        fields = ('id', 'titulo', 'contenido', 'fecha_publicacion', 'autor', 'activa')


class DivisionSerializer(serializers.ModelSerializer):
    deporte_nombre = serializers.CharField(source='deporte.nombre', read_only=True)

    class Meta:
        model = Division
        fields = ('id', 'nombre', 'deporte', 'deporte_nombre')


class TorneoSerializer(serializers.ModelSerializer):
    deporte_nombre = serializers.CharField(source='deporte.nombre', read_only=True)

    class Meta:
        model = Torneo
        fields = (
            'id', 'nombre', 'temporada', 'deporte', 'deporte_nombre',
            'puntos_victoria', 'puntos_empate', 'puntos_derrota',
            'bonus_ofensivo_criterio', 'bonus_ofensivo_umbral', 'bonus_ofensivo_puntos',
            'bonus_defensivo_criterio', 'bonus_defensivo_umbral', 'bonus_defensivo_puntos',
        )


class PartidoSerializer(serializers.ModelSerializer):
    equipo_local_nombre = serializers.CharField(source='equipo_local.nombre', read_only=True)
    equipo_visitante_nombre = serializers.CharField(source='equipo_visitante.nombre', read_only=True)
    torneo_nombre = serializers.CharField(source='torneo.nombre', read_only=True)
    deporte_nombre = serializers.CharField(source='torneo.deporte.nombre', read_only=True)
    resultado = serializers.SerializerMethodField()

    class Meta:
        model = Partido
        fields = (
            'id', 'torneo', 'torneo_nombre', 'deporte_nombre',
            'fecha', 'hora', 'sede', 'estado',
            'equipo_local', 'equipo_local_nombre',
            'equipo_visitante', 'equipo_visitante_nombre',
            'puntos_local', 'puntos_visitante',
            'tries_local', 'tries_visitante',
            'resultado',
        )

    def get_resultado(self, obj):
        return obj.resultado


class EntrenamientoSerializer(serializers.ModelSerializer):
    division_nombre = serializers.CharField(source='division.__str__', read_only=True)

    class Meta:
        model = Entrenamiento
        fields = (
            'id', 'division', 'division_nombre',
            'fecha', 'hora_inicio', 'hora_fin',
            'sede', 'cancha', 'estructura', 'elementos_requeridos',
        )


class AdjuntoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Adjunto
        fields = ('id', 'tipo', 'url', 'descripcion')


class PublicacionTablonSerializer(serializers.ModelSerializer):
    autor = UsuarioResumenSerializer(read_only=True)
    adjuntos = AdjuntoSerializer(many=True, read_only=True)

    # Campos de escritura para el adjunto opcional
    adjunto_tipo = serializers.ChoiceField(
        choices=Adjunto.TIPO, write_only=True, required=False
    )
    adjunto_url = serializers.URLField(write_only=True, required=False)
    adjunto_desc = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = PublicacionTablon
        fields = (
            'id', 'division', 'autor', 'contenido', 'fecha', 'adjuntos',
            'adjunto_tipo', 'adjunto_url', 'adjunto_desc',
        )
        read_only_fields = ('autor', 'fecha')

    def create(self, validated_data):
        adjunto_tipo = validated_data.pop('adjunto_tipo', None)
        adjunto_url = validated_data.pop('adjunto_url', None)
        adjunto_desc = validated_data.pop('adjunto_desc', '')
        pub = super().create(validated_data)
        if adjunto_url:
            Adjunto.objects.create(
                publicacion=pub,
                tipo=adjunto_tipo or 'link',
                url=adjunto_url,
                descripcion=adjunto_desc,
            )
        return pub


class MensajePersonalSerializer(serializers.ModelSerializer):
    autor = UsuarioResumenSerializer(read_only=True)

    class Meta:
        model = MensajePersonal
        fields = ('id', 'autor', 'contenido', 'fecha', 'leido')


class CuotaSerializer(serializers.ModelSerializer):
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = Cuota
        fields = ('id', 'periodo', 'monto', 'estado', 'estado_display', 'fecha_actualizacion')


class HabilitacionSerializer(serializers.ModelSerializer):
    estado_display = serializers.CharField(source='get_estado_display', read_only=True)

    class Meta:
        model = Habilitacion
        fields = (
            'id', 'apto_fisico', 'ficha_medica', 'seguro',
            'estado', 'estado_display', 'observaciones', 'fecha_actualizacion',
        )


class TurnoGimnasioSerializer(serializers.ModelSerializer):
    division_nombre = serializers.CharField(source='division.__str__', read_only=True)

    class Meta:
        model = TurnoGimnasio
        fields = (
            'id', 'fecha', 'hora_inicio', 'hora_fin',
            'division', 'division_nombre', 'grupo', 'actividad',
        )
