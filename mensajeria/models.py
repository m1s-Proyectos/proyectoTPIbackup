from django.db import models
from django.conf import settings
from django.utils import timezone


class Conversacion(models.Model):
    usuario1 = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="conversaciones1", on_delete=models.CASCADE
    )
    usuario2 = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="conversaciones2", on_delete=models.CASCADE
    )

    def __str__(self):
        return f"{self.usuario1} - {self.usuario2}"


class Mensaje(models.Model):
    ESTADOS = [
        ("enviado", "Enviado"),
        ("recibido", "Recibido"),
        ("visto", "Visto"),
    ]

    conversacion = models.ForeignKey(Conversacion, related_name="mensajes", on_delete=models.CASCADE)
    remitente = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="mensajes_enviados", on_delete=models.CASCADE)
    destinatario = models.ForeignKey(settings.AUTH_USER_MODEL, related_name="mensajes_recibidos", on_delete=models.CASCADE)
    texto = models.TextField()
    fecha_envio = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default="enviado")

    def __str__(self):
        return f"{self.remitente} → {self.destinatario}: {self.texto[:20]}"


class Notificacion(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=50)
    mensaje = models.TextField()
    leida = models.BooleanField(default=False)
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notif. {self.tipo} para {self.usuario.username}"

    @classmethod
    def obtener_no_leidas(cls, usuario):
        return cls.objects.filter(usuario=usuario, leida=False).order_by('-fecha')


class Oferta(models.Model):
    empresa = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ofertas")
    titulo = models.CharField(max_length=255)
    descripcion = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titulo


class GrupoConversacion(models.Model):
    empresa = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="grupos")
    nombre = models.CharField(max_length=255)
    oferta = models.ForeignKey(Oferta, null=True, blank=True, on_delete=models.SET_NULL)
    postulantes = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="grupos_postulantes", blank=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombre} ({self.oferta})"


class MensajeGrupo(models.Model):
    grupo = models.ForeignKey(GrupoConversacion, related_name="mensajes", on_delete=models.CASCADE)
    remitente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    texto = models.TextField()
    fecha_envio = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.remitente} → {self.grupo.nombre}: {self.texto[:20]}"
