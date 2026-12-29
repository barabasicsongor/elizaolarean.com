// Optional welcome. The builder includes this before the blog on homepages only.
(() => {
  if (typeof HTMLDialogElement === 'undefined' || !HTMLDialogElement.prototype.showModal) return;
  const ro = document.documentElement.lang === 'ro';
  const key = 'eliza.gift.opened.v1';
  const reloading = performance.getEntriesByType('navigation')[0]?.type === 'reload';
  try {
    if (!reloading && sessionStorage.getItem(key)) return;
  } catch { /* The gift also works without browser storage. */ }

  const assets = new URL('.', document.currentScript.src);
  const motion = matchMedia('(prefers-reduced-motion: reduce)');
  const total = 10;
  const dialog = document.createElement('dialog');
  dialog.id = 'gift';
  dialog.setAttribute('aria-labelledby', 'gift-title');
  dialog.setAttribute('aria-describedby', 'gift-instruction');
  const title = ro ? 'Un cadou <em>pentru tine</em>' : 'A gift <em>for you</em>';
  const instruction = ro ? 'Atinge cadoul de 10 ori ca să-l deschizi.' : 'Tap the gift 10 times to open it.';
  const heart = '<svg viewBox="0 0 24 22" aria-hidden="true"><path d="M12 21C10.2 19.2 1 13.6 1 6.9 1 .2 8.5-1.2 12 4.1 15.5-1.2 23 .2 23 6.9 23 13.6 13.8 19.2 12 21Z"/></svg>';
  dialog.innerHTML = `
    <div class="gift-sky" aria-hidden="true">
      <svg class="gift-flight" viewBox="0 0 410 233" fill="none">
        <path d="M-8 211C80 228 153 157 160 99S71 78 114 128S263 147 336 58"
          stroke="currentColor" stroke-width="1.7" stroke-dasharray="5 8" stroke-linecap="round"/>
        <g transform="translate(324 10) rotate(-5 35 35)">
          <path fill="#f0bb74" d="M2 24L72 0 40 57 29 39 18 46 19 33Z"/>
          <path fill="#d99150" d="M19 33L72 0 29 39 18 46Z"/>
          <path fill="#ffe2a8" d="M2 24L72 0 19 33Z"/>
          <path fill="#ffda90" d="M18 46L29 39 25 34Z"/>
          <path fill="#f8c884" d="M25 34L72 0 40 57Z"/>
        </g>
      </svg>
      <svg class="gift-trail" viewBox="0 0 410 260" fill="none">
        <path d="M74 250C155 220 304 111 260 75C231 54 206 98 237 127C287 174 390 100 425 10"
          stroke="currentColor" stroke-width="1.7" stroke-dasharray="5 8" stroke-linecap="round"/>
        <path fill="currentColor" d="M55 253C53 250 39 243 41 235S54 226 57 234C63 228 74 233 71 241S59 252 55 253Z"/>
      </svg>
    </div>
    <div class="gift-content">
      <div class="gift-mark" aria-hidden="true">${heart}</div>
      <h2 id="gift-title">${title}</h2>
      <p id="gift-instruction">${instruction}</p>
      <button type="button" class="gift-hit" autofocus aria-label="${ro ? 'Deschide cadoul' : 'Open the gift'}" aria-describedby="gift-count">
        <span class="gift-shadow"></span>
        <span class="gift-float">
          <span class="gift-pack">
            <img class="gift-box" width="960" height="960" fetchpriority="high" draggable="false" alt="">
            <span class="gift-glow"></span>
            <img class="gift-lid" width="960" height="960" fetchpriority="high" draggable="false" alt="">
          </span>
        </span>
      </button>
      <div class="gift-progress">
        <div class="gift-hearts" aria-hidden="true">${heart.repeat(total)}</div>
        <output id="gift-count" aria-live="polite" aria-atomic="true"></output>
      </div>
    </div>`;
  const find = selector => dialog.querySelector(selector);
  const button = find('.gift-hit');
  const pack = find('.gift-pack');
  const hearts = find('.gift-hearts').children;
  const count = find('#gift-count');
  const sky = find('.gift-sky');
  const sparkle = (x, y, size, delay, dot = false) => {
    const s = document.createElement('i');
    s.className = dot ? 'gift-dot' : 'gift-star';
    s.style.cssText = `left:${x}%;top:${y}%;width:${size}px;animation-delay:-${delay}s`;
    sky.append(s);
  };
  // Stable positions keep the title and progress clear at every width.
  [[8,12,13],[18,70,24],[24,18,21],[29,79,11],[35,48,26],[31,59,13],
   [64,35,16],[68,50,28],[65,72,12],[78,21,23],[88,45,15],[94,81,18],
   [5,86,14],[40,92,10],[67,91,11],[14,64,10],[82,27,10],[58,7,9]]
    .forEach(([x,y,s],i) => sparkle(x,y,s,i*.7));
  for (let i = 0; i < 68; i++) {
    const x = (i*37.34+2)%100, y = (i*i*7.83+5)%100;
    if (x < 30 || x > 70) sparkle(x, y, i%4+1.5, i*.27, true);
  }

  let taps = 0;
  let bump;
  function progress() {
    count.textContent = ro ? `${taps} din ${total}` : `${taps} of ${total}`;
  }
  function dismiss() {
    if (!dialog.open) return;
    try { sessionStorage.setItem(key, '1'); } catch { /* Optional. */ }
    dialog.close();
    dialog.remove();
    if (dialog.classList.contains('gift-keyboard')) {
      document.querySelector('.skip')?.focus({preventScroll:true});
    }
  }
  function burst(opening) {
    const colors = ['#d33362', '#ef7993', '#ffcd72', '#cc8725', '#fffdf1'];
    const number = opening ? 65 : 8;
    const width = button.clientWidth;
    for (let i=0; i<number; i++) {
      const piece = document.createElement('i');
      piece.className = 'gift-piece' + (i%3 ? '' : ' gift-star');
      piece.style.background = colors[i%colors.length];
      button.append(piece);
      const side = i%2 ? 1 : -1;
      const x = side * width * (opening ? .15+Math.random()*1.25 : .38+Math.random()*.21);
      const y = width * (opening ? .2+Math.random()*.85 : Math.random()*.69-.29);
      const spin = side * (Math.random()*450+100);
      const step = (dx,dy,angle,scale) => `translate(${dx}px,${dy}px) rotate(${angle}deg) scale(${scale})`;
      const animation = piece.animate(opening ? [
        {transform:step(0,0,0,.65),opacity:0},
        {transform:step(x*.7,-y,spin*.66,1),opacity:1,offset:.39,easing:'ease-in'},
        {transform:step(x,innerHeight*.78,spin,1),opacity:0}
      ] : [
        {transform:step(x*.61,-y*.69,0,0),opacity:0},
        {transform:step(x*.85,-y*.9,spin*.1,1),opacity:1,offset:.42},
        {transform:step(x,-y,spin*.23,.2),opacity:0}
      ], {duration:opening ? 1190+Math.random()*600 : 440+Math.random()*260,
          delay:opening ? 235+Math.random()*180 : 0, easing:'ease-out',fill:'both'});
      animation.onfinish = () => piece.remove();
    }
  }
  button.addEventListener('click', () => {
    if (taps === total) return;
    hearts[taps++].classList.add('gift-filled');
    progress();
    bump?.cancel();
    const animate = !motion.matches && typeof pack.animate === 'function';
    if (taps === total) {
      button.setAttribute('aria-disabled','true');
      dialog.classList.add(animate ? 'gift-opening' : 'gift-instant');
      setTimeout(dismiss, animate ? 2020 : 170);
      if (animate) burst(true);
    } else if (animate) {
      const tilt = taps%2 ? 1 : -1;
      bump = pack.animate([
        {transform:'scale(1)'},
        {transform:`translateY(3%) rotate(${-tilt*3}deg) scale(1.045,.91)`,offset:.23},
        {transform:`translateY(-5%) rotate(${tilt*4}deg) scale(.975,1.045)`,offset:.54},
        {transform:'none'}
      ], {duration:370, easing:'ease-in-out'});
      burst(false);
    }
  });
  dialog.addEventListener('keydown', () => dialog.classList.add('gift-keyboard'));
  dialog.addEventListener('cancel', event => { event.preventDefault(); dismiss(); });
  for (const part of ['box','lid']) {
    const img = find('.gift-'+part);
    img.addEventListener('error', dismiss, {once:true});
    img.src = new URL('gift-'+part+'.webp', assets).href;
  }
  progress();
  document.body.append(dialog);
  dialog.showModal();
})();
