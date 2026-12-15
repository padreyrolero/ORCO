// O.R.C.O. · selector de tema: claro, oscuro, automático (el del sistema) o «tomo antiguo» (solo AD&D, la hoja de antes).
// Se guarda en la cookie orco_tema para que el servidor pinte bien desde la primera carga, sin parpadeos.
(() => {
  const actual = (document.cookie.match(/(?:^|;\s*)orco_tema=([^;]+)/) || [, "claro"])[1];
  for (const sel of document.querySelectorAll("select.orco-tema")) {
    sel.value = actual;
    sel.addEventListener("change", () => {
      const nuevo = sel.value;
      document.cookie = `orco_tema=${nuevo}; path=/; max-age=31536000; SameSite=Lax`;
      if (nuevo === "tomo" || actual === "tomo") return location.reload();          // otra hoja de estilo: hay que recargar
      document.documentElement.dataset.modo = nuevo === "claro" ? "claro" : nuevo;   // el modo, al momento
      document.querySelectorAll("select.orco-tema").forEach(s => { s.value = nuevo; });
    });
  }
})();
