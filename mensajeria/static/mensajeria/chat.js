// ==========================================================
//  chat.js - WebSocket universal para chat privado y grupal
// ==========================================================

// Determinar URL según el tipo de chat
let wsPath = "";

if (window.CHAT_TIPO === "privado") {
    wsPath = `/ws/chat/privado/${window.CONVO_ID}/`;
} else if (window.CHAT_TIPO === "grupo") {
    wsPath = `/ws/chat/grupo/${window.GRUPO_ID}/`;
}

const protocol = window.location.protocol === "https:" ? "wss://" : "ws://";
const socket = new WebSocket(protocol + window.location.host + wsPath);

// -----------------------------
//  Función para agregar mensajes
// -----------------------------
function agregarMensaje(m) {
    const box = document.getElementById("chat-box");

    const div = document.createElement("div");
    const esMio = m.remitente === window.USUARIO_ACTUAL;

    div.className = esMio ? "mensaje-yo" : "mensaje-otro";

    div.innerHTML = `
        <div class="msg-text">${m.texto}</div>
        <div class="msg-time">${m.hora}</div>
    `;

    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}

// -----------------------------
//   WebSocket: mensaje entrante
// -----------------------------
socket.onmessage = function (e) {
    const data = JSON.parse(e.data);

    if (data.tipo === "mensaje") {
        agregarMensaje(data);
    }
};

// -----------------------------
//   WebSocket: conexión cerrada
// -----------------------------
socket.onclose = function () {
    console.warn("Socket cerrado, reconectando en 3s...");
    setTimeout(() => location.reload(), 3000);
};

// -----------------------------
//   Enviar mensaje
// -----------------------------
document.getElementById("form-mensaje").addEventListener("submit", function (e) {
    e.preventDefault();

    const input = document.getElementById("texto");
    const texto = input.value.trim();

    if (!texto) return;

    socket.send(
        JSON.stringify({
            tipo: "mensaje",
            texto: texto,
            remitente: window.USUARIO_ACTUAL,
        })
    );

    input.value = "";
});
