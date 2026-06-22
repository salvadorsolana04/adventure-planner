# Sistema de Gestión — Club La Tablada de Córdoba
## Documento de Análisis y Diseño

**Autor:** Salvador Solana
**Tipo de proyecto:** Desarrollo individual con fines de aprendizaje (backend + frontend en Python)
**Versión:** 0.1 (en construcción)

---

### Estado del documento

Este documento se construye de forma iterativa. El estado de cada sección:

| Sección | Estado |
|---|---|
| 1. Dominio y propósito | Completa |
| 2. Alcance y faseo del proyecto | Completa |
| 3. Actores del sistema | Completa |
| 4. Requerimientos funcionales | Completa |
| 5. Requerimientos no funcionales | Completa |
| 6. Temas, épicas e historias de usuario | Completa |
| 7. Casos de uso | Completa |
| 8. Diagramas (SSD, actividades, estados) | Completa |
| 9. Modelo de datos | Completa |
| 10. Arquitectura y decisiones tecnológicas | Completa |
| 11. Plan de iteraciones | Completa |

---

## 1. Dominio y propósito

El Club La Tablada es un club deportivo multidisciplinario de Córdoba que nuclea varias disciplinas. El diseño de este sistema cubre **rugby y hockey**; el tenis queda como disciplina a incorporar más adelante, una vez relevada su información. Cada disciplina se organiza en divisiones, con jugadores, entrenadores y managers.

**Problema actual.** La información del club está dispersa y desactualizada. El fixture circula en PDFs que no siempre están al día, la comunicación de cada división ocurre por canales informales (grupos sueltos de mensajería), la información de los entrenamientos no tiene un lugar único, y un jugador no tiene forma simple de consultar el estado de su cuota o si sus papeles para jugar están en regla.

**Propósito del sistema.** Centralizar en una única aplicación la información y la comunicación del club, cubriendo cuatro grandes necesidades:

- **Informativa:** un feed con noticias, resultados y eventos del club.
- **Comunicacional:** un canal por división para coordinar entrenamientos, eventos y consignas, con soporte para compartir material (fotos, videos, links).
- **Deportiva-operativa:** información de entrenamientos y un fixture/calendario accesible y siempre actualizado.
- **Administrativa:** un perfil personal donde cada jugador consulta el estado de su cuota, su habilitación para jugar y mensajes de secretaría/contaduría.

---

## 2. Alcance y faseo del proyecto

Al ser un sistema amplio desarrollado por una sola persona con fines de aprendizaje, el alcance se organiza en fases incrementales. Cada fase entrega algo funcional y demostrable, e introduce conceptos técnicos de dificultad creciente.

**Fase 0 — Fundaciones.** Modelo de datos, autenticación, sistema de roles y la estructura club → deporte → división → membresía. Es la base sobre la que se apoya todo lo demás.

**Fase 1 — MVP visible.** Feed de noticias, fixture/calendario y perfil personal (estado de cuota y de habilitación). Predomina la lectura de datos y la carga desde un panel de administración. Resuelve de inmediato el dolor del fixture desactualizado.

**Fase 2 — Operación deportiva.** Sección por división con la información de entrenamientos (horario, sede, cancha, estructura, elementos a llevar), con permisos finos por rol (el entrenador carga, el jugador consulta).

**Fase 3 — Comunicación.** Chat informativo por división con soporte de adjuntos (fotos, videos, links) y mensajes personales de secretaría/contaduría. Es la fase técnicamente más exigente (tiempo real y almacenamiento de archivos); en el MVP el "chat" puede arrancar como un tablón de anuncios y evolucionar a tiempo real después.

**Fuera de alcance (por ahora).** El sistema **consulta** el estado de cuota y deuda, pero **no procesa pagos online**: la cobranza sigue siendo externa. Tampoco contempla gestión de socios no deportivos ni venta de entradas.

### 2.1 Secciones de la aplicación (arquitectura de información)

Conviene distinguir dos vistas del sistema. Los **módulos funcionales** (usados en el análisis: requerimientos, historias, casos de uso) agrupan la lógica de negocio. Las **secciones de la aplicación** son lo que el usuario ve y navega en el menú. Una sección puede contener varios módulos funcionales. El mapeo:

| Sección de la app | Qué ve el usuario | Módulos funcionales que la componen |
|---|---|---|
| Inicio (Feed) | Noticias, resultados del fin de semana y eventos del club | Feed / Noticias |
| Mi División | Tablón del entrenador/manager con recordatorios, información de entrenamientos y las tablas de posiciones de los equipos de la división | Comunicación + Entrenamientos + Tablas |
| Calendario | Fixture de todos los equipos, con filtro por equipo, división o deporte | Fixture |
| Gimnasio | Agenda de ocupación del gimnasio por día y horario | Gimnasio |
| Mi Perfil | Datos personales, estado de cuota, habilitación y mensajes de secretaría | Perfil y administración |

La gestión administrativa (alta de usuarios, estructura de divisiones, carga de fixture) es transversal y se accede desde paneles propios de cada rol, no desde el menú principal del jugador.

---

## 3. Actores del sistema

| Actor | Descripción |
|---|---|
| Jugador | Miembro de una o más divisiones. Consulta feed, fixture, info de entrenamiento de su división, su perfil (cuota, habilitación) y participa del canal de su división. |
| Entrenador | Asociado a una división. Carga y edita la información de entrenamientos y publica consignas en el canal de la división. |
| Manager | Asociado a una división. Coordina información logística y de comunicación de la división. |
| Profesor de gimnasio | Gestiona la agenda de ocupación del gimnasio del club (turnos por día, horario, división y actividad). |
| Secretaría / Contaduría | Carga estados de cuota y habilitación, publica noticias del club y envía mensajes personales a los jugadores. |
| Administrador | Gestiona usuarios, roles, la estructura de deportes y divisiones, y la carga del fixture anual. |
| Visitante (público) | Puede consultar el fixture sin necesidad de iniciar sesión (a confirmar según privacidad deseada). |

