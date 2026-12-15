/* Ficha de personaje para el móvil (se abre por Tailscale): cada jugador elige uno de los personajes de la partida y desde su ficha
 * controla la vida, tira dados y habla en el chat. Tres pestañas: Ficha (la suya), Mesa (todos, con los turnos) y Chat (tiradas y mensajes).
 *  - Las tiradas las hace el servidor y las ven todos: el chat, el panel de máster y la pantalla de jugadores (animación de dados).
 *  - La ficha se resume según el sistema activo (GET /api/table/sheet/<id>) y sus tiradas se pueden pulsar.
 *  - El botón 🎲 de la cabecera (o ?gm=1) activa los controles de máster. ?demo=1 usa datos de ejemplo solo en este navegador.
 */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* sin almacenamiento: no pasa nada */ } },
    del(k) { try { localStorage.removeItem(k); } catch (e) { /* idem */ } },
  };
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const signed = n => (n >= 0 ? '+' + n : String(n));

  const params = new URLSearchParams(location.search);
  if (params.get('gm') === '1') store.set('tpGM', '1');
  if (params.get('gm') === '0') store.del('tpGM');
  const demo = params.get('demo') === '1';

  /* ---------------- Estado ---------------- */
  let gm = store.get('tpGM') === '1';
  // La pestaña inicial es siempre «Ficha» (ahí se elige personaje); luego se acuerda la última que usaste.
  let tab = ['ficha', 'mesa', 'chat'].includes(store.get('tpTab')) ? store.get('tpTab') : 'ficha';
  let chars = [];
  let round = 1;
  let lastSig = '';
  let mode = null;            // hoja inferior: 'char' | 'dice' | null
  let openId = null;
  let fichaKey = '';
  let prevCurId = null;
  let tick = 0;
  let present = new Set();
  let messages = [];
  let lastMsgId = null;
  let unread = 0;
  let toastTimer = null;
  let lastCmdTs = null;
  const prevHp = new Map();
  const sheetCache = new Map();
  const dice = { pool: { 20: 1 }, mod: 0, adv: 'n', label: '', who: '' };

  let clientId = store.get('tpClient');
  if (!clientId) { clientId = 'c' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36); store.set('tpClient', clientId); }

  const demoChars = [
    { id: 1001, name: 'Sabela Orr', hp: 14, max_hp: 18, type: 'player', ac: 7, initiative: 9 },
    { id: 1002, name: 'Thorin Yunquebrasa', hp: 24, max_hp: 30, type: 'player', ac: 3, initiative: 7 },
    { id: 1003, name: 'Ysolde', hp: 9, max_hp: 12, type: 'player', ac: 9, initiative: 6 },
    { id: 1004, name: 'Sectario fanático', hp: 8, max_hp: 30, type: 'monster', ac: 4, initiative: 5, portrait_path: '/static/img/monsters/dnd5e/sectario_fanatico.jpeg' },
    { id: 1005, name: 'Lobo', hp: 3, max_hp: 13, type: 'monster', ac: 6, initiative: 4, portrait_path: '/static/img/monsters/dnd5e/gato.jpeg' },
    { id: 1006, name: 'Gurthak', hp: 0, max_hp: 22, type: 'monster', ac: 5, initiative: 2, portrait_path: '/static/img/monsters/dnd5e/urcos.jpeg' },
  ];
  let demoCur = 0, demoRound = 1, demoMsgId = 0;

  const meId = () => { const v = store.get('tpMe'); return v ? Number(v) : null; };
  const meChar = () => chars.find(c => c.id === meId()) || null;
  const pct = ch => (ch.max_hp > 0 ? Math.max(0, Math.min(100, (ch.hp / ch.max_hp) * 100)) : 0);
  const barCls = ch => { const p = pct(ch); return p <= 25 ? 'low' : p <= 50 ? 'mid' : ''; };
  const canAct = id => gm || meId() === id;

  async function post(url, body, method) {
    const res = await fetch(url, { method: method || 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
    return res.json();
  }

  /* ---------------- Piezas ---------------- */
  /* La ilustración asignada al personaje o monstruo (portrait_path: imagen o vídeo corto). Sin ilustración, una inicial. */
  function tokenHtml(ch, size) {
    const cls = ['tp-token', 'sz-' + size, ch.type === 'monster' ? 'monster' : '', pct(ch) <= 25 ? 'low' : '', ch.hp <= 0 ? 'dead' : ''].join(' ');
    const src = ch.portrait_path ? String(ch.portrait_path) : '';
    const isVideo = /\.(mp4|webm)(\?|$)/i.test(src);
    const inner = !src ? `<span class="tp-ph">${esc((ch.name || '?').trim().charAt(0).toUpperCase())}</span>`
      : isVideo ? `<video src="${esc(src)}" muted loop autoplay playsinline preload="metadata"></video>`
      : `<img src="${esc(src)}" alt="" loading="lazy" decoding="async">`;
    return `<div class="${cls}" data-tk="${ch.id}">${inner}</div>`;
  }
  function statsHtml(ch, withHp) {
    const ac = ch.ac != null && ch.ac !== '' ? `<span class="tp-chip">CA ${esc(ch.ac)}</span>` : '';
    const ini = `<span class="tp-chip">${esc(CFG.iniLabel)} ${esc(ch.initiative)}</span>`;
    const st = CFG.hasStress ? `<span class="tp-chip">${esc(CFG.stressLabel || 'Estrés')} ${esc(ch.stress ?? 0)}/${esc(ch.max_stress ?? 10)}</span>` : '';
    return (withHp === false ? '' : `<span class="tp-hp">${esc(CFG.hpLabel)} ${ch.hp}/${ch.max_hp}</span>`) + ac + ini + st;
  }
  const onlineDot = ch => (ch.type === 'player' && present.has(ch.id) ? '<span class="tp-on" title="Conectado">●</span>' : '');
  const hpControls = id => `
    <div class="tp-sh-row" data-hp="${id}">
      <button class="dmg" data-d="-10">-10</button><button class="dmg" data-d="-5">-5</button><button class="dmg" data-d="-1">-1</button>
      <button class="heal" data-d="1">+1</button><button class="heal" data-d="5">+5</button><button class="heal" data-d="10">+10</button>
    </div>
    <div class="tp-sh-custom" data-hp="${id}">
      <button class="b-dmg" data-k="dmg">Daño</button>
      <input class="tp-amt" type="number" inputmode="numeric" min="0" placeholder="0">
      <button class="b-heal" data-k="heal">Curar</button>
    </div>`;
  function bindHp(root, id) {
    root.querySelectorAll('[data-d]').forEach(b => b.onclick = () => setHp(id, (chars.find(c => c.id === id) || { hp: 0 }).hp + Number(b.dataset.d)));
    root.querySelectorAll('[data-k]').forEach(b => b.onclick = () => {
      const inp = b.parentNode.querySelector('.tp-amt');
      const n = Math.abs(Number(inp && inp.value) || 0);
      if (!n) return;
      setHp(id, (chars.find(c => c.id === id) || { hp: 0 }).hp + (b.dataset.k === 'dmg' ? -n : n));
      inp.value = '';
    });
  }

  /* ---------------- Pestañas ---------------- */
  function setTab(t) {
    tab = t;
    store.set('tpTab', t);
    ['ficha', 'mesa', 'chat'].forEach(k => { $('tp-view-' + k).hidden = k !== t; });
    document.querySelectorAll('#tp-nav button').forEach(b => b.classList.toggle('on', b.dataset.tab === t));
    $('tp-fab').hidden = t === 'chat';
    if (t === 'chat') { unread = 0; updateBadge(); renderChat(true); }
    if (t === 'ficha') renderFicha(true);
    if (t === 'mesa') renderMesa();
  }
  function updateBadge() {
    const b = $('tp-unread');
    b.textContent = unread > 9 ? '9+' : String(unread);
    b.hidden = unread === 0;
  }

  /* ---------------- Render general ---------------- */
  function render() {
    $('tp-round').textContent = round;
    $('tp-mode').classList.toggle('on', gm);
    document.body.classList.toggle('tp-gm', gm);
    renderStrip();
    if (tab === 'ficha') renderFicha(false);
    else if (tab === 'mesa') renderMesa();
    checkTurn();
    flashChanges();
    if (mode === 'char' && openId != null) refreshSheet();
  }

  function renderStrip() {
    const me = meId();
    $('tp-strip').innerHTML = chars.map(ch => `
      <button type="button" class="tp-st ${ch.isCurrent ? 'cur' : ''} ${ch.id === me ? 'me' : ''} ${ch.hp <= 0 ? 'dead' : ''}" data-id="${ch.id}" title="${esc(ch.name)}">
        ${tokenHtml(ch, 'xs')}<i class="tp-st-bar"><b class="${barCls(ch)}" style="width:${pct(ch)}%"></b></i>
      </button>`).join('');
  }

  function checkTurn() {
    const cur = chars.find(c => c.isCurrent);
    if (!cur) return;
    if (prevCurId !== null && cur.id !== prevCurId && cur.id === meId() && navigator.vibrate) navigator.vibrate([200, 100, 200]);
    prevCurId = cur.id;
  }

  function flashChanges() {
    chars.forEach(ch => {
      const old = prevHp.get(ch.id);
      if (old !== undefined && old !== ch.hp) {
        const cls = ch.hp < old ? 'hit' : 'heal';
        document.querySelectorAll(`[data-card="${ch.id}"], #tp-hero[data-id="${ch.id}"]`).forEach(el => {
          el.classList.add(cls);
          setTimeout(() => el.classList.remove(cls), 800);
        });
      }
      prevHp.set(ch.id, ch.hp);
    });
  }

  /* ---------------- Pestaña Ficha ---------------- */
  function renderFicha(force) {
    const root = $('tp-view-ficha');
    const me = meChar();
    if (!me) { fichaKey = 'pick'; renderPicker(root); return; }
    const key = 'c' + me.id;
    if (fichaKey !== key || force) { buildFicha(root, me); fichaKey = key; }
    else refreshHero(me);
  }

  function renderPicker(root) {
    const players = chars.filter(c => c.type === 'player');
    const list = players.length ? players : chars;
    if (!list.length) { root.innerHTML = '<div class="tp-empty">Todavía no hay personajes en la partida.<br>El máster los añade desde su pantalla.</div>'; return; }
    root.innerHTML = `
      <div class="tp-dice-head">¿Quién eres?</div>
      <div class="tp-sh-ro" style="margin-bottom:10px">Elige tu personaje para ver tu ficha, tirar dados y que el máster sepa que estás conectado.</div>
      <div class="tp-pick">${list.map(c => `<button type="button" class="tp-pick-it" data-pick="${c.id}">${tokenHtml(c, 's')}<span>${esc(c.name)}${onlineDot(c)}</span></button>`).join('')}</div>`;
    root.querySelectorAll('[data-pick]').forEach(b => b.onclick = () => chooseMe(Number(b.dataset.pick)));
  }

  function buildFicha(root, me) {
    const stress = CFG.hasStress ? `
      <div class="tp-stress">${esc(CFG.stressLabel || 'Estrés')}
        <button type="button" id="tp-st-m">−</button><b id="tp-st-v"></b><button type="button" id="tp-st-p">+</button></div>` : '';
    root.innerHTML = `
      <div class="tp-hero" id="tp-hero" data-id="${me.id}">
        <div class="tp-hero-turn" id="tp-hero-turn"></div>
        <div class="tp-hero-top">
          ${tokenHtml(me, 'l')}
          <div class="tp-hero-info">
            <div class="tp-sh-name">${esc(me.name)}</div>
            <div class="tp-hero-sub" id="tp-hero-sub"></div>
            <div class="tp-stats" id="tp-hero-stats"></div>
          </div>
        </div>
        <div class="tp-sh-hp"><small>${esc(CFG.hpLabel)}</small><span id="tp-hero-hp"></span></div>
        <div class="tp-bar"><i id="tp-hero-bar"></i></div>
        ${hpControls(me.id)}
        ${stress}
      </div>
      <div id="tp-sheet-result"></div>
      <button type="button" class="tp-roll-open" id="tp-open-dice">🎲 Tirar dados</button>
      <div id="tp-sum" class="tp-sum"><div class="tp-sum-load">Cargando ficha…</div></div>
      <div class="tp-sh-tools">
        <button type="button" id="tp-change">↺ Cambiar de personaje</button>
      </div>`;
    bindHp(root.querySelector('.tp-hero'), me.id);
    $('tp-open-dice').onclick = openDice;
    $('tp-change').onclick = () => chooseMe(null);
    if (CFG.hasStress) {
      $('tp-st-m').onclick = () => setStress(me.id, (chars.find(c => c.id === me.id).stress || 0) - 1);
      $('tp-st-p').onclick = () => setStress(me.id, (chars.find(c => c.id === me.id).stress || 0) + 1);
    }
    refreshHero(me);
    loadSummary(me.id, 'tp-sum');
  }

  function refreshHero(me) {
    const ch = chars.find(c => c.id === me.id) || me;
    if (!$('tp-hero-hp')) return;
    $('tp-hero-hp').textContent = `${ch.hp} / ${ch.max_hp}`;
    const bar = $('tp-hero-bar'); bar.style.width = pct(ch) + '%'; bar.className = barCls(ch);
    $('tp-hero-stats').innerHTML = statsHtml(ch, false);
    $('tp-hero-turn').textContent = ch.isCurrent ? '¡ES TU TURNO!' : '';
    $('tp-hero').classList.toggle('mine-turn', !!ch.isCurrent);
    const tk = $('tp-hero').querySelector('.tp-token');
    if (tk) { tk.classList.toggle('low', pct(ch) <= 25); tk.classList.toggle('dead', ch.hp <= 0); }
    if (CFG.hasStress && $('tp-st-v')) $('tp-st-v').textContent = `${ch.stress ?? 0}/${ch.max_stress ?? 10}`;
  }

  /* ---------------- Pestaña Mesa ---------------- */
  function renderMesa() {
    const root = $('tp-view-mesa');
    const me = meId();
    if (!chars.length) { root.innerHTML = '<div class="tp-empty">No hay combatientes todavía.<br>El máster los añade desde su pantalla.</div>'; return; }
    const ctrl = gm ? `<div class="tp-gmbar"><button type="button" class="tp-btn" id="tp-prev">◀ Anterior</button><button type="button" class="tp-btn tp-primary" id="tp-next">Siguiente ▶</button></div>` : '';
    root.innerHTML = ctrl + `<div class="tp-list">${chars.map(ch => `
      <div class="tp-card ${ch.isCurrent ? 'cur' : ''} ${ch.hp <= 0 ? 'dead' : ''} ${ch.id === me ? 'me' : ''}" data-card="${ch.id}">
        ${tokenHtml(ch, 's')}
        <div class="tp-info">
          <div class="tp-name">${esc(ch.name)}${onlineDot(ch)}${ch.id === me ? '<span class="tp-badge">YO</span>' : ''}</div>
          <div class="tp-bar"><i class="${barCls(ch)}" style="width:${pct(ch)}%"></i></div>
          <div class="tp-stats">${statsHtml(ch)}</div>
        </div>
        <span class="tp-order">${ch.order}</span>
      </div>`).join('')}</div>`;
    if (gm) { $('tp-prev').onclick = () => turn('prev'); $('tp-next').onclick = () => turn('next'); }
    root.querySelectorAll('[data-card]').forEach(el => el.onclick = () => openSheet(Number(el.dataset.card)));
  }

  /* ---------------- Hoja inferior ---------------- */
  function showSheet(html, newMode) { mode = newMode; $('tp-sheet-card').innerHTML = html; $('tp-sheet').hidden = false; }
  function closeSheet() { mode = null; openId = null; $('tp-sheet').hidden = true; }

  function openSheet(id) {
    const ch = chars.find(c => c.id === id);
    if (!ch) return;
    openId = id;
    const own = meId() === id;
    showSheet(`
      <div class="tp-sh-top">
        ${tokenHtml(ch, 'l')}
        <div style="min-width:0;flex:1">
          <div class="tp-sh-name">${esc(ch.name)}</div>
          <div class="tp-stats" id="tp-sh-stats"></div>
        </div>
      </div>
      <div class="tp-sh-hp"><small>${esc(CFG.hpLabel)}</small><span id="tp-sh-hp"></span></div>
      <div class="tp-bar"><i id="tp-sh-bar"></i></div>
      ${canAct(id) ? hpControls(id) : ''}
      <div id="tp-sheet-result2" class="tp-sheet-result"></div>
      <div id="tp-sum2" class="tp-sum"><div class="tp-sum-load">Cargando ficha…</div></div>
      <div class="tp-sh-tools">
        ${own ? '' : '<button type="button" id="tp-me">☆ Es mi personaje</button>'}
      </div>
      <button class="tp-sh-close" id="tp-sh-close">Cerrar</button>`, 'char');
    refreshSheet();
    loadSummary(id, 'tp-sum2');
    bindHp($('tp-sheet-card'), id);
    if ($('tp-me')) $('tp-me').onclick = () => { closeSheet(); chooseMe(id); };
    $('tp-sh-close').onclick = closeSheet;
  }

  function refreshSheet() {
    const ch = chars.find(c => c.id === openId);
    if (!ch) { closeSheet(); return; }
    $('tp-sh-hp').textContent = `${ch.hp} / ${ch.max_hp}`;
    const bar = $('tp-sh-bar'); bar.style.width = pct(ch) + '%'; bar.className = barCls(ch);
    $('tp-sh-stats').innerHTML = statsHtml(ch, false);
    const tk = $('tp-sheet-card').querySelector('.tp-token');
    if (tk) { tk.classList.toggle('low', pct(ch) <= 25); tk.classList.toggle('dead', ch.hp <= 0); }
  }

  /* ---------------- Resumen de ficha (según el sistema) ---------------- */
  const DEMO_SHEET = {
    title: 'Ficha de ejemplo', sections: [
      { title: 'Personaje', items: [{ label: 'Clase', value: 'Ladrón' }, { label: 'Nivel', value: '3' }, { label: 'Raza', value: 'Humano' }] },
      { title: 'Combate', items: [{ label: 'CA', value: '6' }, { label: 'THAC0', value: '19', roll: '1d20', title: 'Tirada de ataque (THAC0)' }] },
      { title: 'Salvaciones (d20 ≥ valor)', items: [
        { label: 'Varitas', value: '14', roll: '1d20', target: { op: '>=', value: 14 }, title: 'Salvación: Varitas' },
        { label: 'Aliento', value: '16', roll: '1d20', target: { op: '>=', value: 16 }, title: 'Salvación: Aliento' }] },
      { title: 'Armas (pulsa para tirar el daño)', items: [{ label: 'Daga', value: '1d4/1d3', roll: '1d4', title: 'Daño: Daga' }, { label: 'Espada corta', value: '1d6', roll: '1d6', title: 'Daño: Espada corta' }] },
    ],
  };

  async function loadSummary(id, boxId) {
    const cached = sheetCache.get(id);
    if (cached && Date.now() - cached.t < 60000) { renderSummary(cached.sheet, id, boxId); return; }
    if (demo) {
      const s = chars.find(c => c.id === id)?.type === 'player' ? DEMO_SHEET : null;
      sheetCache.set(id, { t: Date.now(), sheet: s }); renderSummary(s, id, boxId); return;
    }
    try {
      const data = await (await fetch(`/api/table/sheet/${id}`, { cache: 'no-store' })).json();
      sheetCache.set(id, { t: Date.now(), sheet: data.sheet });
      renderSummary(data.sheet, id, boxId);
    } catch (e) { const b = $(boxId); if (b) b.innerHTML = '<div class="tp-sum-load">No se pudo cargar la ficha.</div>'; }
  }

  function renderSummary(sheet, id, boxId) {
    const box = $(boxId);
    if (!box) return;
    if (!sheet || !sheet.sections || !sheet.sections.length) {
      box.innerHTML = '<div class="tp-sum-load">Este personaje no tiene ficha vinculada.</div>';
      return;
    }
    const sub = $('tp-hero-sub');
    if (sub && boxId === 'tp-sum') {
      const p = (sheet.sections.find(s => s.title === 'Personaje') || { items: [] }).items;
      const get = l => (p.find(i => i.label === l) || {}).value;
      sub.textContent = [get('Clase'), get('Nivel') ? 'nivel ' + get('Nivel') : '', get('Raza')].filter(Boolean).join(' · ');
    }
    const allowed = canAct(id);
    const resultBox = boxId === 'tp-sum' ? 'tp-sheet-result' : 'tp-sheet-result2';
    box.innerHTML = sheet.sections.map(sec => `
      <div class="tp-sum-sec">
        <div class="tp-sum-title">${esc(sec.title)}</div>
        <div class="tp-sum-grid">${sec.items.map(it => {
          const rollable = it.roll && allowed;
          const attrs = rollable ? ` data-roll="${esc(it.roll)}" data-label="${esc(it.title || it.label)}" data-target="${it.target ? esc(JSON.stringify(it.target)) : ''}"` : '';
          const tag = rollable ? 'button' : 'div';
          return `<${tag} class="tp-it ${it.roll ? 'rl' : ''} ${it.roll && !allowed ? 'ro' : ''}"${attrs}><span>${esc(it.label)}</span><b>${esc(it.value || '—')}</b></${tag}>`;
        }).join('')}</div>
      </div>`).join('') + (allowed ? '' : '<div class="tp-sh-ro">Solo el dueño del personaje (o el máster) puede tirar desde la ficha.</div>');
    box.querySelectorAll('button[data-roll]').forEach(b => b.onclick = () => {
      let target = null;
      try { target = b.dataset.target ? JSON.parse(b.dataset.target) : null; } catch (e) { target = null; }
      doRoll(b.dataset.roll, b.dataset.label, target, id, resultBox);
    });
  }

  /* ---------------- Dados ---------------- */
  const PRESETS = {
    adnd2e: [['Iniciativa', { 10: 1 }, 0, 'Iniciativa'], ['Ataque', { 20: 1 }, 0, 'Ataque'], ['Salvación', { 20: 1 }, 0, 'Salvación']],
    dnd5e: [['Iniciativa', { 20: 1 }, 0, 'Iniciativa'], ['Ataque', { 20: 1 }, 0, 'Ataque']],
    mothership: [['Prueba %', { 100: 1 }, 0, 'Prueba'], ['Pánico', { 20: 1 }, 0, 'Pánico'], ['Estrés', { 10: 1 }, 0, 'Estrés']],
  };
  ['darksun', 'greyhawk', 'forgotten_realms', 'ravenloft_adnd'].forEach(k => { PRESETS[k] = PRESETS.adnd2e; });
  const SIDES = [4, 6, 8, 10, 12, 20, 100];

  function buildExpr() {
    const entries = Object.entries(dice.pool).filter(([, n]) => n > 0).sort((a, b) => a[0] - b[0]);
    if (!entries.length) return '';
    let parts;
    if (dice.adv !== 'n' && entries.length === 1 && entries[0][0] === '20' && entries[0][1] === 1) parts = [dice.adv === 'a' ? '2d20kh1' : '2d20kl1'];
    else parts = entries.map(([s, n]) => `${n}d${s}`);
    let e = parts.join('+');
    if (dice.mod) e += (dice.mod > 0 ? '+' : '-') + Math.abs(dice.mod);
    return e;
  }

  function localRoll(expr, who, label, target) {          // solo para ?demo=1: igual que el servidor pero sin tocar nada
    const terms = []; let total = 0, mod = 0;
    const src = expr.replace(/\s/g, '');
    const re = /([+-]?)(?:(\d*)d(\d+)(?:(kh|kl)(\d+))?|(\d+))/g; let m;
    while ((m = re.exec(src))) {
      const sg = m[1] === '-' ? -1 : 1;
      if (m[6] !== undefined) { terms.push({ kind: 'mod', value: sg * Number(m[6]) }); total += sg * Number(m[6]); mod += sg * Number(m[6]); continue; }
      const n = Number(m[2] || 1), s = Number(m[3]);
      const rolls = Array.from({ length: n }, () => 1 + Math.floor(Math.random() * s));
      let kept = rolls.map((_, i) => i);
      if (m[4]) { const k = Number(m[5]); kept = kept.sort((a, b) => (m[4] === 'kh' ? rolls[b] - rolls[a] : rolls[a] - rolls[b])).slice(0, k).sort((a, b) => a - b); }
      const sub = sg * kept.reduce((a, i) => a + rolls[i], 0);
      terms.push({ kind: 'dice', count: n, sides: s, rolls, kept, sign: sg, subtotal: sub }); total += sub;
    }
    const text = terms.map((t, i) => t.kind === 'mod' ? (t.value >= 0 ? '+' : '−') + Math.abs(t.value)
      : (t.sign < 0 ? '−' : i ? '+' : '') + '[' + t.rolls.map((r, ix) => (t.kept.includes(ix) ? r : `(${r})`)).join(', ') + ']').join(' ');
    const dd = terms.filter(t => t.kind === 'dice');
    let crit = null;
    if (dd.length === 1 && dd[0].sides === 20 && dd[0].kept.length === 1) { const v = dd[0].rolls[dd[0].kept[0]]; crit = v === 20 ? 'max' : v === 1 ? 'min' : null; }
    let outcome = null;
    if (target) outcome = (target.op === '>=' ? total >= target.value : total <= target.value) ? 'success' : 'failure';
    return { id: ++demoMsgId, kind: 'roll', who, label, expr, terms, mod, text, total, crit, outcome, target, client: clientId };
  }

  function openDice() {
    const meCh = meChar();
    if (!gm && !meCh && !demo) { setTab('ficha'); showToastText('Elige primero tu personaje para tirar dados.'); return; }
    if (!dice.who) dice.who = meCh ? String(meCh.id) : '';
    const sys = PRESETS[CFG.systemId] || [];
    const who = gm
      ? `<label class="tp-lbl">Tirar como
           <select id="tp-who"><option value="">Máster</option>${chars.map(c => `<option value="${c.id}" ${String(c.id) === dice.who ? 'selected' : ''}>${esc(c.name)}</option>`).join('')}</select></label>`
      : `<div class="tp-lbl">Tirando como <b>${esc(meCh ? meCh.name : 'Jugador')}</b></div>`;
    showSheet(`
      <div class="tp-dice-head">🎲 Tirar dados</div>
      ${who}
      <div class="tp-pool" id="tp-pool">${SIDES.map(s => `<div class="tp-pd">
        <button type="button" class="tp-pd-add" data-s="${s}">d${s}<i id="tp-n${s}"></i></button>
        <button type="button" class="tp-pd-sub" id="tp-sub${s}" data-s="${s}" aria-label="Quitar un d${s}">−</button></div>`).join('')}</div>
      <div class="tp-pool-help">Toca el dado para añadirlo y − para quitarlo · <button type="button" class="tp-clear" id="tp-clear">Limpiar todo</button></div>
      ${sys.length ? `<div class="tp-presets">${sys.map((p, i) => `<button type="button" data-p="${i}">${esc(p[0])}</button>`).join('')}</div>` : ''}
      <div class="tp-mod"><button type="button" id="tp-m-">−</button><span id="tp-modv"></span><button type="button" id="tp-m+">+</button><span class="tp-modl">modificador</span></div>
      <div class="tp-adv" id="tp-adv"><button data-a="n">Normal</button><button data-a="a">Ventaja</button><button data-a="d">Desventaja</button></div>
      <input id="tp-label" class="tp-label" type="text" placeholder="¿Qué tiras? (Ataque, salvación…)" maxlength="40" value="${esc(dice.label)}">
      <div class="tp-expr" id="tp-expr"></div>
      <button type="button" class="tp-roll-btn" id="tp-roll">TIRAR</button>
      <div id="tp-result" class="tp-result"></div>
      <button class="tp-sh-close" id="tp-sh-close">Cerrar</button>`, 'dice');

    const sync = () => {
      SIDES.forEach(s => {
        const n = dice.pool[s] || 0; const el = $('tp-n' + s);
        el.textContent = n ? '×' + n : ''; el.parentNode.classList.toggle('on', n > 0);
        const sub = $('tp-sub' + s); sub.disabled = n === 0;
      });
      $('tp-modv').textContent = signed(dice.mod);
      $('tp-adv').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.a === dice.adv));
      const e = buildExpr(); $('tp-expr').textContent = e || 'Elige algún dado';
      $('tp-roll').disabled = !e;
    };
    $('tp-pool').querySelectorAll('.tp-pd-add').forEach(b => { b.onclick = () => { const k = b.dataset.s; dice.pool[k] = Math.min(20, (dice.pool[k] || 0) + 1); sync(); }; });
    $('tp-pool').querySelectorAll('.tp-pd-sub').forEach(b => { b.onclick = () => { const k = b.dataset.s; dice.pool[k] = Math.max(0, (dice.pool[k] || 0) - 1); sync(); }; });
    $('tp-clear').onclick = () => { dice.pool = {}; dice.mod = 0; dice.adv = 'n'; sync(); };
    $('tp-sheet-card').querySelectorAll('[data-p]').forEach(b => b.onclick = () => {
      const p = sys[Number(b.dataset.p)]; dice.pool = { ...p[1] }; dice.mod = p[2]; dice.adv = 'n'; dice.label = p[3]; $('tp-label').value = p[3]; sync();
    });
    $('tp-m-').onclick = () => { dice.mod = Math.max(-20, dice.mod - 1); sync(); };
    $('tp-m+').onclick = () => { dice.mod = Math.min(20, dice.mod + 1); sync(); };
    $('tp-adv').querySelectorAll('button').forEach(b => b.onclick = () => { dice.adv = b.dataset.a; sync(); });
    $('tp-label').oninput = e => { dice.label = e.target.value; };
    if ($('tp-who')) $('tp-who').onchange = e => { dice.who = e.target.value; };
    $('tp-roll').onclick = () => {
      const e = buildExpr(); if (!e) return;
      doRoll(e, dice.label, null, dice.who ? Number(dice.who) : (gm ? null : meId()), 'tp-result');
    };
    $('tp-sh-close').onclick = closeSheet;
    sync();
  }

  async function doRoll(expr, label, target, charId, boxId) {
    let roll = null;
    const ch = chars.find(c => c.id === charId);
    const box = () => $(boxId);
    try {
      if (demo) roll = localRoll(expr, ch ? ch.name : 'Máster', label, target);
      else {
        const data = await post('/api/table/roll', { expr, label, target, char_id: charId, client_id: clientId });
        if (!data.success) { if (box()) box().innerHTML = `<div class="tp-sum-load">${esc(data.error || 'No se pudo tirar')}</div>`; return; }
        roll = data.roll;
      }
    } catch (e) { if (box()) box().innerHTML = '<div class="tp-sum-load">Sin conexión con el servidor.</div>'; return; }
    addMessages([roll], false);
    if (box()) window.DiceAnim.show(box(), roll, { size: 'm' });
    if (navigator.vibrate) navigator.vibrate(30);
  }

  /* ---------------- Chat (tiradas y mensajes) ---------------- */
  function msgHtml(m) {
    const mine = m.client === clientId;
    if (m.kind === 'msg') return `<div class="tp-msg ${mine ? 'mine' : ''}"><div class="tp-msg-h">${esc(m.who)}</div><div class="tp-msg-b">${esc(m.text)}</div></div>`;
    const out = m.crit === 'max' ? '<span class="tp-out crit">¡CRÍTICO!</span>' : m.crit === 'min' ? '<span class="tp-out fail">¡PIFIA!</span>'
      : m.outcome === 'success' ? '<span class="tp-out ok">ÉXITO</span>' : m.outcome === 'failure' ? '<span class="tp-out fail">FALLO</span>' : '';
    return `<div class="tp-msg roll ${mine ? 'mine' : ''} ${m.crit === 'max' ? 'crit' : m.crit === 'min' ? 'fumble' : ''}">
      <div class="tp-msg-h">${esc(m.who)}${m.label ? ' · ' + esc(m.label) : ''}</div>
      <div class="tp-msg-dice">${window.DiceAnim.mini(m)}<b class="tp-msg-t">${m.total}</b>${out}</div>
      <div class="tp-msg-x">${esc(m.expr)} → ${esc(m.text)}</div></div>`;
  }

  function renderChat(scroll) {
    const root = $('tp-view-chat');
    if (!root.dataset.built) {
      root.dataset.built = '1';
      root.innerHTML = `<div class="tp-chat-list" id="tp-chat-list"></div>
        <form class="tp-chat-form" id="tp-chat-form" autocomplete="off">
          <input id="tp-chat-in" type="text" maxlength="300" placeholder="Escribe un mensaje…">
          <button type="submit" class="tp-chat-send">Enviar</button>
        </form>`;
      $('tp-chat-form').onsubmit = e => { e.preventDefault(); sendChat(); };
    }
    const list = $('tp-chat-list');
    if (!list) return;
    const atBottom = scroll || list.scrollHeight - list.scrollTop - list.clientHeight < 80;
    list.innerHTML = messages.length ? messages.map(msgHtml).join('') : '<div class="tp-empty">Aquí salen las tiradas y los mensajes de la mesa.</div>';
    if (atBottom) list.scrollTop = list.scrollHeight;
  }

  async function sendChat() {
    const inp = $('tp-chat-in');
    const text = (inp.value || '').trim();
    if (!text) return;
    inp.value = '';
    const ch = meChar();
    if (demo) { addMessages([{ id: ++demoMsgId, kind: 'msg', who: ch ? ch.name : 'Máster', text, client: clientId }], false); return; }
    try {
      const data = await post('/api/table/chat', { text, char_id: ch ? ch.id : null, who: gm ? 'Máster' : '', client_id: clientId });
      if (data.success) addMessages([data.roll], false);
    } catch (e) { showToastText('Sin conexión con el servidor.'); }
  }

  function addMessages(items, announce) {
    let fresh = 0;
    items.forEach(r => {
      if (messages.some(f => f.id === r.id)) return;
      messages.push(r); fresh++;
      if (announce && r.client !== clientId) {
        if (tab !== 'chat') { unread++; showToast(r); }
      }
    });
    if (!fresh) return;
    messages.sort((a, b) => a.id - b.id);
    messages = messages.slice(-100);
    lastMsgId = Math.max(lastMsgId || 0, ...items.map(r => r.id));
    updateBadge();
    if (tab === 'chat') renderChat(false);
  }

  function showToastText(txt) {
    const t = $('tp-toast');
    t.textContent = txt; t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { t.hidden = true; }, 3500);
  }
  function showToast(r) {
    const t = $('tp-toast');
    t.innerHTML = r.kind === 'msg'
      ? `💬 <b>${esc(r.who)}</b>: ${esc(r.text)}`
      : `🎲 <b>${esc(r.who)}</b> ${r.label ? '· ' + esc(r.label) + ' ' : ''}→ <b class="tp-toast-n">${r.total}</b> ${r.crit === 'max' ? '¡CRÍTICO!' : r.crit === 'min' ? '¡PIFIA!' : r.outcome === 'success' ? '✓' : r.outcome === 'failure' ? '✗' : ''}`;
    t.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { t.hidden = true; }, 5000);
  }

  /* ---------------- Jugador activo ---------------- */
  function chooseMe(id) {
    if (id == null) store.del('tpMe'); else store.set('tpMe', String(id));
    prevCurId = null; dice.who = ''; fichaKey = '';
    beat();
    setTab('ficha');
    render();
  }
  async function beat() {
    if (demo) return;
    try { await post('/api/table/presence', { client_id: clientId, char_id: meId(), role: gm ? 'gm' : 'player' }); } catch (e) { /* el siguiente latido lo recupera */ }
  }
  async function loadPresence() {
    if (demo) { present = new Set([1001, 1002]); return; }
    try {
      const d = await (await fetch('/api/table/presence', { cache: 'no-store' })).json();
      const next = new Set((d.present || []).filter(p => p.char_id != null).map(p => p.char_id));
      const changed = next.size !== present.size || [...next].some(x => !present.has(x));
      present = next;
      if (changed) render();
    } catch (e) { /* idem */ }
  }

  /* ---------------- Lo que proyecta el máster (imagen, vídeo, YouTube, ficha) ---------------- */
  function hideMedia() { $('tp-media').hidden = true; $('tp-media-body').innerHTML = ''; }
  function showMedia(kind, data) {
    const body = $('tp-media-body');
    let hint = '';
    if (kind === 'image') {
      body.innerHTML = `<img src="${esc(data.url)}" alt="Imagen del máster">`;
      const img = body.querySelector('img');
      if (img) img.onclick = () => img.classList.toggle('zoom');
      hint = 'Toca la imagen para ampliarla';
    } else if (kind === 'video') {
      body.innerHTML = `<video src="${esc(data.url)}" controls autoplay muted playsinline></video>`;
      hint = 'Si no oyes nada, activa el sonido en el reproductor';
    } else if (kind === 'youtube') {
      body.innerHTML = `<iframe src="https://www.youtube.com/embed/${encodeURIComponent(data.video_id)}?autoplay=1&playsinline=1&rel=0" allow="autoplay; encrypted-media; fullscreen" allowfullscreen></iframe>`;
    } else if (kind === 'card') {
      body.innerHTML = `<div class="tp-media-card">${data.html}</div>`;
    }
    body.innerHTML += hint ? `<div class="tp-media-hint">${hint}</div>` : '';
    $('tp-media').hidden = false;
    if (navigator.vibrate) navigator.vibrate(60);
  }
  function applyScreenCommand(cmd) {
    const t = cmd && cmd.type, d = (cmd && cmd.data) || {};
    if (t === 'image' && d.url) showMedia('image', d);
    else if (t === 'video' && d.url) showMedia('video', d);
    else if (t === 'youtube' && d.video_id) showMedia('youtube', d);
    else if (t === 'info_card' && d.html) showMedia('card', d);
    else if (t === 'clear' || t === 'blackout') hideMedia();
    /* «initiative» y demás no cierran lo que se esté viendo: cambian en cada golpe de vida y taparían la imagen enseguida. */
  }
  async function pollScreen() {
    if (demo) return;
    try {
      const cmd = await (await fetch('/api/screen/command', { cache: 'no-store' })).json();
      if (cmd.timestamp && cmd.timestamp === lastCmdTs) return;
      lastCmdTs = cmd.timestamp || null;
      applyScreenCommand(cmd);
    } catch (e) { /* se reintenta en el siguiente ciclo */ }
  }

  /* ---------------- Acciones ---------------- */
  async function setHp(id, hp) {
    const ch = chars.find(c => c.id === id);
    if (!ch) return;
    hp = Math.max(-99, Math.min(ch.max_hp, Math.round(hp)));
    ch.hp = hp;
    if (demo) { const d = demoChars.find(c => c.id === id); if (d) d.hp = hp; render(); return; }
    render();
    try { await fetch(`/api/characters/${id}/hp`, { method: 'PUT', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ hp }) }); }
    catch (e) { setOnline(false); }
  }
  async function setStress(id, v) {
    const ch = chars.find(c => c.id === id);
    if (!ch) return;
    v = Math.max(0, Math.min(ch.max_stress ?? 10, Math.round(v)));
    ch.stress = v;
    if (demo) { render(); return; }
    render();
    try { await post(`/api/characters/${id}/stress`, { stress: v }, 'PUT'); } catch (e) { setOnline(false); }
  }
  async function turn(dir) {
    if (demo) {
      const n = demoChars.length;
      if (dir === 'next') { demoCur = (demoCur + 1) % n; if (demoCur === 0) demoRound++; }
      else { demoCur = (demoCur - 1 + n) % n; if (demoCur === n - 1 && demoRound > 1) demoRound--; }
      await load(); return;
    }
    try { await fetch(`/api/game/${dir}-turn`, { method: 'POST' }); await load(); } catch (e) { setOnline(false); }
  }

  /* ---------------- Datos ---------------- */
  function setOnline(v) { $('tp-dot').classList.toggle('off', !v); }
  async function load() {
    if (demo) {
      chars = demoChars.map((c, i) => ({ ...c, order: i + 1, isCurrent: i === demoCur }));
      round = demoRound; setOnline(true); render(); return;
    }
    try {
      const data = await (await fetch('/api/characters', { cache: 'no-store' })).json();
      chars = data.characters || [];
      round = data.round_number || 1;
      setOnline(true);
      render();
    } catch (e) { setOnline(false); }
  }
  async function pollMessages() {
    if (demo) return;
    try {
      const url = lastMsgId == null ? '/api/table/rolls?limit=40' : `/api/table/rolls?since=${lastMsgId}`;
      const d = await (await fetch(url, { cache: 'no-store' })).json();
      if (d.rolls && d.rolls.length) addMessages(d.rolls.slice().sort((a, b) => a.id - b.id), lastMsgId != null);
      else if (lastMsgId == null) lastMsgId = d.last_id || 0;
    } catch (e) { /* idem */ }
  }
  async function poll() {
    tick++;
    if (demo) return;
    try {
      const sig = JSON.stringify(await (await fetch('/api/game/poll', { cache: 'no-store' })).json());
      setOnline(true);
      if (sig !== lastSig) { lastSig = sig; await load(); }
    } catch (e) { setOnline(false); }
    pollMessages();
    pollScreen();
    if (tick % 3 === 0) loadPresence();
    if (tick % 5 === 0) beat();
  }

  /* ---------------- Arranque ---------------- */
  $('tp-mode').onclick = () => {
    gm = !gm; if (gm) store.set('tpGM', '1'); else store.del('tpGM');
    closeSheet(); beat(); setTab('ficha'); render();
  };
  $('tp-nav').onclick = e => { const b = e.target.closest('[data-tab]'); if (b) setTab(b.dataset.tab); };
  $('tp-strip').onclick = e => { const b = e.target.closest('[data-id]'); if (b) openSheet(Number(b.dataset.id)); };
  $('tp-fab').onclick = openDice;
  $('tp-media-x').onclick = hideMedia;
  $('tp-sheet-back').onclick = closeSheet;
  document.addEventListener('keydown', e => { if (e.key === 'Escape') { if (!$('tp-media').hidden) hideMedia(); else closeSheet(); } });
  document.addEventListener('visibilitychange', () => { if (!document.hidden) { poll(); beat(); } });

  setTab(meId() || store.get('tpSkip') ? tab : 'ficha');
  load().then(() => { pollMessages(); pollScreen(); loadPresence(); beat(); });
  if (demo) addMessages([localRoll('1d20+2', 'Thorin Yunquebrasa', 'Ataque', null), { id: ++demoMsgId, kind: 'msg', who: 'Ysolde', text: '¡Cuidado con el lobo!', client: 'otro' }], false);
  setInterval(poll, 2000);
  setInterval(load, 20000);
})();
