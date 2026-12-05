/* BalikUP — small UX helpers. No dependencies. */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // Flash messages: close button, success ones fade out on their own
  $$('.flash').forEach(f => {
    const kill = () => { f.classList.add('gone'); setTimeout(() => f.remove(), 350); };
    $('.flash-x', f)?.addEventListener('click', kill);
    if (!f.classList.contains('warn')) setTimeout(kill, 7000);
  });

  // Press "/" anywhere to jump to the search box
  addEventListener('keydown', e => {
    if (e.key !== '/' || /input|textarea|select/i.test(document.activeElement.tagName)) return;
    const q = $('input[name="q"]');
    if (q) { e.preventDefault(); q.focus(); q.select(); }
  });

  // Filters apply as soon as you change them
  $$('form[data-autosubmit]').forEach(form => {
    $$('select, input[type="date"]', form).forEach(el =>
      el.addEventListener('change', () => form.requestSubmit()));
  });

  // Date fields start at "now" and can't be in the future
  const pad = n => String(n).padStart(2, '0');
  const nowLocal = () => {
    const d = new Date();
    return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}T${pad(d.getHours())}:${pad(d.getMinutes())}`;
  };
  $$('input[type="datetime-local"]').forEach(el => { el.max = nowLocal(); if (!el.value) el.value = nowLocal(); });

  // Photo preview + size check (server limit is 5 MB)
  $$('input[type="file"][data-preview]').forEach(inp => {
    const box = $(inp.dataset.preview);
    inp.addEventListener('change', () => {
      const file = inp.files[0];
      if (!file) { box.hidden = true; return; }
      if (file.size > 5 * 1024 * 1024) {
        alert('That photo is over 5 MB. Please choose a smaller one.');
        inp.value = ''; box.hidden = true; return;
      }
      $('img', box).src = URL.createObjectURL(file);
      box.hidden = false;
    });
  });

  // Confirm before risky actions
  $$('form[data-confirm]').forEach(f =>
    f.addEventListener('submit', e => { if (!confirm(f.dataset.confirm)) e.preventDefault(); }));

  // Stop double submits on POST forms
  $$('form[method="post"]').forEach(f => f.addEventListener('submit', e => {
    if (e.defaultPrevented) return;
    const b = $('button:not([type="button"])', f);
    if (!b) return;
    setTimeout(() => { b.dataset.html = b.innerHTML; b.disabled = true; b.textContent = 'Please wait…'; }, 0);
  }));
  addEventListener('pageshow', () => $$('button[data-html]').forEach(b => { b.disabled = false; b.innerHTML = b.dataset.html; }));

  // Click a photo to enlarge it
  $$('[data-lightbox]').forEach(el => el.addEventListener('click', () => {
    const img = $('img', el);
    const o = document.createElement('div');
    o.className = 'lightbox';
    const big = document.createElement('img');
    big.src = img.src; big.alt = '';
    o.appendChild(big);
    const close = () => { o.remove(); removeEventListener('keydown', esc); };
    const esc = e => { if (e.key === 'Escape') close(); };
    o.addEventListener('click', close);
    addEventListener('keydown', esc);
    document.body.appendChild(o);
  }));
})();

/* Show/hide password on login and register */
document.querySelectorAll('input[data-show-password]').forEach(box =>
  box.addEventListener('change', () =>
    box.form.querySelectorAll('input[name$="password"]').forEach(i => { i.type = box.checked ? 'text' : 'password'; })));