Un mismo usuario puede tener distintos roles en distintas divisiones (por ejemplo, jugador en Primera y entrenador en una división menor). Esa relación se modela mediante la entidad **Membresía**, que vincula usuario y división con un rol específico.

---

## 4. Requerimientos funcionales

Los requerimientos funcionales describen qué debe hacer el sistema. Se agrupan en módulos que reflejan las necesidades de la Sección 1.

| ID | Descripción | Módulo |
|---|---|---|
| RF-01 | El sistema debe permitir crear, editar y desactivar usuarios con roles asignados (jugador, entrenador, manager, secretaría, administrador). | Usuarios y acceso |
| RF-02 | El sistema debe permitir autenticación mediante usuario y contraseña, controlando el acceso según el rol. | Usuarios y acceso |
| RF-03 | El sistema debe permitir asociar un usuario a una o más divisiones, cada asociación con un rol específico (membresía). | Usuarios y acceso |
| RF-04 | El sistema debe mostrar una página principal (feed) con noticias del club: resultados del fin de semana, eventos próximos y publicaciones. | Feed / Noticias |
| RF-05 | El sistema debe permitir a secretaría/administración publicar y editar noticias del feed. | Feed / Noticias |
| RF-06 | El sistema debe organizar el club en deportes y divisiones, y permitir a cada usuario acceder a la página de su división. | Estructura deportiva |
| RF-07 | El sistema debe ofrecer un canal de comunicación por división donde se informen eventos, entrenamientos, mensajes generales y consignas. | Comunicación |
| RF-08 | El canal de división debe permitir compartir links, fotos y videos. | Comunicación |
| RF-09 | El sistema debe permitir a secretaría/contaduría enviar mensajes personales a un jugador. | Comunicación |
| RF-10 | El sistema debe permitir al entrenador cargar la información de un entrenamiento: horario de inicio y fin, sede, cancha, estructura del entrenamiento y elementos requeridos ese día. | Entrenamientos |
| RF-11 | El sistema debe permitir al jugador consultar la información del entrenamiento de su división. | Entrenamientos |
| RF-12 | El sistema debe permitir cargar el fixture de la temporada a principio de año. | Fixture / Calendario |
| RF-13 | El sistema debe mostrar un calendario con los partidos: próximas fechas, fechas libres, sede de cada partido y resultado una vez jugado. | Fixture / Calendario |
| RF-14 | El sistema debe permitir consultar el fixture de otras divisiones y deportes, no solo el propio. | Fixture / Calendario |
| RF-15 | El sistema debe permitir al jugador ver su perfil personal. | Perfil y administración |
| RF-16 | El sistema debe permitir al jugador consultar el estado de su cuota o deuda con el club. | Perfil y administración |
| RF-17 | El sistema debe permitir al jugador consultar el estado de su habilitación para jugar (papeles al día o no). | Perfil y administración |
| RF-18 | El sistema debe permitir a secretaría/contaduría cargar y actualizar el estado de cuota y de habilitación de cada jugador. | Perfil y administración |
| RF-19 | El sistema debe permitir al profesor de gimnasio definir el horario de apertura del gimnasio por día y cargar los bloques de ocupación (horario de inicio y fin, división o grupo que lo ocupa y actividad). | Gimnasio |
| RF-20 | El sistema debe permitir al profesor de gimnasio editar o cancelar un turno de gimnasio. | Gimnasio |
| RF-21 | El sistema debe permitir a cualquier miembro del club consultar la agenda del gimnasio por día, viendo la ocupación (horario y división) e identificando los horarios libres. | Gimnasio |
| RF-22 | El sistema debe permitir que una división tenga uno o más equipos (por ejemplo, A y B), y que cada equipo participe en un torneo. | Estructura deportiva |
| RF-23 | El sistema debe permitir configurar cada torneo con sus propias reglas de puntuación (puntos por victoria, empate y derrota, y criterios de punto bonus ofensivo y defensivo), de forma independiente por torneo. | Tablas de posiciones |
| RF-24 | El sistema debe permitir consultar el calendario filtrando por equipo, división o deporte. | Fixture / Calendario |
| RF-25 | El sistema debe permitir al entrenador o manager cargar los resultados de los partidos de cada fecha del torneo en que participa su equipo. | Tablas de posiciones |
| RF-26 | El sistema debe calcular y actualizar automáticamente la tabla de posiciones a partir de los resultados cargados, aplicando las reglas de puntuación del torneo correspondiente. | Tablas de posiciones |
| RF-27 | El sistema debe permitir consultar la tabla de posiciones de cada equipo o torneo. | Tablas de posiciones |

---

## 5. Requerimientos no funcionales

Los requerimientos no funcionales son restricciones de calidad sobre el sistema y su desarrollo.

