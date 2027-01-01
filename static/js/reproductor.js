/* Reproductor de música de O.R.C.O.: una ventana propia que hace sonar la música de la pestaña Audio de la Mesa y sigue
 * sonando aunque la Mesa se cierre (al cambiar a Campaña, Mapa…). Él lleva la cola: al acabar una pista pasa a la
 * siguiente (o la repite, o elige una al azar). Habla con la Mesa por un BroadcastChannel («orco-reproductor»):
 *   Mesa → aquí: {tipo: "reproducir", cola, pista, repetir, aleatorio, volumen} · "pausa" · "seguir" · "parar" ·
 *                "siguiente" (con su cola) · "ir" {pct} · "volumen" {v} · "modo" {repetir, aleatorio} · "estado?"
 *   aquí → Mesa: {tipo: "estado", pista, sonando, actual, total, volumen, repetir, aleatorio} (cada segundo y en cada cambio)
 */
(() => {
  "use strict";
  const $ = id => document.getElementById(id);
  const canal = new BroadcastChannel("orco-reproductor");
  const audio = $("audio");
  const S = { cola: [], pista: null, repetir: false, aleatorio: false, volumen: 0.8 };
  const URL_PISTA = f => "/static/uploads/audio/" + encodeURIComponent(f);
  const fmt = s => !isFinite(s) ? "0:00" : `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;

  function estado() {
    const e = { tipo: "estado", pista: S.pista, sonando: !audio.paused && !!S.pista, actual: audio.currentTime || 0,
                total: audio.duration || 0, volumen: S.volumen, repetir: S.repetir, aleatorio: S.aleatorio };
    canal.postMessage(e);
    $("pista").textContent = S.pista ? (e.sonando ? "▶ " : "⏸ ") + S.pista : "Sin música";
    document.title = (e.sonando ? "♪ " : "") + (S.pista || "Reproductor") + " · O.R.C.O.";
    $("tAct").textContent = fmt(e.actual); $("tTot").textContent = fmt(e.total);
    if (e.total && document.activeElement !== $("barra")) $("barra").value = e.actual / e.total * 100;
    $("bRep").setAttribute("aria-pressed", String(S.repetir)); $("bAle").setAttribute("aria-pressed", String(S.aleatorio));
    if (document.activeElement !== $("vol")) $("vol").value = S.volumen;
  }

  // Fundido: al cambiar de pista con música sonando, baja la que suena y sube la nueva (un ambiente no corta en seco)
  let fundido = null;
  function rampa(de, a, ms, fin) {
    clearInterval(fundido);
    const t0 = Date.now();
    audio.volume = de;
    fundido = setInterval(() => {
      const k = Math.min(1, (Date.now() - t0) / ms);
      audio.volume = de + (a - de) * k;
      if (k >= 1) { clearInterval(fundido); fundido = null; if (fin) fin(); }
    }, 40);
  }

  function sonar(pista) {
    if (!pista) return;
    const arrancar = () => {
      S.pista = pista;
      audio.src = URL_PISTA(pista);
      audio.volume = 0;
      audio.play().then(() => { $("empezar").classList.remove("ver"); rampa(0, S.volumen, 900); })
        .catch(() => { audio.volume = S.volumen; $("empezar").classList.add("ver"); });   // el navegador no deja empezar solo: que se pulse
      estado();
    };
    if (!audio.paused && audio.src) rampa(audio.volume, 0, 700, arrancar); else arrancar();
  }

  function siguiente() {
    if (!S.cola.length) return;
    let p;
    if (S.aleatorio && S.cola.length > 1) { do { p = S.cola[Math.floor(Math.random() * S.cola.length)]; } while (p === S.pista); }
    else { const i = S.cola.indexOf(S.pista); p = S.cola[(i + 1) % S.cola.length]; }
    sonar(p);
  }

  audio.addEventListener("ended", () => { if (S.repetir) { audio.currentTime = 0; audio.play().catch(() => {}); } else siguiente(); });
  ["play", "pause", "loadedmetadata"].forEach(ev => audio.addEventListener(ev, estado));
  setInterval(estado, 1000);

  canal.onmessage = ({ data: m }) => {
    if (!m || !m.tipo) return;
    if (Array.isArray(m.cola)) S.cola = m.cola;
    if (typeof m.repetir === "boolean") S.repetir = m.repetir;
    if (typeof m.aleatorio === "boolean") S.aleatorio = m.aleatorio;
    if (typeof m.volumen === "number") { S.volumen = m.volumen; if (!fundido) audio.volume = m.volumen; }
    switch (m.tipo) {
      case "reproducir": if (m.pista && (m.pista !== S.pista || audio.paused)) { if (m.pista === S.pista && audio.src) audio.play().catch(() => $("empezar").classList.add("ver")); else sonar(m.pista); } break;
      case "pausa": audio.pause(); break;
      case "seguir": audio.play().catch(() => $("empezar").classList.add("ver")); break;
      case "parar": audio.pause(); audio.currentTime = 0; break;
      case "siguiente": siguiente(); break;
      case "ir": if (audio.duration) audio.currentTime = m.pct / 100 * audio.duration; break;
      case "volumen": S.volumen = m.v; if (!fundido) audio.volume = m.v; break;
    }
    estado();
  };

  $("empezar").onclick = () => audio.play().then(() => $("empezar").classList.remove("ver")).catch(() => {});
  $("bPlay").onclick = () => { if (!S.pista) return; audio.paused ? audio.play().catch(() => {}) : audio.pause(); };
  $("bSig").onclick = siguiente;
  $("bStop").onclick = () => { audio.pause(); audio.currentTime = 0; estado(); };
  $("bRep").onclick = () => { S.repetir = !S.repetir; estado(); };
  $("bAle").onclick = () => { S.aleatorio = !S.aleatorio; estado(); };
  $("barra").oninput = e => { if (audio.duration) audio.currentTime = e.target.value / 100 * audio.duration; };
  $("vol").oninput = e => { S.volumen = parseFloat(e.target.value); audio.volume = S.volumen; estado(); };

  // Al abrirse: lo que haya dejado pedido la Mesa (la ventana se abre con el primer ▶)
  try {
    const p = JSON.parse(sessionStorage.getItem("orcoReproductor") || localStorage.getItem("orcoReproductorPedido") || "null");
    localStorage.removeItem("orcoReproductorPedido");
    if (p && p.tipo === "reproducir") canal.onmessage({ data: p });
  } catch (e) { /* nada pendiente */ }
  canal.postMessage({ tipo: "hola" });
  estado();
})();
