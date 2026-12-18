// The hub's behaviour, on every page.
// The layout switch (A lists, B panels) is a visitor setting kept in localStorage, like the theme; an inline
// script in <head> (hub/base_hub.html) applies it before the page paints. Then, where a page has them: the
// category chips (the home app list, and Projects' case studies and index), layout A's app preview, and the
// section highlight in the Projects index and a note's contents.
(() => {
  const root = document.documentElement;

  // Layout switch ---------------------------------------------------------------------------
  const layoutBtns = document.querySelectorAll('[data-layout]');
  function syncLayout() {
    layoutBtns.forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.layout === root.dataset.v)));
  }
  layoutBtns.forEach((b) => b.addEventListener('click', () => {
    root.dataset.v = b.dataset.layout;
    try { localStorage.setItem('layout', root.dataset.v); } catch (e) { /* private mode */ }
    syncLayout();
  }));
  syncLayout();

  // Apps: chips and the preview ----------------------------------------------------------------
  const items = Array.from(document.querySelectorAll('.app'));
  const filtered = Array.from(document.querySelectorAll('.app, .proj[data-cat], .pindex__app'));
  const chips = Array.from(document.querySelectorAll('.chip'));
  const groups = Array.from(document.querySelectorAll('[data-group]'));
  const viewer = document.querySelector('.viewer');
  let cat = 'all';
  let current = items[0];
  let swap;

  const matches = (li, c) => c === 'all' || li.dataset.cat === c;

  function show(li) {
    if (!viewer || !li || li === current) return;
    current = li;
    items.forEach((x) => x.classList.toggle('is-current', x === li));
    const a = li.querySelector('.app__link');
    const stage = viewer.querySelector('.viewer__stage');
    const img = stage.querySelector('img');
    const link = viewer.querySelector('[data-view-link]');
    const hue = li.style.getPropertyValue('--h');
    if (hue) viewer.style.setProperty('--h', hue);
    viewer.classList.toggle('is-empty', !a.dataset.shot);
    viewer.querySelector('[data-view-name]').textContent = a.dataset.name;
    viewer.querySelector('[data-view-data]').textContent = a.dataset.data;
    link.href = a.href;
    link.textContent = 'Open ' + a.dataset.host;
    stage.href = a.href;
    if (a.dataset.shot) {
      img.classList.add('is-out');
      clearTimeout(swap);
      swap = setTimeout(() => {
        const pic = a.querySelector('.app__pic img');
        img.src = a.dataset.shot;
        img.alt = a.dataset.alt;
        if (pic) { img.width = pic.width; img.height = pic.height; }
        img.classList.remove('is-out');
      }, 140);
    }
  }

  function apply() {
    filtered.forEach((el) => { el.hidden = !matches(el, cat); });
    const first = items.find((li) => !li.hidden);
    groups.forEach((g) => { g.hidden = !g.querySelector('[data-cat]:not([hidden])'); });
    chips.forEach((c) => c.setAttribute('aria-pressed', String(c.dataset.cat === cat)));
    if (current && current.hidden && first) show(first);
  }

  chips.forEach((c) => c.addEventListener('click', () => { cat = c.dataset.cat; apply(); }));
  if (items.length) {
    items[0].classList.add('is-current');
    items.forEach((li) => {
      const a = li.querySelector('.app__link');
      a.addEventListener('pointerenter', () => show(li));
      a.addEventListener('focus', () => show(li));
      if (viewer && a.dataset.shot) new Image().src = a.dataset.shot;
    });
  }

  // Section highlight for the Projects index and a note's contents ------------------------------
  document.querySelectorAll('[data-spy]').forEach((nav) => {
    const links = Array.from(nav.querySelectorAll('a[href^="#"]'));
    const targets = links.map((l) => document.getElementById(decodeURIComponent(l.hash.slice(1)))).filter(Boolean);
    if (!('IntersectionObserver' in window) || !targets.length) return;
    const seen = new Map();
    const io = new IntersectionObserver((entries) => {
      entries.forEach((e) => seen.set(e.target.id, e.isIntersecting));
      const on = targets.find((t) => seen.get(t.id));
      if (!on) return;
      links.forEach((l) => {
        if (decodeURIComponent(l.hash.slice(1)) === on.id) l.setAttribute('aria-current', 'true');
        else l.removeAttribute('aria-current');
      });
    }, { rootMargin: '-20% 0px -60% 0px' });
    targets.forEach((t) => io.observe(t));
  });
})();