| ID | Descripción | Categoría |
|---|---|---|
| RNF-01 | Las contraseñas deben almacenarse encriptadas mediante funciones de hash, nunca en texto plano. | Seguridad |
| RNF-02 | El acceso a las funcionalidades debe estar controlado mediante un esquema de roles (RBAC). | Seguridad |
| RNF-03 | Los datos sensibles (estado de cuota, deuda y habilitación) deben ser visibles únicamente para el propio jugador y para los roles autorizados (secretaría/contaduría, administración). | Seguridad / Privacidad |
| RNF-04 | El sistema debe validar todos los datos ingresados por los usuarios para prevenir datos inválidos e inyecciones. | Seguridad |
| RNF-05 | La interfaz debe ser responsive y priorizar el uso desde el teléfono móvil, ya que los usuarios principales son jugadores que la consultan desde el celular. | Usabilidad |
| RNF-06 | La arquitectura será cliente-servidor. En la fase inicial el sistema puede resolverse como una aplicación web monolítica; al incorporar el chat y una experiencia tipo app, evoluciona a una API consumida por un frontend separado. | Arquitectura |
| RNF-07 | El backend se desarrollará en Python con el framework Django. | Tecnología |
| RNF-08 | La base de datos será relacional (PostgreSQL). | Tecnología |
| RNF-09 | El sistema debe contar con almacenamiento para archivos adjuntos (fotos y videos compartidos en los canales). | Tecnología |
| RNF-10 | El sistema debe ser modular para permitir sumar nuevas disciplinas y divisiones sin rediseñar el núcleo. | Escalabilidad / Mantenibilidad |

**Alcance de disciplinas (resuelto):** el diseño cubre rugby y hockey. El modelo se mantiene modular (RNF-10) para incorporar tenis más adelante. **Pendiente:** la definición precisa de plataforma (web responsive vs. app móvil) se resuelve al cerrar la Sección 10 (arquitectura).

---

## 6. Temas, épicas e historias de usuario

### 6.1 Criterios para las historias de usuario

Una Historia de Usuario (HU) es la unidad mínima de valor entregable. Cada HU sigue los criterios INVEST (Independiente, Negociable, Valiosa, Estimable, Pequeña, Testeable) y se acompaña de criterios de aceptación verificables en formato DADO / CUANDO / ENTONCES. Las tareas puramente técnicas (por ejemplo, "crear la tabla usuarios en la base de datos") no son historias: son tareas y se ubican en el plan de iteraciones (Sección 11).

Al tratarse de un desarrollo individual, las historias no se estiman en story points de equipo. El objetivo de esta sección es definir el *qué* y el *para qué* de cada funcionalidad, no medir velocidad.

### 6.2 Temas, épicas e historias

#### Tema 1: Gestión de usuarios, roles y estructura del club

Abarca el control de acceso y la organización del club en deportes y divisiones. Es la base sobre la que operan todos los demás temas.

**Épica 1.1 — Administración de usuarios**

*Como administrador, quiero crear usuarios con un rol asignado para que cada miembro acceda al sistema según su función.*
- DADO que estoy en la gestión de usuarios, CUANDO completo los datos obligatorios (nombre, email, rol) y confirmo, ENTONCES el usuario queda creado y puede iniciar sesión.
- DADO que creo un usuario, CUANDO ingreso un email que ya existe, ENTONCES el sistema rechaza la operación e informa el duplicado.

*Como administrador, quiero desactivar usuarios para revocar el acceso sin perder su historial.*
- DADO que desactivo un usuario, CUANDO confirmo, ENTONCES el usuario no puede iniciar sesión, pero sus datos y participaciones anteriores se conservan.

**Épica 1.2 — Membresías (usuario ↔ división)**

*Como administrador, quiero asociar un usuario a una o más divisiones con un rol en cada una, para reflejar que una persona puede tener funciones distintas según la división.*
- DADO que asocio un usuario a una división, CUANDO selecciono el rol (jugador, entrenador o manager) y confirmo, ENTONCES el usuario aparece como miembro de esa división con ese rol.
- DADO que un usuario ya es jugador en una división, CUANDO lo asocio como entrenador a otra división, ENTONCES ambas membresías coexisten sin conflicto.

**Épica 1.3 — Autenticación y control de acceso**

*Como usuario, quiero iniciar sesión con mis credenciales para acceder a las funcionalidades de mi rol.*
- DADO que ingreso credenciales correctas, CUANDO confirmo, ENTONCES el sistema me autentica y me muestra la vista correspondiente a mi rol.
- DADO que ingreso una contraseña incorrecta, CUANDO intento entrar, ENTONCES el sistema rechaza el acceso con un mensaje genérico, sin indicar qué campo falló.
- DADO que mi cuenta está desactivada, CUANDO intento iniciar sesión, ENTONCES el acceso se niega aunque la contraseña sea correcta.

**Épica 1.4 — Estructura de deportes y divisiones**

*Como administrador, quiero gestionar los deportes (rugby, hockey) y sus divisiones para reflejar la organización real del club.*
- DADO que creo una división, CUANDO la asocio a un deporte y le doy un nombre, ENTONCES queda disponible para asignarle miembros, fixture y entrenamientos.

#### Tema 2: Información y novedades del club (feed)

Abarca la página principal y la publicación de novedades.

**Épica 2.1 — Publicación de noticias**

*Como secretaría, quiero publicar noticias (resultados, eventos, publicaciones del club) para mantener informados a los miembros.*
- DADO que publico una noticia, CUANDO completo título y contenido y confirmo, ENTONCES la noticia aparece en el feed con su fecha.

*Como secretaría, quiero editar o dar de baja una noticia para corregir o retirar información.*

**Épica 2.2 — Consulta del feed**

*Como usuario, quiero ver el feed con las novedades recientes para enterarme de lo que pasa en el club.*
- DADO que accedo a la página principal, CUANDO se carga el feed, ENTONCES veo las noticias ordenadas de más reciente a más antigua, incluyendo resultados del fin de semana y eventos próximos.

#### Tema 3: Fixture y calendario deportivo

Resuelve el problema central del PDF desactualizado: un fixture único, accesible y siempre al día.

**Épica 3.1 — Carga del fixture**

