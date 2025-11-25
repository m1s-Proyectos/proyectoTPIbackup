from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from usuarios.models import Usuario
from django.utils import timezone
from datetime import timezone as dt_timezone
from .models import Conversacion, Mensaje, Notificacion, GrupoConversacion, MensajeGrupo

# --------------------------
# Conversaciones privadas
# --------------------------
@login_required
def lista_conversaciones(request):
    conversaciones = Conversacion.objects.filter(usuario1=request.user) | Conversacion.objects.filter(usuario2=request.user)
    usuarios = Usuario.objects.exclude(id=request.user.id)

    grupos = GrupoConversacion.objects.filter(empresa=request.user) | GrupoConversacion.objects.filter(postulantes=request.user)

    return render(request, 'mensajeria/chat_lista.html', {
        'conversaciones': conversaciones,
        'usuarios': usuarios,
        'grupos': grupos.distinct()
    })


@login_required
def chat_con_usuario(request, username):
    otro_usuario = get_object_or_404(Usuario, username=username)
    conversacion, _ = Conversacion.objects.get_or_create(
        usuario1=min(request.user, otro_usuario, key=lambda u: u.id),
        usuario2=max(request.user, otro_usuario, key=lambda u: u.id)
    )

    conversaciones = Conversacion.objects.filter(usuario1=request.user) | Conversacion.objects.filter(usuario2=request.user)

    return render(request, 'mensajeria/chat_room.html', {
        'conversacion': conversacion,
        'otro_usuario': otro_usuario,
        'conversaciones': conversaciones
    })


# --------------------------
# Envío de mensajes privados
# --------------------------
@login_required
@csrf_exempt
def enviar_mensaje_ajax(request, convo_id):
    if request.method != "POST":
        return JsonResponse({"status": "error", "msg": "Método no permitido"})

    conversacion = get_object_or_404(Conversacion, id=convo_id)
    texto = request.POST.get("texto", "").strip()

    if not texto:
        return JsonResponse({"status": "error", "msg": "Texto vacío"})

    destinatario = conversacion.usuario2 if conversacion.usuario1 == request.user else conversacion.usuario1

    mensaje = Mensaje.objects.create(
        conversacion=conversacion,
        remitente=request.user,
        destinatario=destinatario,
        texto=texto
    )

    Notificacion.objects.create(
        usuario=destinatario,
        tipo="mensaje",
        mensaje=f"Nuevo mensaje de {request.user.username}: {texto[:50]}"
    )

    fecha = mensaje.fecha_envio
    if timezone.is_naive(fecha):
        fecha = timezone.make_aware(fecha, timezone.get_current_timezone())
    fecha_iso = fecha.astimezone(dt_timezone.utc).isoformat().replace("+00:00", "Z")

    return JsonResponse({
        "status": "ok",
        "mensaje": {
            "id": mensaje.id,
            "texto": mensaje.texto,
            "remitente": mensaje.remitente.username,
            "estado": mensaje.estado,
            "fecha": fecha_iso
        }
    })


@login_required
def obtener_mensajes_ajax(request, convo_id):
    conversacion = get_object_or_404(Conversacion, id=convo_id)
    mensajes = conversacion.mensajes.order_by("fecha_envio")

    data = []
    for m in mensajes:
        fecha = m.fecha_envio
        if timezone.is_naive(fecha):
            fecha = timezone.make_aware(fecha, timezone.get_current_timezone())
        fecha_iso = fecha.astimezone(dt_timezone.utc).isoformat().replace("+00:00", "Z")

        data.append({
            "id": m.id,
            "texto": m.texto,
            "remitente": m.remitente.username,
            "estado": m.estado,
            "fecha": fecha_iso
        })

    return JsonResponse({"mensajes": data})


# --------------------------
# Notificaciones
# --------------------------
@login_required
def obtener_notificaciones_ajax(request):
    notificaciones = Notificacion.obtener_no_leidas(request.user)
    data = [{
        "id": n.id,
        "tipo": n.tipo,
        "mensaje": n.mensaje,
        "fecha": n.fecha.strftime("%Y-%m-%d %H:%M:%S")
    } for n in notificaciones]
    return JsonResponse({"notificaciones": data})


