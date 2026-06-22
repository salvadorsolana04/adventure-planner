from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models


class Usuario(AbstractUser):
    """
    Extiende AbstractUser con los campos extra del club.
    nombre/apellido → first_name/last_name (AbstractUser)
    activo          → is_active            (AbstractUser)
    password        → password             (AbstractUser, siempre hasheada)
    """

    ROL_CLUB = [
        ('socio', 'Socio'),
        ('administrador', 'Administrador'),
        ('secretaria', 'Secretaría / Contaduría'),
        ('profesor_gimnasio', 'Profesor de Gimnasio'),
    ]

    telefono = models.CharField(max_length=20, blank=True)
    fecha_nacimiento = models.DateField(null=True, blank=True)
    rol_club = models.CharField(max_length=20, choices=ROL_CLUB, default='socio')

    # Forzamos email único (AbstractUser lo define pero no lo requiere único)
    email = models.EmailField(unique=True)

    REQUIRED_FIELDS = ['email', 'first_name', 'last_name']

    class Meta:
        verbose_name = 'usuario'
        verbose_name_plural = 'usuarios'

    def __str__(self):
        return f'{self.first_name} {self.last_name} ({self.username})'


class Deporte(models.Model):
    nombre = models.CharField(max_length=50, unique=True)

    class Meta:
        verbose_name = 'deporte'
        verbose_name_plural = 'deportes'

    def __str__(self):
        return self.nombre


class Division(models.Model):
    deporte = models.ForeignKey(
        Deporte, on_delete=models.PROTECT, related_name='divisiones'
    )
    nombre = models.CharField(max_length=100)

    class Meta:
        verbose_name = 'división'
        verbose_name_plural = 'divisiones'
        unique_together = ('deporte', 'nombre')

    def __str__(self):
        return f'{self.deporte} — {self.nombre}'


class Torneo(models.Model):
    """
    Almacena las reglas de puntuación, que varían por torneo (RF-23):
    rugby Primera, rugby M14 y hockey pueden puntuar distinto.
    """

    BONUS_OFENSIVO = [
        ('ninguno', 'Ninguno'),
        ('margen', 'Por margen de puntos'),
        ('tries', 'Por cantidad de tries'),
    ]
    BONUS_DEFENSIVO = [
        ('ninguno', 'Ninguno'),
        ('margen_derrota', 'Por margen de derrota acotado'),
    ]

    nombre = models.CharField(max_length=100)
    deporte = models.ForeignKey(
        Deporte, on_delete=models.PROTECT, related_name='torneos'
    )
    temporada = models.CharField(max_length=10)  # ej. "2025"

    # Puntos base por resultado
    puntos_victoria = models.SmallIntegerField(default=4)
    puntos_empate = models.SmallIntegerField(default=2)
    puntos_derrota = models.SmallIntegerField(default=0)

    # Bonus ofensivo (ej. 4 tries → +1 punto)
    bonus_ofensivo_criterio = models.CharField(
        max_length=20, choices=BONUS_OFENSIVO, default='ninguno'
    )
    bonus_ofensivo_umbral = models.SmallIntegerField(null=True, blank=True)
    bonus_ofensivo_puntos = models.SmallIntegerField(null=True, blank=True)

    # Bonus defensivo (ej. perder por menos de 7 → +1 punto)
    bonus_defensivo_criterio = models.CharField(
        max_length=20, choices=BONUS_DEFENSIVO, default='ninguno'
    )
    bonus_defensivo_umbral = models.SmallIntegerField(null=True, blank=True)
    bonus_defensivo_puntos = models.SmallIntegerField(null=True, blank=True)

    class Meta:
        verbose_name = 'torneo'
        verbose_name_plural = 'torneos'

    def __str__(self):
        return f'{self.nombre} ({self.temporada})'


class Equipo(models.Model):
    """
    Representa equipos del club y también rivales externos de un torneo.
    Si division es nulo → rival externo (solo tiene nombre, sin roster).
    Si division no es nulo → equipo de La Tablada con roster completo.
    """

    nombre = models.CharField(max_length=100)
    division = models.ForeignKey(
        Division,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='equipos',
    )
    torneo = models.ForeignKey(
        Torneo, on_delete=models.PROTECT, related_name='equipos'
    )

    class Meta:
        verbose_name = 'equipo'
        verbose_name_plural = 'equipos'

    def __str__(self):
        return self.nombre

    @property
    def es_del_club(self):
        return self.division_id is not None


