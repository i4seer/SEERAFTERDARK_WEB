(() => {
  const button = document.querySelector('.menu-button');
  const nav = document.querySelector('.primary-nav');
  const close = () => {
    nav?.classList.remove('is-open');
    button?.setAttribute('aria-expanded', 'false');
  };
  button?.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    button.setAttribute('aria-expanded', String(open));
  });
  nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', close));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && nav?.classList.contains('is-open')) {
      close();
      button?.focus();
    }
  });
  document.addEventListener('click', event => {
    if (!nav?.contains(event.target) && !button?.contains(event.target)) close();
  });
})();