*Como administrador, quiero cargar el fixture de la temporada a principio de año para que quede disponible y actualizado para todos.*
- DADO que cargo un partido, CUANDO indico división, fecha, rival, sede y condición (local/visitante) y confirmo, ENTONCES el partido queda registrado en el calendario.

*Como administrador, quiero cargar el resultado de un partido una vez jugado para que se refleje en el feed y el calendario.*

**Épica 3.2 — Consulta del calendario**

*Como jugador, quiero ver las próximas fechas y mis fechas libres para organizar mi agenda.*
- DADO que accedo al calendario de mi división, CUANDO se carga, ENTONCES veo los próximos partidos con fecha y sede, y se distinguen las fechas en las que mi división no juega.

*Como usuario, quiero consultar el fixture de otras divisiones y deportes para seguir al resto del club.*
- DADO que estoy en el calendario, CUANDO selecciono otra división o deporte, ENTONCES veo su fixture con la misma información.

#### Tema 4: Operación deportiva de la división (entrenamientos)

**Épica 4.1 — Gestión de entrenamientos**

*Como entrenador, quiero cargar la información de un entrenamiento (horario de inicio y fin, sede, cancha, estructura y elementos requeridos) para que los jugadores sepan qué esperar y qué llevar.*
- DADO que cargo un entrenamiento, CUANDO completo horario, sede y cancha y, si corresponde, los elementos especiales a llevar (por ejemplo, zapatillas de gimnasio o toalla para el hielo) y confirmo, ENTONCES el entrenamiento queda visible para los miembros de la división.

*Como entrenador, quiero editar un entrenamiento ya cargado para reflejar cambios de último momento.*

**Épica 4.2 — Consulta de entrenamientos**

*Como jugador, quiero consultar el entrenamiento de mi división para saber el horario, el lugar y qué llevar.*
- DADO que accedo a la sección de entrenamientos de mi división, CUANDO se carga, ENTONCES veo el próximo entrenamiento con horario, sede, cancha, estructura y elementos requeridos.

#### Tema 5: Comunicación de la división y mensajería

**Épica 5.1 — Canal de la división**

*Como miembro de una división, quiero ver y participar del canal informativo para coordinar entrenamientos, eventos y consignas.*
- DADO que soy miembro de una división, CUANDO accedo a su canal, ENTONCES veo los mensajes.
- DADO que no soy miembro de una división, CUANDO intento acceder a su canal, ENTONCES el sistema no me lo permite.

*Como miembro, quiero compartir links, fotos y videos en el canal para distribuir material del partido o del entrenamiento.*
- DADO que escribo un mensaje, CUANDO adjunto una foto, un video o un link y envío, ENTONCES el adjunto queda disponible para los demás miembros de la división.

**Épica 5.2 — Mensajería personal**

*Como secretaría/contaduría, quiero enviar un mensaje personal a un jugador para comunicar temas individuales.*

*Como jugador, quiero ver los mensajes personales que me envió secretaría para estar al tanto de temas administrativos.*
- DADO que secretaría me envió un mensaje, CUANDO accedo a mi perfil, ENTONCES veo el mensaje, y ningún otro jugador puede verlo.

#### Tema 6: Gestión administrativa del jugador (cuotas y habilitación)

Maneja datos sensibles, por lo que la visibilidad está restringida al propio jugador y a los roles autorizados (RNF-03).

**Épica 6.1 — Estado de cuota**

*Como jugador, quiero consultar el estado de mi cuota o deuda para saber si estoy al día con el club.*
- DADO que accedo a mi perfil, CUANDO consulto mi cuota, ENTONCES veo mi estado actual (al día / con deuda) y, si corresponde, el monto adeudado; solo yo y los roles autorizados podemos ver esta información.

*Como secretaría/contaduría, quiero cargar y actualizar el estado de cuota de cada jugador para mantenerlo informado.*

**Épica 6.2 — Habilitación para jugar**

*Como jugador, quiero consultar si mis papeles están al día para saber si estoy habilitado para jugar.*
- DADO que accedo a mi perfil, CUANDO consulto mi habilitación, ENTONCES veo si estoy habilitado o qué requisito me falta.

*Como secretaría, quiero actualizar el estado de habilitación de un jugador para reflejar su situación real.*

**Épica 6.3 — Perfil personal**

*Como jugador, quiero ver mi perfil con mis datos, mi división, mi estado de cuota y mi habilitación reunidos en un solo lugar.*

#### Tema 7: Agenda del gimnasio

El gimnasio es un recurso compartido del club, de **uso libre** (no se reservan turnos). Su agenda es puramente informativa: el profesor de gimnasio publica el horario de apertura del día y los bloques en que alguna división lo ocupa —coordinados con cada entrenador por fuera de la app—, y cualquier miembro la consulta para decidir cuándo ir y si prefiere coincidir o no con un grupo.

**Épica 7.1 — Gestión de la agenda del gimnasio**

*Como profesor de gimnasio, quiero cargar los turnos de ocupación del gimnasio para que todos sepan cuándo está ocupado y por qué grupo.*
- DADO que cargo un turno, CUANDO indico día, horario de inicio y fin, división/grupo y actividad y confirmo, ENTONCES el turno aparece en la agenda del gimnasio.
- DADO que dos turnos se superponen en día y horario, CUANDO intento guardarlos, ENTONCES el sistema advierte la superposición.

*Como profesor de gimnasio, quiero editar o cancelar un turno para reflejar cambios en la planificación.*

**Épica 7.2 — Consulta de la agenda**

