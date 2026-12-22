// Se ejecuta en Google Maps (ficha del local abierta). Abre Reseñas, ordena por más recientes,
// carga hasta que aparece una reseña más vieja que el límite y devuelve un JSON compacto:
// [id, autor, estrellas, fechaRelativa, texto, respondida]
(async (LIMITE) => {
  const espera = ms => new Promise(r => setTimeout(r, ms));
  const tab = [...document.querySelectorAll('[role=tab]')].find(b => /Reseñas|Reviews/.test(b.textContent));
  if (tab) { tab.click(); await espera(2500); }
  const orden = document.querySelector('button[aria-label="Ordenar reseñas"]');
  if (orden) {
    orden.click(); await espera(1200);
    const rec = [...document.querySelectorAll('[role=menuitemradio]')].find(e => /recientes/i.test(e.textContent));
    if (rec) { rec.click(); await espera(3000); }
  }
  const sel = 'div[data-review-id].jftiEf';
  // meses aproximados de una fecha relativa
  const meses = t => { t = t.toLowerCase();
    if (/año/.test(t)) return 12 * (parseInt(t) || 1);
    if (/mes/.test(t)) return parseInt(t) || 1;
    if (/semana/.test(t)) return (parseInt(t) || 1) / 4.3;
    return 0; };
  let sc = document.querySelector(sel);
  while (sc && !(sc.scrollHeight > sc.clientHeight + 50 && getComputedStyle(sc).overflowY !== 'visible')) sc = sc.parentElement;
  let prev = -1, quieto = 0;
  for (let i = 0; i < 400 && quieto < 4; i++) {
    const els = document.querySelectorAll(sel);
    const ult = els[els.length - 1];
    const f = ult && (ult.querySelector('.rsqaWe') || {}).textContent || '';
    if (meses(f) > LIMITE) break;
    sc.scrollTop = sc.scrollHeight; await espera(1100);
    const n = document.querySelectorAll(sel).length;
    if (n === prev) quieto++; else { quieto = 0; prev = n; }
  }
  document.querySelectorAll('button.w8nwRe').forEach(b => b.click()); await espera(800);
  const out = [...document.querySelectorAll(sel)].map(e => {
    const f = ((e.querySelector('.rsqaWe') || {}).textContent || '').replace(/^Hace /i, '');
    return [e.getAttribute('data-review-id').slice(-24), e.getAttribute('aria-label'),
      parseInt((e.querySelector('.kvMYJc') || { getAttribute: () => '0' }).getAttribute('aria-label')), f,
      (([...e.querySelectorAll('.wiI7pd')].find(x => !x.closest('.CDe7pd')) || {}).textContent || '').trim().slice(0, 500), e.querySelector('.CDe7pd') ? 1 : 0];
  }).filter(r => meses(r[3]) <= LIMITE);
  return JSON.stringify(out);
})
