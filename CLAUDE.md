# Club La Tablada — Sistema de Gestión

Aplicación web para centralizar la información, comunicación y administración del Club La Tablada (Córdoba): fixture, noticias, entrenamientos, perfiles de jugadores, estado de cuota y habilitación.

## Especificación completa

`docs/Analisis_Diseno_Club_La_Tablada.md` — análisis, casos de uso, modelo de datos, arquitectura y plan de iteraciones.

## Stack

- **Backend:** Python + Django
- **Base de datos:** PostgreSQL (SQLite en desarrollo local)
- **Frontend:** Django templates (Fases 0–2) → Django REST Framework + React (Fase 3)

## Estructura del proyecto

```
config/          Django project (settings, urls, wsgi)
core/            App principal con los modelos de dominio
docs/            Especificación del proyecto
.venv/           Entorno virtual Python (no incluido en git)
```

## Modelo de dominio (Sección 9 de la spec)

Jerarquía principal: `Deporte → División → Equipo → Torneo → Partido`

Roles del club (campo en `Usuario`): socio / administrador / secretaria / profesor_gimnasio

Roles deportivos (en `Membresia`): jugador / entrenador / manager
Un mismo usuario puede tener roles distintos en distintas divisiones.

## Plan de iteraciones

| Iteración | Contenido |
|---|---|
| 0 | Fundaciones: modelos base, autenticación, RBAC, admin de Django |
| 1 | Feed de noticias, fixture/calendario, perfil personal (cuota y habilitación) |
| 2 | Entrenamientos, tablas de posiciones, agenda del gimnasio |
| 3 | Tablón de división con adjuntos, mensajes personales, DRF + React |

## Comandos útiles

```bash
source .venv/bin/activate
python manage.py runserver
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```