class Noticia(models.Model):
    autor = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, related_name='noticias'
    )
    titulo = models.CharField(max_length=200)
    contenido = models.TextField()
    fecha_publicacion = models.DateTimeField(auto_now_add=True)
    activa = models.BooleanField(default=True)

    class Meta:
        verbose_name = 'noticia'
        verbose_name_plural = 'noticias'
        ordering = ['-fecha_publicacion']

    def __str__(self):
        return self.titulo


class Partido(models.Model):
    ESTADO = [
        ('programado', 'Programado'),
        ('jugado', 'Jugado'),
        ('con_resultado', 'Con resultado'),
        ('cancelado', 'Cancelado'),
    ]

    torneo = models.ForeignKey(
        Torneo, on_delete=models.PROTECT, related_name='partidos'
    )
    fecha = models.DateField()
    hora = models.TimeField(null=True, blank=True)
    equipo_local = models.ForeignKey(
        Equipo, on_delete=models.PROTECT, related_name='partidos_local'
    )
    equipo_visitante = models.ForeignKey(
        Equipo, on_delete=models.PROTECT, related_name='partidos_visitante'
    )
    sede = models.CharField(max_length=200, blank=True)
    puntos_local = models.SmallIntegerField(null=True, blank=True)
    puntos_visitante = models.SmallIntegerField(null=True, blank=True)
    tries_local = models.SmallIntegerField(null=True, blank=True)
    tries_visitante = models.SmallIntegerField(null=True, blank=True)
    estado = models.CharField(max_length=20, choices=ESTADO, default='programado')
    editado_por = models.ForeignKey(
        Usuario,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='partidos_editados',
    )
    fecha_edicion = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = 'partido'
        verbose_name_plural = 'partidos'
        ordering = ['fecha', 'hora']

    def __str__(self):
        return f'{self.equipo_local} vs {self.equipo_visitante} ({self.fecha})'

    @property
    def resultado(self):
        if self.estado == 'con_resultado':
            return f'{self.puntos_local} - {self.puntos_visitante}'
        return None


class Cuota(models.Model):
    ESTADO = [
        ('pagada', 'Pagada'),
        ('pendiente', 'Pendiente'),
        ('vencida', 'Vencida'),
    ]

    usuario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name='cuotas'
    )
    # Formato YYYY-MM para filtrar por mes
    periodo = models.CharField(max_length=7)
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    estado = models.CharField(max_length=10, choices=ESTADO, default='pendiente')
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'cuota'
        verbose_name_plural = 'cuotas'
        ordering = ['-periodo']
        unique_together = ('usuario', 'periodo')

    def __str__(self):
        return f'{self.usuario} — {self.periodo} ({self.get_estado_display()})'


class Habilitacion(models.Model):
    ESTADO = [
        ('habilitado', 'Habilitado'),
        ('pendiente', 'Con requisitos pendientes'),
    ]

    # OneToOne porque un jugador tiene una única habilitación vigente
    usuario = models.OneToOneField(
        Usuario, on_delete=models.CASCADE, related_name='habilitacion'
    )
    apto_fisico = models.BooleanField(default=False)
    ficha_medica = models.BooleanField(default=False)
    seguro = models.BooleanField(default=False)
    estado = models.CharField(max_length=12, choices=ESTADO, default='pendiente')
    observaciones = models.TextField(blank=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'habilitación'
        verbose_name_plural = 'habilitaciones'

    def __str__(self):
        return f'{self.usuario} — {self.get_estado_display()}'


class Membresia(models.Model):
    """
    Vincula un usuario con una división y un rol deportivo.
    El mismo usuario puede ser jugador en Primera y entrenador en M14.
    """

    ROL = [
        ('jugador', 'Jugador'),
        ('entrenador', 'Entrenador'),
        ('manager', 'Manager'),
    ]

    usuario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name='membresias'
    )
    division = models.ForeignKey(
        Division, on_delete=models.CASCADE, related_name='membresias'
    )
    rol = models.CharField(max_length=20, choices=ROL)

    class Meta:
        verbose_name = 'membresía'
        verbose_name_plural = 'membresías'
        # Un usuario no puede tener el mismo rol dos veces en la misma división
        unique_together = ('usuario', 'division', 'rol')

    def __str__(self):
        return f'{self.usuario} → {self.division} ({self.get_rol_display()})'