@login_required
@csrf_exempt
def marcar_notificacion_leida(request, notif_id):
    notif = get_object_or_404(Notificacion, id=notif_id, usuario=request.user)
    notif.leida = True
    notif.save()
    return JsonResponse({"status": "ok"})


# --------------------------
# Chat grupal
# --------------------------
@login_required
def chat_grupo(request, grupo_id):
    grupo = get_object_or_404(GrupoConversacion, id=grupo_id)

    if request.user != grupo.empresa and request.user not in grupo.postulantes.all():
        return HttpResponse("No tienes permiso para ver este grupo.", status=403)

    mensajes = grupo.mensajes.order_by("fecha_envio")

    return render(request, "mensajeria/chat_grupo.html", {
        "grupo": grupo,
        "mensajes": mensajes
    })


@login_required
def enviar_mensaje_grupo(request, grupo_id):
    grupo = get_object_or_404(GrupoConversacion, id=grupo_id)

    if request.user != grupo.empresa and request.user not in grupo.postulantes.all():
        return HttpResponse("No tienes permiso para enviar mensajes.", status=403)

    if request.method == "POST":
        texto = request.POST.get("texto", "").strip()

        if texto:
            MensajeGrupo.objects.create(
                grupo=grupo,
                remitente=request.user,
                texto=texto
            )

    return redirect("mensajeria:chat_grupo", grupo_id=grupo_id)


# --------------------------
# AJAX: enviar y recibir mensajes de grupo
# --------------------------
@login_required
@csrf_exempt
def ajax_enviar_mensaje_grupo(request, grupo_id):
    if request.method != "POST":
        return JsonResponse({"status": "error", "msg": "Método no permitido"})

    grupo = get_object_or_404(GrupoConversacion, id=grupo_id)

    if request.user != grupo.empresa and request.user not in grupo.postulantes.all():
        return JsonResponse({"status": "error", "msg": "No autorizado"})

    texto = request.POST.get("texto", "").strip()
    if not texto:
        return JsonResponse({"status": "error", "msg": "Texto vacío"})

    msg = MensajeGrupo.objects.create(
        grupo=grupo,
        remitente=request.user,
        texto=texto
    )

    return JsonResponse({
        "status": "ok",
        "mensaje": {
            "id": msg.id,
            "remitente": msg.remitente.username,
            "texto": msg.texto,
            "fecha": msg.fecha_envio.strftime("%Y-%m-%d %H:%M")
        }
    })


@login_required
def ajax_mensajes_grupo(request, grupo_id):
    grupo = get_object_or_404(GrupoConversacion, id=grupo_id)

    if request.user != grupo.empresa and request.user not in grupo.postulantes.all():
        return JsonResponse({"mensajes": []})

    mensajes = MensajeGrupo.objects.filter(grupo=grupo).order_by("fecha_envio")

    data = [{
        "id": m.id,
        "remitente": m.remitente.username,
        "texto": m.texto,
        "fecha": m.fecha_envio.strftime("%Y-%m-%d %H:%M"),
    } for m in mensajes]

    return JsonResponse({"mensajes": data})


# --------------------------
# Crear grupo
# --------------------------
@login_required
def crear_grupo(request):
    if request.method == "POST":
        nombre = request.POST.get("nombre")

        grupo = GrupoConversacion.objects.create(
            empresa=request.user,
            nombre=nombre
        )

        # Opcional: agregar automáticamente todos los candidatos
        candidatos = Usuario.objects.filter(rol="candidato")
        grupo.postulantes.add(*candidatos)

        return redirect("mensajeria:lista_conversaciones")

    return redirect("mensajeria:lista_conversaciones")


# --------------------------
# Eliminar grupo
# --------------------------
@login_required
def eliminar_grupo(request, grupo_id):
    grupo = get_object_or_404(GrupoConversacion, id=grupo_id)

    if request.user != grupo.empresa:
        return HttpResponse("No tienes permiso para eliminar este grupo.", status=403)

    grupo.delete()
    return redirect("mensajeria:lista_conversaciones")
