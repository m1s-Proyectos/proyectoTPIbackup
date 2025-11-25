from django.urls import path
from . import views
from . import views_api

app_name = 'mensajeria'

urlpatterns = [
    # Lista de conversaciones
    path('', views.lista_conversaciones, name='lista_conversaciones'),

    # AJAX Mensajes privado
    path('ajax/enviar/<int:convo_id>/', views.enviar_mensaje_ajax, name="ajax_enviar"),
    path('ajax/mensajes/<int:convo_id>/', views.obtener_mensajes_ajax, name="ajax_mensajes"),

    # AJAX Notificaciones
    path('ajax/notificaciones/', views.obtener_notificaciones_ajax, name='ajax_notificaciones'),
    path('ajax/notificaciones/marcar/<int:notif_id>/', views.marcar_notificacion_leida, name='ajax_marcar_notificacion'),

    # API Notificaciones
    path('api/nuevas/', views_api.api_nuevas_notificaciones, name='api_nuevas'),

    # -------------------------
    # GRUPOS (siempre antes)
    # -------------------------
    path('chat/grupo/crear/', views.crear_grupo, name='crear_grupo'),
    path('chat/grupo/<int:grupo_id>/', views.chat_grupo, name='chat_grupo'),
    path('chat/grupo/<int:grupo_id>/enviar/', views.enviar_mensaje_grupo, name='enviar_mensaje_grupo'),

    # AJAX para grupos (para usar el mismo patrón AJAX que privado)
    path('ajax/grupo/<int:grupo_id>/enviar/', views.ajax_enviar_mensaje_grupo, name='ajax_grupo_enviar'),
    path('ajax/grupo/<int:grupo_id>/mensajes/', views.ajax_mensajes_grupo, name='ajax_grupo_mensajes'),
    path("grupo/eliminar/<int:grupo_id>/", views.eliminar_grupo, name="eliminar_grupo"),

    # -------------------------
    # CHAT PRIVADO (siempre al final)
    # -------------------------
    path('chat/<str:username>/', views.chat_con_usuario, name='chat_con_usuario'),
]
