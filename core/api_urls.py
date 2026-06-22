from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from . import api_views

urlpatterns = [
    # Auth JWT
    path('auth/token/', TokenObtainPairView.as_view(), name='api_token'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),

    # Perfil
    path('perfil/', api_views.api_perfil, name='api_perfil'),

    # Feed
    path('noticias/', api_views.NoticiaListView.as_view(), name='api_noticias'),

    # Fixture
    path('partidos/', api_views.PartidoListView.as_view(), name='api_partidos'),

    # Divisiones
    path('mis-divisiones/', api_views.MisDivisionesView.as_view(), name='api_mis_divisiones'),
    path('divisiones/<int:pk>/', api_views.api_division_detalle, name='api_division'),
    path('divisiones/<int:pk>/tablon/', api_views.TablonListCreateView.as_view(), name='api_tablon'),

    # Entrenamientos
    path('entrenamientos/', api_views.EntrenamientoListView.as_view(), name='api_entrenamientos'),

    # Gimnasio
    path('gimnasio/', api_views.GimnasioSemanaView.as_view(), name='api_gimnasio'),

    # Mensajes
    path('mensajes/', api_views.MensajesView.as_view(), name='api_mensajes'),
    path('mensajes/no-leidos/', api_views.api_mensajes_no_leidos, name='api_mensajes_no_leidos'),
]
