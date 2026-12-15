/* Animación de dados compartida: la usan la ficha del móvil y la pantalla de jugadores.
 *   DiceAnim.show(contenedor, tirada, {size: 's'|'m'|'l', onDone})  → anima los dados, enseña el modificador y el total. Devuelve una promesa.
 *   DiceAnim.mini(tirada)                                           → HTML con los dados pequeños y quietos (para el chat).
 * «tirada» es lo que devuelve POST /api/table/roll: {terms:[{kind:'dice', sides, rolls, kept, sign}|{kind:'mod', value}], total, crit, outcome, who, label, expr, text}.
 * Lleva su propio estilo (prefijo da-) para que funcione igual en cualquier tema.
 */
(function (root) {
  const SHAPE = { 4: 'tri', 6: 'sq', 8: 'dia', 10: 'kite', 12: 'pent', 20: 'hex' };
  const MAX_DICE = 14;
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  const css = `
  .da-stage{--d:56px;display:flex;flex-direction:column;align-items:center;gap:8px;text-align:center;width:100%}
  .da-stage.s{--d:40px}.da-stage.l{--d:92px}
  .da-who{font-size:1.05em;opacity:.85}
  .da-dice{display:flex;flex-wrap:wrap;justify-content:center;gap:calc(var(--d)*.16);min-height:var(--d);perspective:600px}
  .da-die{width:var(--d);height:var(--d);filter:drop-shadow(0 5px 6px rgba(0,0,0,.55))}
  .da-face{width:100%;height:100%;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#f6e7b6,#c4973a 60%,#8f6a22);color:#24160a;font-family:'Press Start 2P',ui-monospace,monospace;font-size:calc(var(--d)*.3);font-weight:bold}
  .da-face b{font-weight:inherit;text-shadow:0 1px 0 rgba(255,255,255,.35)}
  .da-tri{clip-path:polygon(50% 2%,100% 96%,0 96%);padding-top:22%}
  .da-sq{border-radius:18%}
  .da-dia{clip-path:polygon(50% 0,100% 50%,50% 100%,0 50%)}
  .da-kite{clip-path:polygon(50% 0,100% 38%,50% 100%,0 38%);padding-top:6%}
  .da-pent{clip-path:polygon(50% 0,100% 38%,82% 100%,18% 100%,0 38%);padding-top:6%}
  .da-hex{clip-path:polygon(25% 5%,75% 5%,100% 50%,75% 95%,25% 95%,0 50%)}
  .da-circ{border-radius:50%}
  .da-die.neg .da-face{background:linear-gradient(145deg,#f1b4a8,#c4503f 60%,#8a2a1c)}
  .da-die.rolling{animation:da-tumble .55s linear infinite;animation-delay:calc(var(--i)*-90ms)}
  .da-die.landed{animation:da-land .45s ease-out}
  .da-die.drop{opacity:.32;filter:grayscale(.7) drop-shadow(0 2px 3px rgba(0,0,0,.4))}
  .da-die.max .da-face{background:linear-gradient(145deg,#fff3b0,#ffd34d 55%,#d89b1a);box-shadow:0 0 0 2px #fff6}
  .da-die.min .da-face{background:linear-gradient(145deg,#ffb3a6,#e5584a 55%,#a02214);color:#fff}
  .da-mod{font-family:'Press Start 2P',ui-monospace,monospace;font-size:calc(var(--d)*.28);opacity:0;transition:opacity .3s}
  .da-total{font-family:'Press Start 2P',ui-monospace,monospace;font-size:calc(var(--d)*.95);line-height:1.1;opacity:0;transform:scale(.4)}
  .da-total.pop{opacity:1;transform:none;animation:da-pop .5s cubic-bezier(.2,1.6,.4,1)}
  .da-total.crit{color:#ffd34d;text-shadow:0 0 18px #ffd34d}
  .da-total.fum{color:#ff6b5a;text-shadow:0 0 18px #ff6b5a}
  .da-out{min-height:1.5em}
  .da-badge{display:inline-block;padding:.25em .7em;font-family:'Press Start 2P',ui-monospace,monospace;font-size:calc(var(--d)*.2);border:2px solid #000;border-radius:5px;animation:da-pop .4s}
  .da-badge.ok{background:#6fd072;color:#0d2a0f}.da-badge.no{background:#e5584a;color:#fff}.da-badge.crit{background:#ffd34d;color:#3a2600}
  .da-expr{font-size:.8em;opacity:.7;word-break:break-word;opacity:0;transition:opacity .4s}
  .da-expr.in{opacity:.7}
  .da-more{align-self:center;opacity:.7;font-size:.85em}
  .da-mini{display:inline-flex;flex-wrap:wrap;gap:3px;vertical-align:middle}
  .da-mini .da-die{--d:22px;filter:none}.da-mini .da-face{font-size:9px}
  @keyframes da-tumble{0%{transform:translateY(0) rotate(0) rotateX(0)}25%{transform:translateY(calc(var(--d)*-.5)) rotate(95deg) rotateX(60deg)}50%{transform:translateY(0) rotate(190deg) rotateX(140deg)}75%{transform:translateY(calc(var(--d)*-.3)) rotate(275deg) rotateX(220deg)}100%{transform:translateY(0) rotate(360deg) rotateX(360deg)}}
  @keyframes da-land{0%{transform:translateY(calc(var(--d)*-.45)) scale(1.18)}60%{transform:translateY(0) scale(.94)}100%{transform:none}}
  @keyframes da-pop{0%{transform:scale(.3);opacity:0}100%{transform:none;opacity:1}}
  @media (prefers-reduced-motion:reduce){.da-die.rolling,.da-die.landed,.da-total.pop,.da-badge{animation:none}}
  `;
  function ensureStyle() {
    if (document.getElementById('da-style')) return;
    const st = document.createElement('style');
    st.id = 'da-style';
    st.textContent = css;
    document.head.appendChild(st);
  }

  function diceOf(roll) {
    const out = [];
    (roll.terms || []).forEach(t => {
      if (t.kind !== 'dice') return;
      t.rolls.forEach((v, i) => out.push({ sides: t.sides, value: v, kept: (t.kept || []).includes(i), neg: t.sign < 0 }));
    });
    return out;
  }
  function dieHtml(d, i, extra) {
    const natural = d.sides === 20 && d.kept;
    const cls = ['da-die', d.neg ? 'neg' : '', !d.kept ? 'drop' : '', natural && d.value === 20 ? 'max' : '', natural && d.value === 1 ? 'min' : '', extra || ''].join(' ');
    return `<div class="${cls}" style="--i:${i}"><div class="da-face da-${SHAPE[d.sides] || 'circ'}"><b>${d.value}</b></div></div>`;
  }
  function mini(roll) {
    const dice = diceOf(roll).slice(0, 8);
    return `<div class="da-mini">${dice.map((d, i) => dieHtml(d, i)).join('')}</div>`;
  }

  function badge(r) {
    if (r.crit === 'max') return '<span class="da-badge crit">¡CRÍTICO!</span>';
    if (r.crit === 'min') return `<span class="da-badge no">${r.outcome === 'failure' ? 'FALLO CRÍTICO' : '¡PIFIA!'}</span>`;
    if (r.outcome === 'success') return '<span class="da-badge ok">ÉXITO</span>';
    if (r.outcome === 'failure') return '<span class="da-badge no">FALLO</span>';
    return '';
  }

  function show(box, roll, opts) {
    opts = opts || {};
    ensureStyle();
    (box._daTimers || []).forEach(clearTimeout);
    (box._daTimers || []).forEach(clearInterval);
    const timers = box._daTimers = [];
    const later = (fn, ms) => { const t = setTimeout(fn, ms); timers.push(t); return t; };

    const all = diceOf(roll);
    const dice = all.slice(0, MAX_DICE);
    const hidden = all.length - dice.length;
    const mod = roll.mod || 0;
    const head = `${esc(roll.who || '')}${roll.label ? ' · ' + esc(roll.label) : ''}`;
    box.innerHTML = `<div class="da-stage ${opts.size || 'm'}">
      ${head ? `<div class="da-who">${head}</div>` : ''}
      <div class="da-dice">${dice.map((d, i) => dieHtml({ ...d, value: '?' }, i, 'rolling')).join('')}</div>
      ${hidden > 0 ? `<div class="da-more">y ${hidden} dados más</div>` : ''}
      <div class="da-mod">${mod ? (mod > 0 ? '+' : '−') + Math.abs(mod) : ''}</div>
      <div class="da-total ${roll.crit === 'max' ? 'crit' : roll.crit === 'min' ? 'fum' : ''}">${roll.total}</div>
      <div class="da-out"></div>
      <div class="da-expr">${esc(roll.expr || '')} → ${esc(roll.text || '')}</div>
    </div>`;
    const els = Array.from(box.querySelectorAll('.da-die'));
    return new Promise(resolve => {
      // los números cambian rápido mientras ruedan y se paran uno a uno
      els.forEach((el, i) => {
        const d = dice[i], num = el.querySelector('b');
        const iv = setInterval(() => { num.textContent = 1 + Math.floor(Math.random() * d.sides); }, 70);
        timers.push(iv);
        later(() => {
          clearInterval(iv);
          num.textContent = d.value;
          el.classList.remove('rolling');
          el.classList.add('landed');
          if (d.sides === 20 && d.kept && d.value === 20) el.classList.add('max');      // 20 natural: dorado
          if (d.sides === 20 && d.kept && d.value === 1) el.classList.add('min');       // 1 natural: rojo
        }, 650 + i * 170);
      });
      const end = 650 + Math.max(0, els.length - 1) * 170 + 350;
      later(() => {
        const m = box.querySelector('.da-mod'); if (m) m.style.opacity = 1;
        const t = box.querySelector('.da-total'); if (t) t.classList.add('pop');
        const o = box.querySelector('.da-out'); if (o) o.innerHTML = badge(roll);
        const x = box.querySelector('.da-expr'); if (x) x.classList.add('in');
        if (opts.onDone) opts.onDone();
        resolve();
      }, end);
    });
  }

  const api = { show, mini, diceOf };
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.DiceAnim = api;
})(typeof window !== 'undefined' ? window : globalThis);
