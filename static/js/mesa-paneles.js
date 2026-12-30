/* Mesa: los paneles laterales (Iniciativa a la izquierda, Grimorio a la derecha) se pliegan y cambian de ancho.
 * - Asa entre cada lateral y el centro: arrastrar cambia el ancho; doble clic vuelve al de serie.
 * - Botón ‹ / › en cada lateral: lo deja en una tira estrecha y el centro se ensancha; la tira lo despliega.
 * Se recuerda en este navegador (localStorage «orcoMesaPaneles»). En pantallas estrechas (paneles apilados) no hace nada. */
(() => {
  "use strict";
  const cont = document.querySelector(".main-container");
  if (!cont) return;
  const paneles = [...cont.children].filter(e => e.classList.contains("panel"));
  if (paneles.length !== 3) return;
  const [izq, centro, der] = paneles;
  const SERIE = { izq: 340, der: 360 }, MIN = 220, CLAVE = "orcoMesaPaneles";
  let estado = { izq: SERIE.izq, der: SERIE.der, izqPlegado: false, derPlegado: false };
  try { estado = { ...estado, ...JSON.parse(localStorage.getItem(CLAVE) || "{}") }; } catch (e) { /* sin almacenamiento */ }
  const guardar = () => { try { localStorage.setItem(CLAVE, JSON.stringify(estado)); } catch (e) { /* nada */ } };
  let aviso = 0;
  const avisarCambio = () => { cancelAnimationFrame(aviso); aviso = requestAnimationFrame(() => dispatchEvent(new Event("resize"))); };   // la pizarra se ajusta

  const titulo = p => (p.querySelector("h2")?.textContent || "").trim();
  function preparar(panel, lado, nombre) {
    panel.classList.add("mesa-lateral", "mesa-lateral--" + lado);
    const b = document.createElement("button");
    b.type = "button"; b.className = "mesa-plegar";
    const tira = document.createElement("span"); tira.className = "mesa-tira"; tira.textContent = nombre;
    b.onclick = ev => { ev.stopPropagation(); plegar(lado, !estado[lado + "Plegado"]); };
    panel.addEventListener("click", () => { if (estado[lado + "Plegado"]) plegar(lado, false); });
    panel.prepend(b, tira);
    return b;
  }
  const botones = { izq: preparar(izq, "izq", titulo(izq) || "Iniciativa"), der: preparar(der, "der", "Grimorio") };

  function asa(lado) {
    const a = document.createElement("div");
    a.className = "mesa-asa mesa-asa--" + lado; a.setAttribute("role", "separator"); a.setAttribute("aria-orientation", "vertical");
    a.title = "Arrastra para cambiar el ancho · doble clic: el de serie";
    a.addEventListener("pointerdown", ev => {
      if (estado[lado + "Plegado"]) return;
      ev.preventDefault(); a.setPointerCapture(ev.pointerId); a.classList.add("activa"); cont.classList.add("arrastrando");
      const x0 = ev.clientX, w0 = estado[lado];
      const mover = e => {
        const maximo = cont.clientWidth - (lado === "izq" ? estado.der : estado.izq) - 320;   // al centro le quedan al menos 320 px
        estado[lado] = Math.round(Math.max(MIN, Math.min(maximo, w0 + (lado === "izq" ? e.clientX - x0 : x0 - e.clientX))));
        aplicar();
      };
      const fin = () => { a.removeEventListener("pointermove", mover); a.classList.remove("activa"); cont.classList.remove("arrastrando"); guardar(); };
      a.addEventListener("pointermove", mover);
      a.addEventListener("pointerup", fin, { once: true });
      a.addEventListener("pointercancel", fin, { once: true });
    });
    a.addEventListener("dblclick", () => { estado[lado] = SERIE[lado]; aplicar(); guardar(); });
    return a;
  }
  centro.before(asa("izq"));
  centro.after(asa("der"));
  cont.classList.add("con-asas");

  function plegar(lado, si) { estado[lado + "Plegado"] = si; aplicar(); guardar(); }
  function aplicar() {
    cont.style.setProperty("--mesa-izq", estado.izqPlegado ? "40px" : estado.izq + "px");
    cont.style.setProperty("--mesa-der", estado.derPlegado ? "40px" : estado.der + "px");
    cont.classList.toggle("izq-plegado", estado.izqPlegado); cont.classList.toggle("der-plegado", estado.derPlegado);
    izq.classList.toggle("plegado", estado.izqPlegado); der.classList.toggle("plegado", estado.derPlegado);
    botones.izq.textContent = estado.izqPlegado ? "›" : "‹"; botones.izq.title = estado.izqPlegado ? "Desplegar la iniciativa" : "Plegar la iniciativa (el centro se ensancha)";
    botones.der.textContent = estado.derPlegado ? "‹" : "›"; botones.der.title = estado.derPlegado ? "Desplegar el grimorio" : "Plegar el grimorio (el centro se ensancha)";
    avisarCambio();
  }
  aplicar();
})();
