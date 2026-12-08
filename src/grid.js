const root = document.querySelector('[data-grid]');
if (root) {
  const cards = [...root.querySelectorAll('[data-story]')];
  const filters = [...root.querySelectorAll('[data-filter]')];
  const field = root.querySelector('[data-search]');
  const status = root.querySelector('[data-status]');
  const empty = root.querySelector('[data-empty]');
  const categories = new Set(filters.map(button => button.dataset.filter));
  const params = new URLSearchParams(window.location.search);
  let selected = categories.has(params.get('category')) ? params.get('category') : 'All';
  if (field) field.value = (params.get('q') || '').slice(0, 100);
  function update() {
    const query = (field?.value || '').trim().toLocaleLowerCase('en');
    let count = 0;
    for (const card of cards) {
      const matches = (selected === 'All' || card.dataset.category === selected) && card.dataset.searchText.toLocaleLowerCase('en').includes(query);
      card.hidden = !matches;
      if (matches) count++;
    }
    filters.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.filter === selected)));
    status.textContent = `${count} ${count === 1 ? 'story' : 'stories'}`;
    empty.hidden = count !== 0;
  }
  filters.forEach(button => button.addEventListener('click', () => { selected = button.dataset.filter; update(); }));
  field?.addEventListener('input', update);
  root.querySelector('form')?.addEventListener('submit', event => event.preventDefault());
  root.classList.add('enhanced');
  update();
}

// Prepare off-screen content before it enters view; reveal once, without scroll handlers.
(() => {
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (motion.matches || !('IntersectionObserver' in window)) return;

  const targets = document.querySelectorAll(
    '.section-head, .story, .article figure, .prose > p, ' +
    '.footer-intro, .footer-grid > div, .footer-mark'
  );
  const pending = new Set();
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting && entry.intersectionRatio > 0) {
        reveal(entry.target, true);
      }
    }
  }, { threshold: 0, rootMargin: '0px 0px -36px 0px' });

  function reveal(target, animate) {
    if (!pending.delete(target)) return;
    observer.unobserve(target);
    target.classList.remove('frame-pending');
    if (animate && !motion.matches) target.classList.add('frame-reveal');
  }

  // Keyboard navigation must never leave focused content invisible.
  document.addEventListener('focusin', event => {
    const target = event.target.closest('.frame-pending');
    if (target) reveal(target, false);
  });
  function disableMotion(event) {
    if (!event.matches) return;
    for (const target of pending) reveal(target, false);
    observer.disconnect();
  }
  if (motion.addEventListener) motion.addEventListener('change', disableMotion);
  else if (motion.addListener) motion.addListener(disableMotion);

  // Leave initially visible content alone, including deep links and restored scroll.
  // Hidden filter results are observed too, so they can reveal when shown.
  const viewportHeight = document.documentElement.clientHeight;
  for (const target of targets) {
    if (target.getClientRects().length &&
        target.getBoundingClientRect().top < viewportHeight) continue;
    observer.observe(target);
    pending.add(target);
    target.classList.add('frame-pending');
  }
})();

// Disclosure navigation on narrow screens; all links remain available without JS.
(() => {
  const header = document.querySelector('.site-header');
  if (!header) return;
  const toggle = header.querySelector('.nav-toggle');
  const nav = header.querySelector('.nav');
  if (!toggle || !nav) return;
  const narrow = window.matchMedia('(max-width: 760px)');
  const label = toggle.querySelector('.nav-toggle-label');
  function setOpen(open) {
    const expanded = narrow.matches && open;
    toggle.setAttribute('aria-expanded', String(expanded));
    label.textContent = expanded ? 'Close' : 'Menu';
    nav.toggleAttribute('data-mobile-collapsed', narrow.matches && !expanded);
  }
  toggle.addEventListener('click', () => setOpen(toggle.getAttribute('aria-expanded') !== 'true'));
  header.addEventListener('keydown', event => {
    if (event.key === 'Escape' && narrow.matches && toggle.getAttribute('aria-expanded') === 'true') {
      event.preventDefault();
      setOpen(false);
      toggle.focus();
    }
  });
  nav.addEventListener('click', event => {
    if (narrow.matches && event.target.closest('a')) {
      if (nav.contains(document.activeElement)) toggle.focus();
      setOpen(false);
    }
  });
  const sync = () => {
    if (narrow.matches && nav.contains(document.activeElement)) toggle.focus();
    setOpen(false);
  };
  if (narrow.addEventListener) narrow.addEventListener('change', sync);
  else narrow.addListener(sync);
  header.classList.add('nav-enhanced');
  sync();
})();
