from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

from core import views as core_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', core_views.home, name='home'),
    path('dashboard/', core_views.dashboard, name='dashboard'),
    path('feed/', core_views.feed, name='feed'),
    path('calendario/', core_views.calendario, name='calendario'),
    path('mi-division/', core_views.mis_divisiones, name='mis_divisiones'),
    path('division/<int:pk>/', core_views.division_detalle, name='division'),
    path('division/<int:pk>/publicar/', core_views.publicar_tablon, name='publicar_tablon'),
    path('gimnasio/', core_views.gimnasio, name='gimnasio'),
    path('mensajes/', core_views.mensajes, name='mensajes'),
    path('perfil/', core_views.perfil, name='perfil'),
    path('api/v1/', include('core.api_urls')),
    path('accounts/login/', auth_views.LoginView.as_view(), name='login'),
    path('accounts/logout/', auth_views.LogoutView.as_view(), name='logout'),
]
