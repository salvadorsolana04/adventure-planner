from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    Adjunto, Cuota, Deporte, Division, Entrenamiento, Equipo, Habilitacion,
    Membresia, MensajePersonal, Noticia, Partido, PublicacionTablon,
    Torneo, TurnoGimnasio, Usuario,
)


class MembresiaInline(admin.TabularInline):
    model = Membresia
    extra = 1
    autocomplete_fields = ['division']


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    inlines = [MembresiaInline]
    list_display = ('username', 'first_name', 'last_name', 'email', 'rol_club', 'is_active')
    list_filter = ('rol_club', 'is_active', 'is_staff')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    fieldsets = UserAdmin.fieldsets + (
        ('Club La Tablada', {'fields': ('telefono', 'fecha_nacimiento', 'rol_club')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Club La Tablada', {'fields': ('email', 'first_name', 'last_name', 'telefono', 'rol_club')}),
    )


@admin.register(Deporte)
class DeporteAdmin(admin.ModelAdmin):
    search_fields = ('nombre',)


@admin.register(Division)
class DivisionAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'deporte')
    list_filter = ('deporte',)
    search_fields = ('nombre',)


@admin.register(Torneo)
class TorneoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'deporte', 'temporada', 'puntos_victoria', 'puntos_empate', 'puntos_derrota')
    list_filter = ('deporte', 'temporada')
    search_fields = ('nombre',)
    fieldsets = (
        (None, {'fields': ('nombre', 'deporte', 'temporada')}),
        ('Puntos base', {'fields': ('puntos_victoria', 'puntos_empate', 'puntos_derrota')}),
        ('Bonus ofensivo', {
            'fields': ('bonus_ofensivo_criterio', 'bonus_ofensivo_umbral', 'bonus_ofensivo_puntos'),
        }),
        ('Bonus defensivo', {
            'fields': ('bonus_defensivo_criterio', 'bonus_defensivo_umbral', 'bonus_defensivo_puntos'),
        }),
    )


@admin.register(Equipo)
class EquipoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'torneo', 'division', 'es_del_club')
    list_filter = ('torneo', 'division__deporte')
    search_fields = ('nombre',)

    @admin.display(boolean=True, description='Del club')
    def es_del_club(self, obj):
        return obj.es_del_club


@admin.register(Noticia)
class NoticiaAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'autor', 'fecha_publicacion', 'activa')
    list_filter = ('activa',)
    search_fields = ('titulo', 'contenido')
    date_hierarchy = 'fecha_publicacion'
    autocomplete_fields = ['autor']


@admin.register(Partido)
class PartidoAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'torneo', 'fecha', 'sede', 'estado', 'resultado')
    list_filter = ('estado', 'torneo', 'torneo__deporte')
    search_fields = ('equipo_local__nombre', 'equipo_visitante__nombre', 'sede')
    date_hierarchy = 'fecha'
    autocomplete_fields = ['equipo_local', 'equipo_visitante']
    fieldsets = (
        (None, {'fields': ('torneo', 'fecha', 'hora', 'sede', 'estado')}),
        ('Equipos', {'fields': ('equipo_local', 'equipo_visitante')}),
        ('Resultado', {'fields': ('puntos_local', 'puntos_visitante', 'tries_local', 'tries_visitante')}),
        ('Auditoría', {'fields': ('editado_por', 'fecha_edicion'), 'classes': ('collapse',)}),
    )

    @admin.display(description='Resultado')
    def resultado(self, obj):
        return obj.resultado or '—'


@admin.register(Cuota)
class CuotaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'periodo', 'monto', 'estado', 'fecha_actualizacion')
    list_filter = ('estado', 'periodo')
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name')
    autocomplete_fields = ['usuario']


@admin.register(Habilitacion)
class HabilitacionAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'estado', 'apto_fisico', 'ficha_medica', 'seguro', 'fecha_actualizacion')
    list_filter = ('estado', 'apto_fisico', 'ficha_medica', 'seguro')
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name')
    autocomplete_fields = ['usuario']


@admin.register(Membresia)
class MembresiaAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'division', 'rol')
    list_filter = ('rol', 'division__deporte')
    search_fields = ('usuario__username', 'usuario__first_name', 'usuario__last_name')
    autocomplete_fields = ['usuario', 'division']


@admin.register(Entrenamiento)
class EntrenamientoAdmin(admin.ModelAdmin):
    list_display = ('division', 'fecha', 'hora_inicio', 'hora_fin', 'sede', 'cancha')
    list_filter = ('division__deporte', 'division')
    search_fields = ('sede', 'cancha', 'actividad')
    date_hierarchy = 'fecha'
    autocomplete_fields = ['division']
    fieldsets = (
        (None, {'fields': ('division', 'fecha', 'hora_inicio', 'hora_fin')}),
        ('Lugar', {'fields': ('sede', 'cancha')}),
        ('Contenido', {'fields': ('estructura', 'elementos_requeridos')}),
        ('Auditoría', {'fields': ('creado_por',), 'classes': ('collapse',)}),
    )


@admin.register(TurnoGimnasio)
class TurnoGimnasioAdmin(admin.ModelAdmin):
    list_display = ('fecha', 'hora_inicio', 'hora_fin', 'division', 'grupo', 'actividad')
    list_filter = ('fecha', 'division__deporte')
    search_fields = ('actividad', 'grupo')
    date_hierarchy = 'fecha'
    autocomplete_fields = ['division']


class AdjuntoInline(admin.TabularInline):
    model = Adjunto
    extra = 1


@admin.register(PublicacionTablon)
class PublicacionTablonAdmin(admin.ModelAdmin):
    list_display = ('division', 'autor', 'fecha', 'resumen')
    list_filter = ('division__deporte', 'division')
    search_fields = ('contenido', 'autor__username')
    date_hierarchy = 'fecha'
    autocomplete_fields = ['autor', 'division']
    inlines = [AdjuntoInline]

    @admin.display(description='Contenido')
    def resumen(self, obj):
        return obj.contenido[:80] + ('…' if len(obj.contenido) > 80 else '')


@admin.register(MensajePersonal)
class MensajePersonalAdmin(admin.ModelAdmin):
    list_display = ('autor', 'destinatario', 'fecha', 'leido', 'resumen')
    list_filter = ('leido',)
    search_fields = (
        'autor__username', 'autor__first_name',
        'destinatario__username', 'destinatario__first_name',
        'contenido',
    )
    date_hierarchy = 'fecha'
    autocomplete_fields = ['autor', 'destinatario']

    @admin.display(description='Mensaje')
    def resumen(self, obj):
        return obj.contenido[:80] + ('…' if len(obj.contenido) > 80 else '')