*Como miembro del club, quiero consultar la agenda del gimnasio para ver cuándo está ocupado y por qué grupo, y así elegir cuándo ir.*
- DADO que accedo a la sección Gimnasio, CUANDO selecciono un día, ENTONCES veo los turnos ocupados con su horario y división, y se distinguen los horarios libres.

#### Tema 8: Equipos, torneos y tablas de posiciones

Una división tiene uno o más equipos (por ejemplo, M17-A y M17-B), y cada equipo juega un torneo distinto, con sus propias reglas de puntuación. La tabla de posiciones se calcula automáticamente a partir de los resultados cargados.

**Épica 8.1 — Estructura de equipos y torneos**

*Como administrador, quiero registrar los equipos de cada división y el torneo que juega cada uno, para reflejar que M17-A y M17-B compiten en zonas distintas.*

*Como administrador, quiero configurar las reglas de puntuación de cada torneo para que la tabla se calcule según corresponda a ese torneo.*
- DADO que configuro un torneo, CUANDO defino los puntos por victoria, empate y derrota y los criterios de bonus (ofensivo y defensivo), ENTONCES esas reglas se aplican al calcular su tabla.

**Épica 8.2 — Carga de resultados y cálculo de la tabla**

*Como entrenador o manager, quiero cargar los resultados de los partidos de la fecha para que la tabla se actualice sola.*
- DADO que cargo el resultado de un partido, CUANDO confirmo, ENTONCES el sistema aplica las reglas del torneo (puntos por resultado y bonus) y recalcula la tabla de posiciones automáticamente.

*Como miembro del club, quiero ver la tabla de posiciones actualizada de los equipos de mi división.*
- DADO que accedo a la sección Mi División, CUANDO consulto las tablas, ENTONCES veo la posición, los puntos y los partidos de cada equipo según los resultados cargados.

**Épica 8.3 — Calendario filtrable**

*Como usuario, quiero ver el calendario con el fixture de todos los equipos y filtrarlo por equipo, división o deporte, para encontrar rápido lo que busco.*
- DADO que estoy en el Calendario, CUANDO selecciono un equipo (por ejemplo, "ver fixture M17-A"), ENTONCES el calendario muestra solo los partidos de ese equipo.

---

## 7. Casos de uso

Los casos de uso se derivan de las historias de la Sección 6. Reflejan las decisiones de diseño acordadas: alta de usuarios gestionada por el club, canal de división como tablón informativo, fixture cargado por administración con edición acotada por división para entrenador/manager, y notificaciones como funcionalidad de fase futura.

### 7.1 Actores

| Actor | Rol en el sistema |
|---|---|
| Administrador | Gestiona usuarios, estructura de deportes/divisiones y la carga del fixture anual. |
| Secretaría / Contaduría | Da de alta jugadores, publica noticias, carga estados de cuota y habilitación, envía mensajes personales. |
| Entrenador | Carga y edita entrenamientos de su división; publica en el tablón; puede editar el fixture de su división ante cambios. |
| Manager | Publica en el tablón de su división; puede editar el fixture de su división ante cambios. |
| Profesor de gimnasio | Gestiona la agenda de ocupación del gimnasio. |
| Jugador | Consulta feed, fixture, entrenamientos de su división, su perfil (cuota y habilitación) y el tablón de su división. |
| Visitante (público) | Consulta el fixture sin iniciar sesión. Sin acceso a datos internos. |
| Sistema | Dispara notificaciones automáticas (entrenamiento nuevo, cambio de fixture, cuota vencida). *Fase futura.* |

Los casos de uso comunes a cualquier rol autenticado (iniciar sesión, ver el feed, ver el fixture propio) se modelan sobre un actor generalizado **Usuario autenticado**, del que heredan Jugador, Entrenador, Manager, Secretaría y Administrador.

### 7.2 Catálogo de casos de uso

**Módulo 1 — Usuarios y acceso**

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-01 | Dar de alta usuario | Administrador / Secretaría | «include» CU-02 (toda alta asigna al menos una membresía) |
| CU-02 | Asignar membresía (usuario ↔ división + rol) | Administrador | Permite múltiples membresías por usuario |
| CU-03 | Editar usuario | Administrador | |
| CU-04 | Desactivar usuario | Administrador | Conserva el historial |
| CU-05 | Iniciar sesión | Usuario autenticado | Niega acceso si la cuenta está desactivada |
| CU-06 | Gestionar deportes y divisiones | Administrador | |

**Módulo 2 — Feed / Noticias**

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-07 | Publicar noticia | Secretaría | |
| CU-08 | Editar / dar de baja noticia | Secretaría | |
| CU-09 | Consultar feed | Usuario autenticado | Orden cronológico inverso |

**Módulo 3 — Fixture / Calendario**

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-10 | Cargar fixture de la temporada | Administrador | |
| CU-11 | Editar partido (cambio / cancelación) | Administrador, Entrenador o Manager | Entrenador/Manager solo sobre su división. Registra autor y fecha del cambio. «extend» CU-29 (dispara aviso) |
| CU-12 | Cargar resultado de partido | Administrador | «extend» publicar resultado en el feed |
| CU-13 | Consultar calendario propio | Jugador | Muestra próximas fechas y fechas libres |
| CU-14 | Consultar fixture de otra división / deporte | Usuario autenticado | |
| CU-15 | Consultar fixture público | Visitante | Sin login |

**Módulo 4 — Entrenamientos**

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-16 | Cargar entrenamiento | Entrenador | Incluye horario, sede, cancha, estructura y elementos requeridos |
| CU-17 | Editar entrenamiento | Entrenador | Para cambios de último momento |
| CU-18 | Consultar entrenamiento de mi división | Jugador | |

