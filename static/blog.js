// Preserve links that used WPML's language query on a shared page.
const lang = document.documentElement.lang;
const params = new URLSearchParams(location.search);
// This script lives under static/ on both a local server and a Pages project.
const base = new URL('../', document.currentScript.src).pathname.slice(0, -1);
const route = location.pathname.slice(base.length);
const shared = new Set(['/', '/about-me/', '/contact/']);
if (params.get('lang') === 'en' && shared.has(route)) {
  location.replace(base + '/en' + route + location.hash);
}
if (params.get('lang') === 'ro' && shared.has(route.slice(3)) && route.startsWith('/en/')) {
  location.replace(base + route.slice(3) + location.hash);
}

const header = document.querySelector('.top');
function sticky() { header.classList.toggle('fixed', scrollY > 45); }
sticky();
addEventListener('scroll', sticky, {passive: true});

const toggle = document.querySelector('.toggle');
const expand = document.querySelector('.expand');
function menu(open) {
  toggle.setAttribute('aria-expanded', String(open));
  header.classList.toggle('open', open);
  if (!open) submenu(false);
}
function submenu(open) {
  if (!expand) return;
  document.querySelector('#subnav').hidden = !open;
  expand.setAttribute('aria-expanded', String(open));
}
toggle.addEventListener('click', () => menu(!header.classList.contains('open')));
expand?.addEventListener('click', () => submenu(expand.getAttribute('aria-expanded') !== 'true'));
document.addEventListener('click', e => {
  if (!header.contains(e.target)) menu(false);
  if (!e.target.closest('.nav-item')) submenu(false);
});
document.addEventListener('keydown', e => {
  if (e.key !== 'Escape') return;
  if (expand?.getAttribute('aria-expanded') === 'true') {
    submenu(false);
    expand.focus();
  } else if (header.classList.contains('open')) {
    menu(false);
    toggle.focus();
  }
});

const archive = document.querySelector('.archive');
if (archive) {
  const input = archive.querySelector('input');
  const year = archive.querySelector('select');
  const output = archive.querySelector('output');
  const normalize = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  const cards = [...archive.querySelectorAll('.card')].map(node => ({
    node, text: normalize(node.textContent + ' ' + node.dataset.words)
  }));
  input.value = params.get('q') || '';
  year.value = params.get('year') || '';
  function filter() {
    let count = 0;
    const words = normalize(input.value.trim()).split(/\s+/);
    for (const {node, text} of cards) {
      node.hidden = (year.value && node.dataset.year !== year.value) || !words.every(word => text.includes(word));
      if (!node.hidden) count++;
    }
    output.textContent = count ? count + (lang === 'ro' ? ' rezultate' : ' results') :
        (lang === 'ro' ? 'Nu s-au găsit articole.' : 'No posts found.');
    const query = new URLSearchParams();
    if (input.value) query.set('q', input.value);
    if (year.value) query.set('year', year.value);
    history.replaceState(null, '', location.pathname + (query.size ? '?' + query : ''));
  }
  input.addEventListener('input', filter);
  year.addEventListener('change', filter);
  archive.querySelector('form').addEventListener('submit', e => { e.preventDefault(); filter(); });
  filter();
}

for (const region of document.querySelectorAll('.atlas a[data-code]')) {
  const output = region.closest('.atlas').querySelector('output');
  const display = () => { output.textContent = region.getAttribute('aria-label'); };
  const clear = () => { output.textContent = ''; };
  region.addEventListener('pointerenter', display);
  region.addEventListener('focus', display);
  region.addEventListener('pointerleave', clear);
  region.addEventListener('blur', clear);
}
