/* Pestaña Escenario de la Mesa: dos carriles, lo que ve la mesa (Tele) y lo que se oye (Sonido), y las escenas.
 *
 * Tele: qué hay ahora en la pantalla de jugadores (/api/screen/visible), una caja para pegar una URL o soltar un fichero
 *       (reconoce imagen, vídeo, YouTube o web) y la biblioteca visual de lo proyectable (/api/prepared-media + fijos:
 *       iniciativa, mapa de hexes y pizarra). Un clic proyecta.
 * Sonido: el reproductor de la 2.38 (master.js habla con la ventana «Reproductor»), ambientes en botones grandes (una
 *       categoría de pistas suena con fundido), efectos (pistas «sting») que suenan encima y, plegado, lo de antes.
 * Escenas: tele + ambiente (o pista) + antorcha, guardadas por mundo en /api/escenas. Un clic lo monta todo.
 *
 * Usa de master.js: audioAllTracks, audioActiveCategory, audioSelectedTrack, renderAudioList, selectAudioTrack,
 * playMasterAudio, getFilteredTracks, extractYouTubeId, projectWhiteboard, openTagModal, loadAudioList, updateStatus.
 */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const raiz = $('escenario');
  if (!raiz) return;

  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const post = (url, cuerpo) => fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(cuerpo || {}) }).then(r => r.json());
  const aviso = t => (typeof updateStatus === 'function') && updateStatus(t);
  const URL_PISTA = f => '/static/uploads/audio/' + encodeURIComponent(f);
  const sinExt = f => String(f || '').replace(/\.[a-z0-9]{2,4}$/i, '');
  const bonito = f => sinExt(f).replace(/^incompetech_|^tabletopaudio_/i, '').replace(/[_-]+/g, ' ').trim();

  const TIPOS = {
    imagen: { i: '🖼', n: 'Imagen' }, video: { i: '🎬', n: 'Vídeo' }, youtube: { i: '▶', n: 'YouTube' },
    html: { i: '🌐', n: 'Web' }, audio: { i: '🔊', n: 'Audio en la tele' },
    iniciativa: { i: '⚔', n: 'Iniciativa' }, mapa: { i: '🗺', n: 'Mapa de hexes' }, pizarra: { i: '✏', n: 'Pizarra' },
    negro: { i: '■', n: 'En negro' },
  };
  const AMBIENTES = [
    ['combate', '⚔', 'Combate'], ['exploración', '🌲', 'Exploración'], ['tensión', '⏳', 'Tensión'],
    ['ciudad', '🏰', 'Ciudad'], ['mazmorra', '🕯', 'Mazmorra'], ['descanso', '🔥', 'Descanso'], ['ambiente', '🌊', 'Ambiente'],
  ];
  const FIJOS = [
    { id: 'f-ini', tipo: 'iniciativa', nombre: 'Iniciativa', descripcion: 'El orden de turnos' },
    { id: 'f-mapa', tipo: 'mapa', nombre: 'Mapa de hexes', descripcion: 'Con la niebla; sigue al grupo' },
    { id: 'f-piz', tipo: 'pizarra', nombre: 'Pizarra', descripcion: 'Lo dibujado en la pizarra' },
  ];

  let medios = [];            // biblioteca de la tele (/api/prepared-media)
  let filtroTipo = '';
  let ambienteActual = '';    // categoría que puso el último toque de ambiente
  let sonando = null;         // último estado del reproductor {pista, sonando}
  let visible = null;         // última orden visible de la tele
  let detectado = null;       // lo pegado o soltado, a la espera de proyectar o guardar

  // ───────────────────────────── qué hay en la tele ─────────────────────────────
  function teleDeOrden(o) {   // orden de /api/screen → {tipo, ruta} (lo que se guarda en una escena)
    const d = (o && o.data) || {};
    switch (o && o.type) {
      case 'image': return { tipo: 'imagen', ruta: d.url };
      case 'video': return { tipo: 'video', ruta: d.url };
      case 'youtube': return { tipo: 'youtube', ruta: d.video_id };
      case 'webpage': return /\/mapa\/jugadores/.test(d.url || '') ? { tipo: 'mapa', ruta: d.url } : { tipo: 'html', ruta: d.url };
      case 'initiative': return { tipo: 'iniciativa', ruta: '' };
      case 'whiteboard': return { tipo: 'pizarra', ruta: '' };
      case 'blackout': return { tipo: 'negro', ruta: '' };
      default: return null;
    }
  }

  function nombreDe(tele) {
    if (!tele) return '';
    const m = medios.find(x => x.ruta === tele.ruta || (x.tipo === 'youtube' && extractYouTubeId(x.ruta) === tele.ruta));
    if (m) return m.nombre;
    if (tele.tipo === 'mapa') { const g = (tele.ruta || '').match(/grupo=([^&]+)/); return 'Mapa de hexes' + (g ? ' · ' + decodeURIComponent(g[1]) : ''); }
    if (['iniciativa', 'pizarra', 'negro'].includes(tele.tipo)) return TIPOS[tele.tipo].n;
    if (tele.tipo === 'html') { try { return new URL(tele.ruta, location.href).host || tele.ruta; } catch (e) { return tele.ruta; } }
    return sinExt(decodeURIComponent(String(tele.ruta || '').split('/').pop()));
  }

  function miniatura(tipo, ruta, grande) {
    if (tipo === 'imagen' && ruta) return `<img src="${esc(ruta)}" alt="" loading="lazy">`;
    if (tipo === 'video' && ruta) return `<video src="${esc(ruta)}#t=1" muted preload="metadata"></video>`;
    if (tipo === 'youtube') {
      const id = ruta && ruta.length === 11 ? ruta : extractYouTubeId(ruta);
      if (id) return `<img src="https://i.ytimg.com/vi/${esc(id)}/mqdefault.jpg" alt="" loading="lazy" onerror="this.remove()"><span class="esc-sello">${TIPOS.youtube.i}</span>`;
    }
    return `<span class="esc-icono${grande ? ' grande' : ''}">${(TIPOS[tipo] || { i: '?' }).i}</span>`;
  }

  function pintarAhora() {
    const caja = $('escAhora');
    const o = visible || { type: 'clear' };
    const tele = teleDeOrden(o);
    let cuerpo, titulo;
    if (o.type === 'info_card') { cuerpo = `<span class="esc-icono grande">📄</span>`; titulo = 'Ficha: ' + ((o.data && (o.data.title || o.data.name || o.data.nombre)) || ''); }
    else if (!tele) { cuerpo = `<span class="esc-icono grande">📺</span>`; titulo = 'Tele vacía'; }
    else if (tele.tipo === 'negro') { cuerpo = ''; titulo = 'En negro'; }
    else { cuerpo = miniatura(tele.tipo, tele.ruta, true); titulo = nombreDe(tele); }
    caja.className = 'esc-ahora' + (tele && tele.tipo === 'negro' ? ' negro' : '');
    const repetible = tele && (tele.tipo === 'video' || tele.tipo === 'youtube');
    caja.innerHTML = `<div class="esc-ahora-vista">${cuerpo}</div>
      <div class="esc-ahora-txt"><small>En la tele ahora</small><strong>${esc(titulo)}</strong>
      <span>${tele ? esc(TIPOS[tele.tipo].n) : ''}</span>
      ${repetible ? '<button type="button" class="esc-mini" id="escRepetir" title="Volver a ponerlo desde el principio">↻ Volver a reproducir</button>' : ''}</div>`;
    const rep = $('escRepetir');
    if (rep) rep.onclick = () => proyectar({ ...tele, nombre: titulo });
  }

  let ultimaMarca = '';
  async function leerVisible() {
    try {
      const o = await fetch('/api/screen/visible').then(r => r.json());
      const marca = (o.timestamp || '') + o.type;
      if (marca === ultimaMarca) return;
      ultimaMarca = marca; visible = o; pintarAhora(); pintarRejilla();
    } catch (e) { /* sin conexión: se reintenta */ }
  }

  // ───────────────────────────── proyectar ─────────────────────────────
  async function proyectar(item) {
    const r = item.ruta;
    switch (item.tipo) {
      case 'imagen': await post('/api/screen/show-image', { url: r }); break;
      case 'video': await post('/api/screen/show-video', { url: r, reiniciar: true }); break;   // se ve una vez, desde el principio
      case 'youtube': await post('/api/screen/show-youtube', { video_id: r && r.length === 11 ? r : extractYouTubeId(r) }); break;
      case 'html': await post('/api/screen/show-webpage', { url: r }); break;
      case 'audio': await post('/api/screen/play-audio', { url: r }); break;
      case 'iniciativa': await post('/api/screen/show-initiative'); break;
      case 'mapa': {
        const g = item.grupo != null ? item.grupo : ($('escGrupo') ? $('escGrupo').value.trim() : '');
        await post('/api/screen/show-webpage', { url: r || (location.origin + '/mapa/jugadores' + (g ? '?grupo=' + encodeURIComponent(g) : '')) });
        break;
      }
      case 'pizarra': if (typeof projectWhiteboard === 'function') projectWhiteboard(); break;
      case 'negro': await post('/api/screen/blackout'); break;
    }
    aviso('En la tele: ' + (item.nombre || nombreDe(item)));
    setTimeout(leerVisible, 250);
  }

  // ───────────────────────────── biblioteca de la tele ─────────────────────────────
  async function cargarMedios() {
    try { medios = await fetch('/api/prepared-media').then(r => r.json()); } catch (e) { medios = []; }
    pintarRejilla(); pintarAhora();
  }

  function pintarRejilla() {
    const q = ($('escBuscar').value || '').trim().toLowerCase();
    const tipoOk = t => !filtroTipo || (filtroTipo === 'web' ? t === 'html' : t === filtroTipo);
    const lista = [...(filtroTipo ? [] : FIJOS), ...medios]
      .filter(m => tipoOk(m.tipo))
      .filter(m => !q || (m.nombre + ' ' + (m.descripcion || '')).toLowerCase().includes(q));
    const enTele = teleDeOrden(visible);
    $('escRejilla').innerHTML = lista.length ? lista.map(m => {
      const activo = enTele && enTele.tipo === m.tipo && (m.id.toString().startsWith('f-') || enTele.ruta === m.ruta
        || (m.tipo === 'youtube' && enTele.ruta === extractYouTubeId(m.ruta)));
      return `<div class="esc-tarjeta${activo ? ' activo' : ''}" data-id="${esc(m.id)}">
        <button type="button" class="esc-tarjeta-boton" title="${esc(m.descripcion || 'Proyectar en la tele')}">
          <span class="esc-tarjeta-vista">${miniatura(m.tipo, m.ruta)}</span>
          <span class="esc-tarjeta-pie"><span class="esc-tarjeta-tipo">${(TIPOS[m.tipo] || {}).i || ''}</span>${esc(m.nombre)}</span>
        </button>
        ${m.tipo === 'mapa' ? '<input type="text" id="escGrupo" class="esc-grupo" placeholder="grupo" title="Vacío: el primer grupo">' : ''}
        ${String(m.id).startsWith('f-') ? '' : `<span class="esc-tarjeta-acc"><button type="button" data-renombrar="${m.id}" title="Cambiar el nombre y la descripción">✏</button><button type="button" data-borrar="${m.id}" title="Quitar de la biblioteca">✕</button></span>`}
      </div>`;
    }).join('') : `<p class="esc-vacio">${medios.length ? 'Nada con ese filtro.' : 'Aún no hay nada guardado: pega una URL o suelta un fichero arriba.'}</p>`;
  }

  $('escRejilla').addEventListener('click', async e => {
    const ren = e.target.closest('[data-renombrar]');
    if (ren) {
      const m = medios.find(x => String(x.id) === ren.dataset.renombrar);
      if (!m) return;
      const nombre = prompt('Nombre:', m.nombre);
      if (nombre === null) return;
      const descripcion = prompt('Descripción (opcional):', m.descripcion || '');
      await fetch('/api/prepared-media/' + m.id, { method: 'PUT', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ nombre: nombre.trim() || m.nombre, descripcion: descripcion === null ? m.descripcion : descripcion }) });
      return cargarMedios();
    }
    const borrar = e.target.closest('[data-borrar]');
    if (borrar) {
      const m = medios.find(x => String(x.id) === borrar.dataset.borrar);
      if (!m || !confirm(`¿Quitar «${m.nombre}» de la biblioteca? (el fichero no se borra)`)) return;
      await fetch('/api/prepared-media/' + m.id, { method: 'DELETE' });
      return cargarMedios();
    }
    const boton = e.target.closest('.esc-tarjeta-boton');
    if (!boton) return;
    const id = boton.parentElement.dataset.id;
    const m = [...FIJOS, ...medios].find(x => String(x.id) === id);
    if (m) proyectar(m);
  });
  $('escFiltros').addEventListener('click', e => {
    const b = e.target.closest('.esc-chip');
    if (!b) return;
    filtroTipo = b.dataset.tipo;
    $('escFiltros').querySelectorAll('.esc-chip').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    pintarRejilla();
  });
  $('escBuscar').addEventListener('input', pintarRejilla);

  // ───────────────────────────── pegar o soltar ─────────────────────────────
  function tipoDeUrl(u) {
    if (extractYouTubeId(u)) return 'youtube';
    if (/\.(png|jpe?g|gif|webp|avif|svg)(\?|#|$)/i.test(u)) return 'imagen';
    if (/\.(mp4|webm|mov|m4v)(\?|#|$)/i.test(u)) return 'video';
    if (/\.(mp3|wav|ogg|m4a)(\?|#|$)/i.test(u)) return 'audio';
    return 'html';
  }

  function mostrarDetectado(d) {
    detectado = d;
    const caja = $('escDetectado');
    if (!d) { caja.hidden = true; return; }
    $('escDetectadoTxt').innerHTML = `<span>${(TIPOS[d.tipo] || {}).i}</span> ${esc(TIPOS[d.tipo].n)}`;
    $('escDetVista').innerHTML = miniatura(d.tipo, d.ruta, true);
    $('escDetNombre').value = d.nombre || '';
    $('escDetDesc').value = '';
    caja.hidden = false;
  }

  function leerUrl() {
    const u = $('escUrl').value.trim();
    if (!u) return mostrarDetectado(null);
    const tipo = tipoDeUrl(u);
    let nombre = '';
    try { const x = new URL(u, location.href); nombre = sinExt(decodeURIComponent(x.pathname.split('/').pop())) || x.host; } catch (e) { nombre = u; }
    if (tipo === 'youtube') nombre = 'Vídeo de YouTube';
    mostrarDetectado({ tipo, ruta: u, nombre });
  }
  $('escUrl').addEventListener('input', leerUrl);
  $('escUrl').addEventListener('keydown', e => { if (e.key === 'Enter' && detectado) { e.preventDefault(); proyectar(detectado); } });

  async function subir(fichero) {
    const t = fichero.type || '';
    const ext = (fichero.name.split('.').pop() || '').toLowerCase();
    const tipo = t.startsWith('image/') ? 'imagen' : t.startsWith('video/') ? 'video' : t.startsWith('audio/') ? 'pista'
      : (ext === 'html' || ext === 'htm') ? 'html' : null;
    if (!tipo) { alert('Ese fichero no es una imagen, un vídeo, un audio ni una página HTML.'); return; }
    const fd = new FormData(); fd.append('file', fichero);
    const tipoSubida = { imagen: 'image', video: 'video', pista: 'audio', html: 'html' }[tipo];
    aviso('Subiendo ' + fichero.name + '…');
    const r = await fetch('/api/media/upload?type=' + tipoSubida, { method: 'POST', body: fd }).then(x => x.json()).catch(() => ({}));
    if (!r.success) { alert('No se pudo subir el fichero.'); return; }
    if (tipo === 'pista') {            // una pista de música va al carril de Sonido, a etiquetar
      loadAudioList();
      aviso('Pista subida: ' + r.filename);
      if (typeof openTagModal === 'function') setTimeout(() => openTagModal(r.filename, { categories: [], systems: [] }), 400);
      return;
    }
    $('escUrl').value = r.url;
    mostrarDetectado({ tipo, ruta: r.url, nombre: sinExt(fichero.name) });
  }

  const zona = $('escSoltar');
  ['dragenter', 'dragover'].forEach(ev => zona.addEventListener(ev, e => { e.preventDefault(); zona.classList.add('encima'); }));
  ['dragleave', 'drop'].forEach(ev => zona.addEventListener(ev, () => zona.classList.remove('encima')));
  zona.addEventListener('drop', e => {
    e.preventDefault();
    const f = e.dataTransfer.files && e.dataTransfer.files[0];
    if (f) return subir(f);
    const u = e.dataTransfer.getData('text/uri-list') || e.dataTransfer.getData('text/plain');
    if (u) { $('escUrl').value = u.trim(); leerUrl(); }
  });
  $('escSubir').addEventListener('click', () => {
    const i = document.createElement('input');
    i.type = 'file'; i.accept = 'image/*,video/*,audio/*,.html,.htm';
    i.onchange = () => i.files[0] && subir(i.files[0]);
    i.click();
  });
  $('escProyectarYa').addEventListener('click', () => detectado && proyectar({ ...detectado, nombre: $('escDetNombre').value.trim() || detectado.nombre }));
  $('escDetCerrar').addEventListener('click', () => { $('escUrl').value = ''; mostrarDetectado(null); });
  async function guardarDetectado() {
    if (!detectado) return;
    const nombre = $('escDetNombre').value.trim();
    if (!nombre) { $('escDetNombre').focus(); aviso('Ponle un nombre para guardarlo'); return; }
    const r = await post('/api/prepared-media', { nombre, tipo: detectado.tipo, ruta: detectado.ruta, descripcion: $('escDetDesc').value.trim() });
    if (r.error) { alert(r.error); return; }
    $('escUrl').value = ''; mostrarDetectado(null);
    aviso('Guardado en la biblioteca: ' + nombre);
    cargarMedios();
  }
  $('escGuardarMedio').addEventListener('click', guardarDetectado);
  ['escDetNombre', 'escDetDesc'].forEach(id => $(id).addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); guardarDetectado(); } }));

  // ───────────────────────────── explorador: lo ya subido y la carpeta del mundo ─────────────────────────────
  const exp = { raiz: 'mundo', ruta: '' };
  async function explorar(raiz, ruta) {
    exp.raiz = raiz; exp.ruta = ruta || '';
    $('escExplorador').querySelectorAll('[data-raiz]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.raiz === raiz)));
    const lista = $('escExpLista');
    lista.innerHTML = '<p class="esc-vacio">Cargando…</p>';
    let r;
    try { r = await fetch(`/api/escenario/explorar?raiz=${raiz}&ruta=${encodeURIComponent(exp.ruta)}`).then(x => x.json()); } catch (e) { r = { error: 'Sin conexión' }; }
    const partes = exp.ruta ? exp.ruta.split('/') : [];
    $('escMigas').innerHTML = `<button type="button" data-ir="">${raiz === 'mundo' ? 'Mundo' : 'Subidas'}</button>`
      + partes.map((p, i) => ` / <button type="button" data-ir="${esc(partes.slice(0, i + 1).join('/'))}">${esc(p)}</button>`).join('');
    if (r.error && !r.carpetas) { lista.innerHTML = `<p class="esc-vacio">${esc(r.error)}</p>`; return; }
    const carpetas = (r.carpetas || []).map(c => `<button type="button" class="esc-exp-carpeta" data-ir="${esc(c.ruta)}"><span>📁</span> ${esc(c.nombre)}</button>`).join('');
    const ficheros = (r.ficheros || []).map(f => `<button type="button" class="esc-exp-fichero" data-url="${esc(f.url)}" data-tipo="${f.tipo}" data-nombre="${esc(f.nombre)}" title="${esc(f.nombre)}">
        <span class="esc-tarjeta-vista">${miniatura(f.tipo, f.url)}</span><span class="esc-exp-nombre">${esc(f.nombre)}</span></button>`).join('');
    lista.innerHTML = (carpetas ? `<div class="esc-exp-carpetas">${carpetas}</div>` : '')
      + (ficheros ? `<div class="esc-exp-ficheros">${ficheros}</div>` : '')
      || '<p class="esc-vacio">No hay imágenes, vídeos ni carpetas aquí.</p>';
  }
  $('escExplorar').addEventListener('click', () => {
    const abrir = $('escExplorador').hidden;
    $('escExplorador').hidden = !abrir;
    $('escExplorar').setAttribute('aria-expanded', String(abrir));
    if (abrir) explorar(exp.raiz, exp.ruta);
  });
  $('escExplorador').addEventListener('click', e => {
    const raiz = e.target.closest('[data-raiz]');
    if (raiz) return explorar(raiz.dataset.raiz, '');
    const ir = e.target.closest('[data-ir]');
    if (ir) return explorar(exp.raiz, ir.dataset.ir);
    const f = e.target.closest('.esc-exp-fichero');
    if (f) {
      $('escExpLista').querySelectorAll('.esc-exp-fichero').forEach(x => x.classList.toggle('elegido', x === f));
      $('escUrl').value = f.dataset.url;
      mostrarDetectado({ tipo: f.dataset.tipo, ruta: f.dataset.url, nombre: f.dataset.nombre });
    }
  });

  // ───────────────────────────── sonido ─────────────────────────────
  const sistemaId = (() => { try { return JSON.parse($('system-config').textContent || '{}').id || ''; } catch (e) { return ''; } })();
  const pistasDe = cat => (window.audioAllTracks || audioAllTracks || []).filter(t => t.categories.includes(cat)
    && (!t.systems.length || !sistemaId || t.systems.includes(sistemaId)));

  function pintarSonido() {
    $('escAmbientes').innerHTML = AMBIENTES.map(([cat, i, n]) => {
      const k = pistasDe(cat).length;
      return `<button type="button" class="esc-ambiente" data-cat="${cat}" aria-pressed="${ambienteActual === cat}" ${k ? '' : 'disabled'}
        title="${k ? `${k} pista${k > 1 ? 's' : ''}` : 'Sin pistas con esta etiqueta'}"><span>${i}</span>${n}<small>${k}</small></button>`;
    }).join('');
    const efectos = pistasDe('sting');
    $('escEfectos').innerHTML = efectos.length
      ? efectos.map(t => `<button type="button" class="esc-efecto" data-pista="${esc(t.filename)}" title="${esc(t.filename)}">${esc(bonito(t.filename))}</button>`).join('')
      : '<p class="esc-vacio">Etiqueta pistas cortas como «Efectos» (en «Pistas, etiquetas y listas») y saldrán aquí.</p>';
  }

  function ponerAmbiente(cat) {
    const lista = pistasDe(cat);
    if (!lista.length) return;
    ambienteActual = cat;
    audioActiveCategory = cat;
    document.querySelectorAll('#audioCategoryFilters .audio-filter-btn').forEach(b => b.classList.toggle('active', b.dataset.cat === cat));
    renderAudioList();
    const otras = lista.filter(t => t.filename !== audioSelectedTrack);
    const p = (otras.length ? otras : lista)[Math.floor(Math.random() * (otras.length || lista.length))];
    selectAudioTrack(p.filename);
    playMasterAudio();
    pintarSonido();
    aviso('Ambiente: ' + AMBIENTES.find(a => a[0] === cat)[2]);
  }

  $('escAmbientes').addEventListener('click', e => { const b = e.target.closest('.esc-ambiente'); if (b && !b.disabled) ponerAmbiente(b.dataset.cat); });
  $('escEfectos').addEventListener('click', e => {
    const b = e.target.closest('.esc-efecto');
    if (!b) return;
    const a = new Audio(URL_PISTA(b.dataset.pista));
    a.volume = Math.min(1, parseFloat($('masterVolume').value || '0.8') + 0.15);
    a.play().catch(() => aviso('El navegador no dejó sonar el efecto'));
    b.classList.add('sonando'); a.onended = () => b.classList.remove('sonando');
  });

  // master.js avisa de cada estado del reproductor
  window.escenarioSonando = m => {
    const antes = sonando && sonando.pista;
    sonando = m;
    $('audioNowPlaying').textContent = m.pista ? (m.sonando ? '▶ ' : '⏸ ') + bonito(m.pista) : 'Sin música';
    if (ambienteActual && m.pista && m.pista !== antes && !pistasDe(ambienteActual).some(t => t.filename === m.pista)) { ambienteActual = ''; pintarSonido(); }
  };
  // y cada vez que repinta la lista de pistas (al cargarlas o etiquetarlas), se recuentan ambientes y efectos
  const renderOriginal = window.renderAudioList;
  if (typeof renderOriginal === 'function') window.renderAudioList = function () { const r = renderOriginal.apply(this, arguments); pintarSonido(); return r; };

  // ───────────────────────────── escenas ─────────────────────────────
  let escenas = [];
  async function cargarEscenas() {
    try { escenas = await fetch('/api/escenas').then(r => r.json()); } catch (e) { escenas = []; }
    pintarEscenas();
  }
  function resumen(s) {
    const p = [];
    if (s.tele) p.push((TIPOS[s.tele.tipo] || {}).i + ' ' + (s.tele.nombre || TIPOS[s.tele.tipo].n));
    if (s.ambiente) p.push('♪ ' + ((AMBIENTES.find(a => a[0] === s.ambiente) || [])[2] || s.ambiente));
    else if (s.pista) p.push('♪ ' + bonito(s.pista));
    if (s.antorcha) p.push('🔥 ' + s.antorcha + ' min');
    return p;
  }
  function pintarEscenas() {
    $('escEscenas').innerHTML = escenas.length ? escenas.map(s => `<div class="esc-escena" data-id="${esc(s.id)}">
        <button type="button" class="esc-escena-boton" title="Montar: ${esc(resumen(s).join(' · '))}"><b>${esc(s.nombre)}</b><small>${esc(resumen(s).join(' · '))}</small></button>
        <button type="button" class="esc-borrar" data-borrar-escena="${esc(s.id)}" title="Borrar la escena">×</button></div>`).join('')
      : '<p class="esc-vacio">Pon algo en la tele y un ambiente, y pulsa «Guardar lo de ahora»: la escena se monta luego con un clic.</p>';
  }
  async function montar(s) {
    if (s.tele) await proyectar({ ...s.tele, nombre: s.tele.nombre });
    if (s.ambiente) ponerAmbiente(s.ambiente);
    else if (s.pista) { selectAudioTrack(s.pista); playMasterAudio(); }
    if (s.antorcha) await post('/api/torch/start', { duration_seconds: s.antorcha * 60 });
    aviso('Escena: ' + s.nombre);
  }
  $('escEscenas').addEventListener('click', async e => {
    const borrar = e.target.closest('[data-borrar-escena]');
    if (borrar) {
      const s = escenas.find(x => x.id === borrar.dataset.borrarEscena);
      if (s && confirm(`¿Borrar la escena «${s.nombre}»?`)) { await fetch('/api/escenas/' + s.id, { method: 'DELETE' }); cargarEscenas(); }
      return;
    }
    const b = e.target.closest('.esc-escena-boton');
    if (b) { const s = escenas.find(x => x.id === b.parentElement.dataset.id); if (s) montar(s); }
  });
  $('escGuardarEscena').addEventListener('click', async () => {
    await leerVisible();
    const tele = teleDeOrden(visible);
    if (tele) tele.nombre = nombreDe(tele);
    const suena = sonando && sonando.sonando && sonando.pista;
    const ambiente = suena && ambienteActual && pistasDe(ambienteActual).some(t => t.filename === sonando.pista) ? ambienteActual : null;
    const pista = suena && !ambiente ? sonando.pista : null;
    let antorcha = null;
    try { const t = await fetch('/api/torch/state').then(r => r.json()); if (t.is_running) antorcha = Math.round(t.duration_seconds / 60); } catch (e) { /* sin antorcha */ }
    const s = { tele, ambiente, pista, antorcha };
    const partes = resumen(s);
    if (!partes.length) { alert('No hay nada que guardar: pon algo en la tele, un ambiente o la antorcha.'); return; }
    const nombre = prompt('Nombre de la escena:\n' + partes.join('\n'), '');
    if (!nombre || !nombre.trim()) return;
    const r = await post('/api/escenas', { ...s, nombre: nombre.trim() });
    if (r.error) { alert(r.error); return; }
    cargarEscenas();
    aviso('Escena guardada: ' + r.nombre);
  });

  // ───────────────────────────── arranque ─────────────────────────────
  let sondeo = null;
  window.escenarioVisible = () => {
    leerVisible();
    if (!sondeo) sondeo = setInterval(() => { if (raiz.classList.contains('visible') && !document.hidden) leerVisible(); }, 2500);
  };
  cargarMedios();
  cargarEscenas();
  pintarSonido();
  pintarAhora();
})();