**Módulo 5 — Comunicación**

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-19 | Publicar en el tablón de la división | Entrenador / Manager | «extend» CU-20a (adjuntar foto/video/link) |
| CU-20 | Consultar el tablón de la división | Miembro de la división | Acceso restringido a miembros |
| CU-21 | Enviar mensaje personal a un jugador | Secretaría / Contaduría | |
| CU-22 | Consultar mensajes personales | Jugador | Visibles solo para el destinatario |

**Módulo 6 — Perfil y administración**

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-23 | Consultar perfil personal | Jugador | Reúne datos, división, cuota y habilitación |
| CU-24 | Consultar estado de cuota | Jugador | Dato sensible (RNF-03) |
| CU-25 | Cargar / actualizar estado de cuota | Secretaría / Contaduría | |
| CU-26 | Consultar estado de habilitación | Jugador | Dato sensible (RNF-03) |
| CU-27 | Actualizar estado de habilitación | Secretaría | |

**Módulo 7 — Gimnasio**

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-31 | Cargar turno de gimnasio | Profesor de gimnasio | Día, horario, división y actividad. Advierte superposición |
| CU-32 | Editar / cancelar turno de gimnasio | Profesor de gimnasio | |
| CU-33 | Consultar agenda del gimnasio | Miembro del club | Muestra ocupación y horarios libres |

**Módulo 8 — Equipos, torneos y tablas de posiciones**

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-34 | Registrar equipos de una división y asignarlos a un torneo | Administrador | Una división tiene uno o más equipos |
| CU-35 | Configurar reglas de puntuación de un torneo | Administrador | Puntos por resultado y criterios de bonus |
| CU-36 | Cargar / editar resultados de los partidos del torneo | Entrenador / Manager | «include» CU-37 (recalcula la tabla) |
| CU-37 | Recalcular la tabla de posiciones | Sistema (evento interno) | Disparado por CU-36; aplica las reglas del torneo |
| CU-38 | Consultar tabla de posiciones | Usuario autenticado | |
| CU-39 | Consultar calendario filtrado por equipo / división / deporte | Usuario autenticado | |

**Módulo 9 — Notificaciones (Sistema)** · *fase futura*

| ID | Caso de uso | Actor principal | Relaciones / notas |
|---|---|---|---|
| CU-28 | Notificar nuevo entrenamiento | Sistema | Disparado por CU-16 |
| CU-29 | Notificar cambio / cancelación de fixture | Sistema | Disparado por CU-11 |
| CU-30 | Notificar cuota vencida o mensaje de secretaría | Sistema | Disparado por CU-25 / CU-21 |

### 7.3 Notas de modelado

- **«include»** se usa para lo obligatorio encadenado: dar de alta un usuario (CU-01) siempre incluye asignarle al menos una membresía (CU-02), porque un usuario sin división no tiene sentido en el club.
- **«extend»** se usa para lo opcional: adjuntar material a una publicación del tablón, publicar un resultado en el feed, o disparar un aviso al editar un partido. El caso base funciona sin la extensión.
- **Edición de fixture (CU-11):** es el caso con la regla de permisos más fina. El administrador puede editar cualquier partido; el entrenador y el manager, solo los de su división. Todo cambio registra autor y fecha (auditoría) y, en fase futura, dispara la notificación CU-29.
- **Gimnasio (CU-31 a CU-33):** el gimnasio es de uso libre; la app no gestiona reservas, solo informa la ocupación. El alta y la edición de la agenda son exclusivas del profesor de gimnasio. Cada bloque vincula el gimnasio con una división en un día y franja horaria (futura entidad `TurnoGimnasio` en el modelo de datos).
- **Equipos y torneos:** el modelo incorpora la cadena Deporte → División → **Equipo** → **Torneo** → Partido → Tabla. Una división tiene uno o más equipos; cada equipo participa en un torneo; el fixture y la tabla cuelgan del equipo/torneo, no directamente de la división.
- **Reglas de puntuación configurables (CU-35):** cada torneo guarda sus propias reglas (puntos por victoria/empate/derrota y criterios de bonus). No están fijas en el código: rugby Primera, rugby M14 y hockey pueden puntuar distinto. Esto hace al sistema reutilizable para cualquier torneo.
- **Recálculo de la tabla (CU-37):** es un evento interno del sistema disparado por la carga de un resultado (CU-36), no una acción que el usuario ejecute aparte. Es el mismo patrón que el descuento automático de stock del informe del concesionario: una consecuencia, no un paso manual.
- **Actor Sistema:** el Módulo 9 queda modelado para dar trazabilidad, pero su implementación se pospone a una fase posterior al MVP.

---

## 8. Diagramas

Siguiendo el criterio del informe del concesionario, no se diagraman los 39 casos de uso, sino los flujos más representativos del sistema. Para el club, los más ricos son el ciclo de vida del partido y el flujo de carga de resultado con recálculo automático de la tabla.

### 8.1 Diagrama de estados — Partido

El partido es la entidad con ciclo de vida más claro del sistema.

```mermaid
stateDiagram-v2
    [*] --> Programado
    Programado --> Programado: reprogramar (registra autor y fecha)
    Programado --> Cancelado: cancelar
    Programado --> Jugado: se disputa
    Jugado --> ConResultado: cargar resultado (recalcula la tabla)
    ConResultado --> [*]
    Cancelado --> [*]
```

### 8.2 Diagrama de secuencia del sistema (SSD) — Cargar resultado y recalcular tabla

Es el flujo más representativo del comportamiento dinámico: la carga de un resultado dispara el recálculo de la tabla como **evento interno** del sistema (no como una acción que el usuario ejecute aparte). Es el mismo patrón que el descuento automático de stock del informe del concesionario.