class Entrenamiento(models.Model):
    division = models.ForeignKey(
        Division, on_delete=models.CASCADE, related_name='entrenamientos'
    )
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField(null=True, blank=True)
    sede = models.CharField(max_length=200)
    cancha = models.CharField(max_length=100, blank=True)
    estructura = models.TextField(blank=True)
    elementos_requeridos = models.TextField(blank=True)
    creado_por = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, related_name='entrenamientos_creados'
    )

    class Meta:
        verbose_name = 'entrenamiento'
        verbose_name_plural = 'entrenamientos'
        ordering = ['fecha', 'hora_inicio']

    def __str__(self):
        return f'{self.division} — {self.fecha} {self.hora_inicio}'


class TurnoGimnasio(models.Model):
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    # Nullable: algunos turnos son grupos externos sin división en el sistema
    division = models.ForeignKey(
        Division, on_delete=models.SET_NULL, null=True, blank=True, related_name='turnos_gimnasio'
    )
    grupo = models.CharField(max_length=100, blank=True)  # nombre libre si no hay división
    actividad = models.CharField(max_length=200)
    creado_por = models.ForeignKey(
        Usuario, on_delete=models.SET_NULL, null=True, related_name='turnos_gimnasio_creados'
    )

    class Meta:
        verbose_name = 'turno de gimnasio'
        verbose_name_plural = 'turnos de gimnasio'
        ordering = ['fecha', 'hora_inicio']

    def __str__(self):
        nombre = str(self.division) if self.division else self.grupo
        return f'{self.fecha} {self.hora_inicio}–{self.hora_fin} | {nombre}'

    def clean(self):
        # Valida superposición de turnos en el mismo día
        if not (self.hora_inicio and self.hora_fin and self.fecha):
            return
        qs = TurnoGimnasio.objects.filter(
            fecha=self.fecha,
            hora_inicio__lt=self.hora_fin,
            hora_fin__gt=self.hora_inicio,
        )
        if self.pk:
            qs = qs.exclude(pk=self.pk)
        if qs.exists():
            turno = qs.first()
            raise ValidationError(
                f'Este horario se superpone con el turno de {turno} '
                f'({turno.hora_inicio}–{turno.hora_fin}).'
            )


class PublicacionTablon(models.Model):
    division = models.ForeignKey(
        Division, on_delete=models.CASCADE, related_name='publicaciones'
    )
    autor = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, related_name='publicaciones_tablon'
    )
    contenido = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'publicación del tablón'
        verbose_name_plural = 'publicaciones del tablón'
        ordering = ['-fecha']

    def __str__(self):
        return f'{self.division} — {self.autor} ({self.fecha:%d/%m/%Y})'


class Adjunto(models.Model):
    TIPO = [
        ('foto', 'Foto'),
        ('video', 'Video'),
        ('link', 'Link'),
    ]

    publicacion = models.ForeignKey(
        PublicacionTablon, on_delete=models.CASCADE, related_name='adjuntos'
    )
    tipo = models.CharField(max_length=10, choices=TIPO)
    url = models.URLField()
    descripcion = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = 'adjunto'
        verbose_name_plural = 'adjuntos'

    def __str__(self):
        return f'{self.get_tipo_display()} — {self.url[:60]}'


class MensajePersonal(models.Model):
    destinatario = models.ForeignKey(
        Usuario, on_delete=models.CASCADE, related_name='mensajes_recibidos'
    )
    autor = models.ForeignKey(
        Usuario, on_delete=models.PROTECT, related_name='mensajes_enviados'
    )
    contenido = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)
    leido = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'mensaje personal'
        verbose_name_plural = 'mensajes personales'
        ordering = ['-fecha']

    def __str__(self):
        leido_str = '✓' if self.leido else '●'
        return f'{leido_str} {self.autor} → {self.destinatario} ({self.fecha:%d/%m/%Y})'
