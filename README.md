# Club La Tablada — Sistema de Gestión

Aplicación web para centralizar la información, comunicación y administración del Club La Tablada (Córdoba). Cubre rugby y hockey: fixture, noticias, entrenamientos, tablas de posiciones, agenda del gimnasio, perfil personal con estado de cuota y habilitación, tablón por división y mensajes de secretaría.

---

## Stack

| Capa | Tecnología |
|---|---|
| Backend | Python 3.13 · Django 6 |
| API | Django REST Framework · JWT (SimpleJWT) |
| Base de datos | SQLite (desarrollo) · PostgreSQL (producción) |
| Frontend clásico | Django templates |
| Frontend SPA | React 19 · Vite · React Router · Axios |

---

## Estructura del proyecto

```
config/          Configuración de Django (settings, urls, wsgi)
core/            App principal
  models.py      Todos los modelos de dominio
  serializers.py Serializers de DRF
  api_views.py   Vistas de la API REST
  api_urls.py    URLs de la API (/api/v1/)
  views.py       Vistas Django templates
  services.py    Lógica de negocio (cálculo de tabla de posiciones)
  admin.py       Configuración del panel de administración
docs/            Especificación del proyecto (análisis y diseño completo)
frontend/        SPA React + Vite
  src/
    api.js       Cliente Axios con interceptor JWT
    auth.js      Login / logout / isAuthenticated
    pages/       Feed, Calendario, Perfil, Mensajes
    components/  Nav con badge de mensajes no leídos
.env.example     Variables de entorno requeridas
requirements.txt Dependencias Python
```

---

## Puesta en marcha (desarrollo local)

### 1. Clonar y crear el entorno virtual

```bash
git clone <url-del-repo>
cd club-la-tablada
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Variables de entorno

```bash
cp .env.example .env
# Editar .env: alcanza con dejar los valores por defecto para desarrollo local
```

### 3. Base de datos y superusuario

```bash
python manage.py migrate
python manage.py createsuperuser
```

### 4. Levantar el backend

```bash
python manage.py runserver
# → http://localhost:8000
```

### 5. Levantar el frontend React (opcional)

```bash
cd frontend
npm install
npm run dev
# → http://localhost:5173  (proxy /api → Django en :8000)
```

---

## Variables de entorno (`.env`)

| Variable | Descripción | Ejemplo |
|---|---|---|
| `SECRET_KEY` | Clave secreta de Django | `django-insecure-...` |
| `DEBUG` | Modo debug | `True` / `False` |
| `DATABASE_URL` | Conexión a la base de datos | `sqlite:///db.sqlite3` · `postgres://user:pass@host/db` |
| `ALLOWED_HOSTS` | Hosts permitidos (coma separado) | `localhost,127.0.0.1` |
| `CORS_ALLOWED_ORIGINS` | Orígenes permitidos para la API | `http://localhost:5173` |

---

## Migar a PostgreSQL

1. Crear la base de datos en PostgreSQL:
   ```sql
   CREATE DATABASE club_tablada;
   CREATE USER tablada_user WITH PASSWORD 'contraseña';
   GRANT ALL PRIVILEGES ON DATABASE club_tablada TO tablada_user;
   ```
2. Actualizar `DATABASE_URL` en `.env`:
   ```
   DATABASE_URL=postgres://tablada_user:contraseña@localhost:5432/club_tablada
   ```
3. Ejecutar migraciones:
   ```bash
   python manage.py migrate
   ```

---

## API REST (`/api/v1/`)

Todos los endpoints requieren autenticación JWT salvo los de token.

### Autenticación

| Método | Endpoint | Descripción |
|---|---|---|
| `POST` | `/api/v1/auth/token/` | Obtener access + refresh token |
| `POST` | `/api/v1/auth/token/refresh/` | Renovar access token |

**Login de ejemplo:**
```bash
curl -X POST http://localhost:8000/api/v1/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin1234"}'
```

### Endpoints

| Método | Endpoint | Descripción |
|---|---|---|
| `GET` | `/api/v1/perfil/` | Datos del usuario, cuotas y habilitación |
| `GET` | `/api/v1/noticias/` | Feed de noticias activas |
| `GET` | `/api/v1/partidos/` | Fixture (`?estado=programado`, `?division=id`, `?torneo=id`) |
| `GET` | `/api/v1/mis-divisiones/` | Divisiones del usuario autenticado |
| `GET` | `/api/v1/divisiones/<id>/` | Detalle de división: entrenamientos + tabla de posiciones |
| `GET·POST` | `/api/v1/divisiones/<id>/tablon/` | Publicaciones del tablón (POST solo entrenador/manager) |
| `GET` | `/api/v1/entrenamientos/` | Próximos entrenamientos de las divisiones del usuario |
| `GET` | `/api/v1/gimnasio/` | Agenda del gimnasio (`?semana=0` = semana actual, `-1` = anterior) |
| `GET` | `/api/v1/mensajes/` | Mensajes personales recibidos (marca como leídos al listar) |
| `GET` | `/api/v1/mensajes/no-leidos/` | Cantidad de mensajes no leídos |

---

## Panel de administración

Disponible en `/admin/`. Desde ahí se gestiona toda la carga de datos:

- **Usuarios** — alta, edición, asignación de membresías por división
- **Estructura** — deportes, divisiones, equipos, torneos (con reglas de puntuación configurables)
- **Fixture** — partidos, resultados
- **Noticias** — publicación y baja
- **Cuotas y habilitaciones** — carga por secretaría/contaduría
- **Gimnasio** — turnos semanales (con validación de superposición)
- **Tablón y mensajes** — moderación

---

## Modelo de dominio

Jerarquía principal: `Deporte → División → Equipo → Torneo → Partido`

Roles del club (campo en `Usuario`): `socio` · `administrador` · `secretaria` · `profesor_gimnasio`

Roles deportivos (en `Membresia`): `jugador` · `entrenador` · `manager`
Un mismo usuario puede tener roles distintos en distintas divisiones.

La **tabla de posiciones** se calcula al vuelo desde los resultados cargados, aplicando las reglas de puntuación de cada torneo (puntos por victoria/empate/derrota, bonus ofensivo por tries o margen, bonus defensivo por margen de derrota). No se persiste.

---

## Build del frontend para producción

```bash
cd frontend
npm run build
# Genera frontend/dist/ — Django lo sirve como archivos estáticos
```

```bash
# Recolectar estáticos de Django
python manage.py collectstatic
```

---

## Comandos útiles

```bash
# Activar entorno virtual
source .venv/bin/activate

# Servidor de desarrollo
python manage.py runserver

# Crear migraciones después de cambiar modelos
python manage.py makemigrations
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Frontend (desarrollo)
cd frontend && npm run dev

# Frontend (producción)
cd frontend && npm run build
```