```mermaid
sequenceDiagram
    actor EM as Entrenador/Manager
    participant S as :Sistema
    EM->>S: consultarPartidosFecha(torneoId, fecha)
    S-->>EM: listaPartidos
    EM->>S: cargarResultado(partidoId, puntosLocal, puntosVisitante, triesLocal, triesVisitante)
    Note over S: Evento interno: aplica las reglas<br/>del torneo y recalcula la tabla
    S-->>EM: resultadoRegistrado, tablaActualizada
```

### 8.3 Diagrama de actividad — Alta de usuario con membresía

Muestra las dos validaciones independientes (formato y unicidad de email) y el «include» del alta de membresía.

```mermaid
flowchart TD
    A([Inicio]) --> B[Ingresar datos del usuario y su rol/división]
    B --> C{¿Datos válidos?}
    C -->|No| E[Error de validación]
    C -->|Sí| D{¿Email único?}
    D -->|No| F[Error: email duplicado]
    D -->|Sí| G[Crear usuario]
    G --> H[Asignar membresía: división + rol]
    H --> I([Usuario creado y habilitado])
    E --> Z([Fin])
    F --> Z
```

---

## 9. Modelo de datos

### 9.1 Decisiones de diseño generales

- **Clave primaria:** entero autoincremental (el valor por defecto de Django). A diferencia del informe del concesionario, que usó UUID por necesidades de escalabilidad horizontal, este proyecto no las tiene, así que el entero es más simple y suficiente.
- **Contraseñas:** se almacenan hasheadas, nunca en texto plano (RNF-01). Django lo resuelve de fábrica.
- **Datos sensibles:** cuota, deuda y habilitación tienen acceso restringido al propio jugador y a los roles autorizados (RNF-03).
- **Roles:** los roles transversales del club (administrador, secretaría, profesor de gimnasio) se modelan con un campo en `Usuario`; los roles deportivos (jugador, entrenador, manager) se modelan en `Membresia`, porque dependen de la división.
- **Equipo del club vs. rival:** la entidad `Equipo` representa tanto a los equipos de La Tablada como a los rivales de un torneo. Si tiene `division_id`, es del club (y tiene roster); si es nulo, es un rival (solo nombre). Así se puede calcular la tabla completa de la zona con una sola entidad.

### 9.2 Entidades

- **Usuario** — id, nombre, apellido, email (único), password_hash, telefono, fecha_nacimiento, rol_club (enum: socio / administrador / secretaria / profesor_gimnasio), activo (bool).
- **Deporte** — id, nombre (rugby, hockey).
- **Division** — id, deporte_id (FK), nombre (Primera, M17…).
- **Equipo** — id, nombre (ej. "M17-A"), division_id (FK, nullable: nulo si es rival), torneo_id (FK).
- **Torneo** — id, nombre, deporte_id (FK), temporada, y las reglas de puntuación: puntos_victoria, puntos_empate, puntos_derrota, bonus_ofensivo_criterio (enum: ninguno / margen / tries), bonus_ofensivo_umbral, bonus_ofensivo_puntos, bonus_defensivo_criterio (enum: ninguno / margen_derrota), bonus_defensivo_umbral, bonus_defensivo_puntos.
- **Membresia** — id, usuario_id (FK), division_id (FK), rol (enum: jugador / entrenador / manager).
- **Noticia** — id, autor_id (FK), titulo, contenido, fecha_publicacion.
- **Partido** — id, torneo_id (FK), jornada/fecha, equipo_local_id (FK Equipo), equipo_visitante_id (FK Equipo), sede, puntos_local, puntos_visitante, tries_local, tries_visitante, estado (enum: programado / jugado / con_resultado / cancelado), editado_por (FK Usuario), fecha_edicion.
- **Entrenamiento** — id, division_id (FK), fecha, hora_inicio, hora_fin, sede, cancha, estructura, elementos_requeridos, creado_por (FK Usuario).
- **PublicacionTablon** — id, division_id (FK), autor_id (FK), contenido, fecha.
- **Adjunto** — id, publicacion_id (FK), tipo (enum: foto / video / link), url.
- **MensajePersonal** — id, destinatario_id (FK Usuario), autor_id (FK Usuario), contenido, fecha, leido (bool).
- **Cuota** — id, usuario_id (FK), periodo, monto (decimal), estado (enum: pagada / pendiente / vencida), fecha_actualizacion.
- **Habilitacion** — id, usuario_id (FK), apto_fisico (bool), ficha_medica (bool), seguro (bool), estado (enum: habilitado / pendiente), observaciones.
- **TurnoGimnasio** — id, fecha, hora_inicio, hora_fin, division_id (FK), actividad, creado_por (FK Usuario).

La **Tabla de posiciones** no es una entidad persistida: se calcula a partir de los partidos del torneo aplicando sus reglas de puntuación. Puede materializarse (cachearse) más adelante si el rendimiento lo pide.

### 9.3 Diagrama entidad-relación

