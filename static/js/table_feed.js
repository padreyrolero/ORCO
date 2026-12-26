/* Tiradas de la mesa en la pantalla de máster y en la de jugadores.
 *   <script src="…/table_feed.js" data-mode="master"> → panel plegable con jugadores conectados, últimas tiradas y un campo para tirar como máster.
 *   <script src="…/table_feed.js" data-mode="screen"> → tarjetas grandes que aparecen unos segundos cuando alguien tira.
 * Lee GET /api/table/rolls (tiradas y mensajes de chat) y GET /api/table/presence; las tiradas las hace el servidor (POST /api/table/roll).
 */
(() => {
  'use strict';
  const MODE = (document.currentScript && document.currentScript.dataset.mode) || 'master';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const css = `
  .tf-wrap{position:fixed;z-index:9000;font-family:'IM Fell English',Georgia,serif;color:#ecd9ab}
  .tf-master{right:14px;bottom:14px;display:flex;flex-direction:column;align-items:flex-end;gap:8px}
  .tf-pill{display:flex;align-items:center;gap:8px;padding:9px 14px;background:#241a0d;border:2px solid #cf9a35;border-radius:24px;cursor:pointer;font-size:15px;box-shadow:0 4px 14px rgba(0,0,0,.55)}
  .tf-pill.flash{animation:tf-flash .9s}
  .tf-pill b{font-weight:normal;color:#eccb70}
  .tf-dot{width:9px;height:9px;border-radius:50%;background:#4caf50;box-shadow:0 0 6px #4caf50}
  .tf-panel{width:min(330px,92vw);max-height:60vh;overflow:auto;background:#1c1208;border:2px solid #cf9a35;border-radius:10px;padding:12px;box-shadow:0 8px 24px rgba(0,0,0,.65)}
  .tf-panel[hidden]{display:none}
  .tf-hist{display:block;width:100%;margin-top:8px;padding:7px;background:transparent;color:#ecd9ab;border:1px dashed #6b4a26;border-radius:6px;cursor:pointer;font:inherit;font-size:12px}
  .tf-hist:hover{border-color:#cf9a35}
  .tf-hv{position:fixed;inset:0;z-index:100000;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center}
  .tf-hv[hidden]{display:none}
  .tf-hv-box{width:min(760px,94vw);max-height:84vh;display:flex;flex-direction:column;background:#1c1208;color:#ecd9ab;border:2px solid #cf9a35;border-radius:10px;box-shadow:0 12px 40px rgba(0,0,0,.7);font:14px/1.45 system-ui,sans-serif}
  .tf-hv-cab{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid #6b4a26}
  .tf-hv-cab b{flex:1;font-size:16px}
  .tf-hv-cab button{background:transparent;color:#ecd9ab;border:1px solid #6b4a26;border-radius:5px;padding:5px 10px;cursor:pointer;font:inherit}
  .tf-hv-cuerpo{display:flex;min-height:0;flex:1}
  .tf-hv-dias{width:190px;overflow:auto;border-right:1px solid #6b4a26}
  .tf-hv-dias button{display:block;width:100%;text-align:left;padding:8px 12px;background:transparent;color:#ecd9ab;border:0;border-bottom:1px solid #3a2a16;cursor:pointer;font:inherit}
  .tf-hv-dias button small{display:block;color:#a8936a;font-size:11px}
  .tf-hv-dias button.on{background:#3a2a16}
  .tf-hv-lista{flex:1;overflow:auto;padding:8px 14px}
  .tf-hv-e{padding:4px 0;border-bottom:1px solid #2a1d0f;font-size:13px}
  .tf-hv-e .h{color:#a8936a;font-variant-numeric:tabular-nums;margin-right:6px}
  .tf-hv-e .n{font-weight:700;color:#cf9a35}
  .tf-h{font-size:11px;letter-spacing:1px;color:#cf9a35;margin:8px 0 6px;text-transform:uppercase}
  .tf-h:first-child{margin-top:0}
  .tf-who{display:flex;flex-wrap:wrap;gap:6px}
  .tf-chip{padding:3px 8px;border:1px solid #6b4a26;border-radius:12px;font-size:13px;background:#2a1e10}
  .tf-chip.gm{border-color:#cf9a35}
  .tf-row{display:flex;gap:8px;align-items:baseline;padding:5px 0;border-bottom:1px dashed #4a3319;font-size:14px}
  .tf-row .n{font-weight:bold;font-size:17px;color:#fff;min-width:34px;text-align:right}
  .tf-row .w{color:#cf9a35;white-space:nowrap;max-width:38%;overflow:hidden;text-overflow:ellipsis}
  .tf-row .l{flex:1;color:#b89860;font-size:12px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
  .tf-row.crit .n{color:#ffd34d;text-shadow:0 0 8px #ffd34d}.tf-row.fum .n{color:#ff6b5a}
  .tf-ok{color:#6fd072}.tf-no{color:#e5584a}
  .tf-row.secreto{background:rgba(207,154,53,.12);border-bottom-style:solid}.tf-row.secreto .w{color:#ffd34d}
  .tf-form{display:flex;gap:6px;margin-top:10px}
  .tf-form input{flex:1;min-width:0;padding:7px;color:#ecd9ab;background:#120b05;border:1px solid #6b4a26;border-radius:5px;font-size:14px}
  .tf-form button{padding:7px 12px;background:#cf9a35;color:#1c1208;border:0;border-radius:5px;font-weight:700;cursor:pointer}
  .tf-err{color:#e5584a;font-size:12px;margin-top:4px}
  .tf-empty{color:#b89860;font-size:13px}

  .tf-screen{top:18px;right:18px;display:flex;flex-direction:column;gap:12px;align-items:flex-end;pointer-events:none}
  .tf-card{min-width:300px;max-width:560px;padding:14px 20px;text-align:center;background:rgba(28,18,8,.93);border:3px solid #cf9a35;border-radius:14px;box-shadow:0 10px 30px rgba(0,0,0,.7);animation:tf-in .35s ease-out}
  .tf-card.out{animation:tf-out .5s forwards}
  .tf-card.crit{border-color:#ffd34d;box-shadow:0 0 34px rgba(255,211,77,.7)}
  .tf-card.fum{border-color:#e5584a;box-shadow:0 0 34px rgba(229,88,74,.6)}
  .tf-c-who{font-size:20px;color:#cf9a35}.tf-c-what{font-size:15px;color:#b89860;margin-top:2px}
  .tf-c-n{font-size:64px;line-height:1.15;font-weight:bold;color:#fff;margin:4px 0}
  .tf-c-x{font-size:15px;color:#b89860}
  .tf-c-o{display:inline-block;margin-top:6px;padding:4px 12px;border-radius:6px;font-size:15px;font-weight:700;letter-spacing:1px}
  .tf-c-o.ok{background:#6fd072;color:#0d2a0f}.tf-c-o.no{background:#e5584a;color:#fff}.tf-c-o.crit{background:#ffd34d;color:#3a2600}
  @keyframes tf-in{from{transform:translateX(60px) scale(.9);opacity:0}to{transform:none;opacity:1}}
  @keyframes tf-out{to{transform:translateX(60px);opacity:0}}
  @keyframes tf-flash{0%,100%{background:#241a0d}30%{background:#7a4a10}}
  .tf-pets{position:fixed;z-index:9001;top:84px;right:14px;display:flex;flex-direction:column;gap:8px;width:min(330px,92vw);font-family:'IM Fell English',Georgia,serif}
  .tf-pet{padding:10px 12px;background:#1c1208;color:#ecd9ab;border:2px solid #cf9a35;border-radius:10px;box-shadow:0 8px 24px rgba(0,0,0,.6);animation:tf-in .3s ease-out}
  .tf-pet-t{font-size:11px;letter-spacing:1px;text-transform:uppercase;color:#cf9a35}
  .tf-pet-q{font-size:16px;margin:4px 0 8px;white-space:pre-wrap;word-break:break-word}
  .tf-pet-b{display:flex;gap:8px}
  .tf-pet-b button{flex:1;padding:7px;border:0;border-radius:5px;font-weight:700;cursor:pointer}
  .tf-pet-b .si{background:#6fd072;color:#0d2a0f}.tf-pet-b .no{background:#e5584a;color:#fff}
  `;
  const style = document.createElement('style');
  style.textContent = css;
  document.head.appendChild(style);

  const wrap = document.createElement('div');
  wrap.className = 'tf-wrap ' + (MODE === 'screen' ? 'tf-screen' : 'tf-master');
  document.body.appendChild(wrap);

  let lastId = null;
  let feed = [];
  let present = [];
  let open = false;

  const outcome = r => (r.crit === 'max' ? '¡CRÍTICO!' : r.crit === 'min' ? (r.outcome === 'failure' ? 'FALLO CRÍTICO' : '¡PIFIA!')
    : r.outcome === 'success' ? 'ÉXITO' : r.outcome === 'failure' ? 'FALLO' : '');
  const outCls = r => (r.crit === 'max' ? 'crit' : r.outcome === 'success' ? 'ok' : 'no');

  /* ---------- Pantalla de jugadores: tarjetas temporales ---------- */
  function showCard(r) {
    if (r.kind === 'msg') return;                       // los mensajes de chat no salen en la pantalla de jugadores
    const card = document.createElement('div');
    card.className = 'tf-card' + (r.crit === 'max' ? ' crit' : r.crit === 'min' ? ' fum' : '');
    wrap.appendChild(card);
    while (wrap.children.length > 2) wrap.removeChild(wrap.firstChild);
    if (window.DiceAnim) {
      window.DiceAnim.show(card, r, { size: 'l' });     // dados rodando, modificador y total
    } else {
      card.innerHTML = `<div class="tf-c-who">${esc(r.who)}</div><div class="tf-c-n">${r.total}</div><div class="tf-c-x">${esc(r.expr)} → ${esc(r.text)}</div>`;
    }
    setTimeout(() => { card.classList.add('out'); setTimeout(() => card.remove(), 500); }, 10000);
  }

  /* ---------- Pantalla de máster: panel plegable ---------- */
  // ── Historial de la mesa (solo el máster): días con chat y tiradas del mundo activo, y guardar un día como nota
  let hv = null, hvDia = null;
  function abrirHistorial() {
    if (!hv) {
      hv = document.createElement('div'); hv.className = 'tf-hv'; hv.hidden = true;
      hv.innerHTML = `<div class="tf-hv-box" role="dialog" aria-label="Historial de la mesa">
        <div class="tf-hv-cab"><b>📜 Historial de la mesa</b><button type="button" id="tf-hv-nota" title="Guardar este día como nota del mundo (Mesa/Sesión …md)">💾 Guardar como nota</button><button type="button" id="tf-hv-x">Cerrar</button></div>
        <div class="tf-hv-cuerpo"><div class="tf-hv-dias" id="tf-hv-dias"></div><div class="tf-hv-lista" id="tf-hv-lista"></div></div></div>`;
      document.body.appendChild(hv);
      hv.addEventListener('click', e => { if (e.target === hv) hv.hidden = true; });
      hv.querySelector('#tf-hv-x').onclick = () => { hv.hidden = true; };
      hv.querySelector('#tf-hv-nota').onclick = guardarNota;
    }
    hv.hidden = false;
    const dias = hv.querySelector('#tf-hv-dias'), lista = hv.querySelector('#tf-hv-lista');
    dias.innerHTML = ''; lista.innerHTML = '<div class="tf-empty">Cargando…</div>';
    fetch('/api/table/historial', { cache: 'no-store' }).then(r => r.json()).then(d => {
      if (!d.success) { lista.innerHTML = `<div class="tf-empty">${esc(d.error || 'No hay historial.')}</div>`; return; }
      if (!d.dias.length) { lista.innerHTML = '<div class="tf-empty">Este mundo aún no tiene chat ni tiradas.</div>'; return; }
      dias.innerHTML = d.dias.map(x => `<button type="button" data-dia="${x.dia}">${x.dia}<small>${x.primero}–${x.ultimo} · ${x.tiradas} tiradas · ${x.mensajes} mensajes</small></button>`).join('');
      dias.querySelectorAll('[data-dia]').forEach(b => b.onclick = () => verDia(b.dataset.dia));
      verDia(d.dias[0].dia);
    }).catch(() => { lista.innerHTML = '<div class="tf-empty">Sin conexión.</div>'; });
  }
  function verDia(dia) {
    hvDia = dia;
    hv.querySelectorAll('#tf-hv-dias [data-dia]').forEach(b => b.classList.toggle('on', b.dataset.dia === dia));
    const lista = hv.querySelector('#tf-hv-lista');
    fetch(`/api/table/historial/${dia}`, { cache: 'no-store' }).then(r => r.json()).then(d => {
      const hora = t => new Date((t || 0) * 1000).toLocaleTimeString('es-ES', { hour: '2-digit', minute: '2-digit' });
      lista.innerHTML = (d.entradas || []).map(r => r.kind === 'msg'
        ? `<div class="tf-hv-e"><span class="h">${hora(r.ts)}</span>${r.secreto ? '🔒 ' : ''}<b>${esc(r.who)}</b>${r.secreto ? ' → ' + esc(r.para === 'gm' ? 'Máster' : (r.para_nombre || '')) : ''}: ${esc(r.text)}</div>`
        : `<div class="tf-hv-e"><span class="h">${hora(r.ts)}</span>🎲 <b>${esc(r.who)}</b>${r.label ? ' · ' + esc(r.label) : ''}: ${esc(r.expr)} → ${esc(r.text)} = <span class="n">${r.total}</span>${r.crit === 'max' ? ' ¡CRÍTICO!' : r.crit === 'min' ? ' ¡PIFIA!' : ''}${r.outcome === 'success' ? ' ✓' : r.outcome === 'failure' ? ' ✗' : ''}</div>`).join('')
        || '<div class="tf-empty">Nada ese día.</div>';
    });
  }
  function guardarNota() {
    if (!hvDia) return;
    fetch(`/api/table/historial/${hvDia}/nota`, { method: 'POST' }).then(r => r.json()).then(d => {
      if (!d.success) { alert('No se pudo guardar la nota.'); return; }
      if (confirm(`Guardado en ${d.nota}. ¿Abrirla en Campaña?`)) window.open('/campana#' + encodeURIComponent(d.nota), '_blank');
    });
  }

  function renderMaster() {
    const players = present.filter(p => p.role !== 'gm');
    const pill = `<div class="tf-pill" id="tf-pill" title="Tiradas y jugadores conectados"><span>🎲 Mesa</span><span class="tf-dot"></span><b>${players.length}</b></div>`;
    const rows = feed.slice(0, 8).map(r => r.kind === 'msg' ? `
      <div class="tf-row ${r.secreto ? 'secreto' : ''}"><span class="w">${r.secreto ? '🔒 ' : ''}${esc(r.who)}${r.secreto ? ' → ' + esc(r.para === 'gm' ? 'Máster' : (r.para_nombre || '')) : ''}</span><span class="l" style="white-space:normal">💬 ${esc(r.text)}</span></div>` : `
      <div class="tf-row ${r.crit === 'max' ? 'crit' : r.crit === 'min' ? 'fum' : ''}">
        <span class="w">${esc(r.who)}</span><span class="l">${esc(r.label || r.expr)}</span>
        <span class="n">${r.total}</span>${r.outcome === 'success' ? '<span class="tf-ok">✓</span>' : r.outcome === 'failure' ? '<span class="tf-no">✗</span>' : ''}
      </div>`).join('') || '<div class="tf-empty">Todavía no ha tirado nadie.</div>';
    const who = present.length ? present.map(p => `<span class="tf-chip ${p.role === 'gm' ? 'gm' : ''}">${p.role === 'gm' ? '🎲 ' : '● '}${esc(p.name)}</span>`).join('')
      : '<span class="tf-empty">Nadie conectado.</span>';
    const keep = (document.getElementById('tf-expr') || {}).value;
    const paraAntes = (document.getElementById('tf-para') || {}).value || '';
    const destinos = present.filter(p => p.role !== 'gm' && p.char_id != null)
      .filter((p, i, a) => a.findIndex(q => q.char_id === p.char_id) === i);
    const para = `<select id="tf-para" title="Para quién" style="max-width:40%;padding:6px;color:#ecd9ab;background:#120b05;border:1px solid #6b4a26;border-radius:5px">
      <option value="">Todos</option>${destinos.map(p => `<option value="${p.char_id}" ${String(p.char_id) === paraAntes ? 'selected' : ''}>🔒 ${esc(p.name)}</option>`).join('')}</select>`;
    wrap.innerHTML = `
      <div class="tf-panel" id="tf-panel" ${open ? '' : 'hidden'}>
        <div class="tf-h">Conectados</div><div class="tf-who">${who}</div>
        <div class="tf-h">Últimas tiradas</div>${rows}
        <div class="tf-form"><input id="tf-expr" value="${esc(keep || '1d20')}" placeholder="1d20+3" maxlength="40"><button id="tf-go" type="button">Tirar</button></div>
        <div class="tf-form">${para}<input id="tf-msg" placeholder="Mensaje al chat…" maxlength="300"><button id="tf-say" type="button">Enviar</button></div>
        <div class="tf-err" id="tf-err"></div>
        <button type="button" id="tf-hist" class="tf-hist" title="Todo el chat y las tiradas de este mundo, por días">📜 Historial de la mesa</button>
      </div>${pill}`;
    document.getElementById('tf-pill').onclick = () => { open = !open; renderMaster(); };
    document.getElementById('tf-hist').onclick = abrirHistorial;
    const go = async () => {
      const expr = document.getElementById('tf-expr').value;
      try {
        const res = await fetch('/api/table/roll', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ expr, who: 'Máster', client_id: 'master' }) });
        const data = await res.json();
        if (!data.success) { document.getElementById('tf-err').textContent = data.error || 'No se pudo tirar'; return; }
        feed.unshift(data.roll); lastId = Math.max(lastId || 0, data.roll.id); renderMaster();
      } catch (e) { document.getElementById('tf-err').textContent = 'Sin conexión.'; }
    };
    document.getElementById('tf-go').onclick = go;
    const say = async () => {
      const inp = document.getElementById('tf-msg'); const text = inp.value.trim(); if (!text) return;
      try {
        const para = (document.getElementById('tf-para') || {}).value || null;
        const res = await fetch('/api/table/chat', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text, who: 'Máster', client_id: 'master', para }) });
        const data = await res.json();
        if (data.success) { inp.value = ''; feed.unshift(data.roll); lastId = Math.max(lastId || 0, data.roll.id); renderMaster(); }
      } catch (e) { document.getElementById('tf-err').textContent = 'Sin conexión.'; }
    };
    document.getElementById('tf-say').onclick = say;
    document.getElementById('tf-msg').onkeydown = e => { if (e.key === 'Enter') say(); };
    document.getElementById('tf-expr').onkeydown = e => { if (e.key === 'Enter') go(); };
  }

  /* ---------- Datos ---------- */
  async function pollRolls() {
    try {
      const quien = MODE === 'master' ? '&gm=1' : '';     // la pantalla de jugadores nunca recibe los secretos
      const url = (lastId == null ? '/api/table/rolls?limit=8' : `/api/table/rolls?since=${lastId}`) + quien;
      const d = await (await fetch(url, { cache: 'no-store' })).json();
      const rolls = (d.rolls || []).slice().sort((a, b) => a.id - b.id);
      const first = lastId == null;
      lastId = rolls.length ? rolls[rolls.length - 1].id : (d.last_id || lastId || 0);
      if (!rolls.length) { if (first && MODE === 'master') renderMaster(); return; }
      if (MODE === 'screen') { if (!first) rolls.forEach(showCard); return; }
      rolls.forEach(r => feed.unshift(r));
      feed = feed.slice(0, 20);
      if (!first) { open = true; }
      renderMaster();
      if (!first) { const p = document.getElementById('tf-pill'); if (p) p.classList.add('flash'); }
    } catch (e) { /* sin red: se reintenta en el siguiente ciclo */ }
  }
  async function pollPresence() {
    if (MODE !== 'master') return;
    try {
      const d = await (await fetch('/api/table/presence', { cache: 'no-store' })).json();
      const next = d.present || [];
      if (JSON.stringify(next) !== JSON.stringify(present)) { present = next; renderMaster(); }
    } catch (e) { /* idem */ }
  }

  /* ---------- Peticiones de los jugadores (curarse, cambiar la ficha): el máster acepta o rechaza ---------- */
  const pets = document.createElement('div');
  pets.className = 'tf-pets';
  pets.setAttribute('aria-live', 'polite');
  let petsSig = '';
  const petTexto = p => p.tipo === 'cura' ? `quiere curarse ${p.nuevo} PG (tiene ${p.antes})`
    : `quiere cambiar «${p.etiqueta}»:\n${p.antes || '—'} → ${p.nuevo || '—'}`;
  async function pollPeticiones() {
    try {
      const d = await (await fetch('/api/peticiones?estado=pendiente', { cache: 'no-store' })).json();
      const lista = (d.peticiones || []).slice().reverse();
      const sig = JSON.stringify(lista.map(p => p.id));
      if (sig === petsSig) return;
      petsSig = sig;
      pets.innerHTML = lista.map(p => `
        <div class="tf-pet" data-pet="${p.id}">
          <div class="tf-pet-t">Petición de ${esc(p.quien)}</div>
          <div class="tf-pet-q">${esc(p.quien)} ${esc(petTexto(p))}</div>
          <div class="tf-pet-b"><button type="button" class="si" data-ok="${p.id}">Aceptar</button><button type="button" class="no" data-no="${p.id}">Rechazar</button></div>
        </div>`).join('');
      pets.querySelectorAll('[data-ok],[data-no]').forEach(b => b.onclick = async () => {
        const id = b.dataset.ok || b.dataset.no;
        b.closest('.tf-pet').querySelectorAll('button').forEach(x => { x.disabled = true; });
        try {
          const r = await (await fetch(`/api/peticiones/${id}/${b.dataset.ok ? 'aceptar' : 'rechazar'}`, { method: 'POST' })).json();
          if (!r.success && r.error) alert(r.error);
        } catch (e) { /* se reintenta al refrescar */ }
        petsSig = ''; pollPeticiones();
        if (b.dataset.ok && typeof window.loadGameState === 'function') window.loadGameState();
      });
    } catch (e) { /* sin red */ }
  }

  if (MODE === 'master') { renderMaster(); document.body.appendChild(pets); pollPeticiones(); setInterval(pollPeticiones, 2000); }
  pollRolls(); pollPresence();
  setInterval(pollRolls, 1500);
  setInterval(pollPresence, 4000);
})();