```mermaid
erDiagram
    DEPORTE ||--o{ DIVISION : tiene
    DIVISION ||--o{ EQUIPO : agrupa
    TORNEO ||--o{ EQUIPO : "tiene participantes"
    TORNEO ||--o{ PARTIDO : contiene
    EQUIPO ||--o{ PARTIDO : juega
    USUARIO ||--o{ MEMBRESIA : tiene
    DIVISION ||--o{ MEMBRESIA : agrupa
    USUARIO ||--o{ NOTICIA : publica
    DIVISION ||--o{ ENTRENAMIENTO : programa
    DIVISION ||--o{ PUBLICACION_TABLON : contiene
    USUARIO ||--o{ PUBLICACION_TABLON : escribe
    PUBLICACION_TABLON ||--o{ ADJUNTO : incluye
    USUARIO ||--o{ MENSAJE_PERSONAL : recibe
    USUARIO ||--o{ CUOTA : tiene
    USUARIO ||--o| HABILITACION : tiene
    DIVISION ||--o{ TURNO_GIMNASIO : ocupa
    USUARIO {
        int id PK
        string email
        string password_hash
        string rol_club
        bool activo
    }
    DEPORTE {
        int id PK
        string nombre
    }
    DIVISION {
        int id PK
        int deporte_id FK
        string nombre
    }
    EQUIPO {
        int id PK
        int division_id FK
        int torneo_id FK
        string nombre
    }
    TORNEO {
        int id PK
        int deporte_id FK
        string nombre
        int puntos_victoria
        string bonus_ofensivo_criterio
    }
    MEMBRESIA {
        int id PK
        int usuario_id FK
        int division_id FK
        string rol
    }
    PARTIDO {
        int id PK
        int torneo_id FK
        int equipo_local_id FK
        int equipo_visitante_id FK
        int puntos_local
        int puntos_visitante
        string estado
    }
    NOTICIA {
        int id PK
        int autor_id FK
        string titulo
        date fecha_publicacion
    }
    ENTRENAMIENTO {
        int id PK
        int division_id FK
        date fecha
        string sede
        string elementos_requeridos
    }
    PUBLICACION_TABLON {
        int id PK
        int division_id FK
        int autor_id FK
        datetime fecha
    }
    ADJUNTO {
        int id PK
        int publicacion_id FK
        string tipo
        string url
    }
    MENSAJE_PERSONAL {
        int id PK
        int destinatario_id FK
        int autor_id FK
        bool leido
    }
    CUOTA {
        int id PK
        int usuario_id FK
        string periodo
        decimal monto
        string estado
    }
    HABILITACION {
        int id PK
        int usuario_id FK
        bool apto_fisico
        string estado
    }
    TURNO_GIMNASIO {
        int id PK
        int division_id FK
        date fecha
        string actividad
    }
```

---

## 10. Arquitectura y decisiones tecnológicas

### 10.1 Web vs. aplicación móvil

El objetivo final es una **aplicación de celular**. El camino para llegar ahí sin reescribir el backend tiene tres etapas: (1) arrancar con una aplicación web responsive mobile-first servida por Django, que permite aprender los fundamentos y tener el MVP funcionando rápido; (2) exponer la lógica como una API REST con Django REST Framework; (3) sobre esa API, construir el cliente móvil, ya sea como **PWA** (una web instalable en el celular, con ícono y notificaciones, el camino más directo) o como **app nativa con React Native** (una app de las tiendas, más trabajo). El backend Django y el modelo de datos son la base común a todas esas etapas, por eso esta arquitectura habilita la app móvil de forma incremental. El usuario principal es el jugador que la consulta desde el celular (RNF-05).

### 10.2 Stack tecnológico

- **Backend: Python + Django.** El panel de administración automático cubre casi gratis la fuerte carga de backoffice del club (fixture, cuotas, noticias, usuarios). Además, el ORM mapea directamente el modelo de datos de la Sección 9, y la autenticación y el control de acceso por roles vienen incluidos.
- **Base de datos: PostgreSQL.** Relacional, con integridad referencial estricta, tipos ENUM nativos para los estados y DECIMAL exacto para los montos de cuota.
- **Frontend:** en las Fases 0 a 2, templates de Django (renderizado en el servidor), que es lo más simple para aprender los fundamentos. En la Fase 3 (chat y experiencia tipo app), evolución a Django REST Framework + React.

### 10.3 Patrones arquitectónicos

- **Cliente-servidor** (RNF-06) y **arquitectura en capas**: presentación (templates / luego React), negocio (vistas y servicios de Django) y persistencia (PostgreSQL vía ORM).
- **Patrón Observador:** el recálculo de la tabla al cargar un resultado, y las notificaciones futuras, se implementan con *signals* de Django, manteniendo el bajo acoplamiento (mismo rol que el Observer del informe del concesionario).
- **Control de acceso basado en roles (RBAC):** mediante los grupos y permisos de Django, combinados con la entidad `Membresia` para los permisos por división.

---

## 11. Plan de iteraciones

Adaptado a un desarrollo individual: se conserva la organización por fases y el backlog priorizado, pero sin la ceremonia de equipo (story points, sprints con revisión cruzada). Cada iteración entrega algo funcional.

### Iteración 0 — Fundaciones
Setup del proyecto Django, repositorio Git y conexión con PostgreSQL. Modelos base: Usuario, Deporte, División, Equipo, Torneo y Membresía. Autenticación y roles (RBAC). Panel de administración para la carga inicial de datos. *(Cubre las épicas 1.1 a 1.4.)*

### Iteración 1 — MVP visible
Feed de noticias (publicar y consultar), Calendario/Fixture (cargar, consultar y filtrar por equipo) y Perfil personal (consulta de cuota y habilitación). *(Cubre los temas 2, 3 y 6.)*

### Iteración 2 — Operación deportiva y tablas
Entrenamientos (carga y consulta), Tablas de posiciones (configurar torneo, cargar resultados y cálculo automático) y Agenda del gimnasio. *(Cubre los temas 4, 7 y 8.)*

### Iteración 3 — Comunicación
Tablón de la división con adjuntos y mensajes personales de secretaría. Posteriormente, las notificaciones (Sistema) y la migración a Django REST Framework + React para una experiencia tipo app. *(Cubre el tema 5 y el tema 9, este último a futuro.)*
