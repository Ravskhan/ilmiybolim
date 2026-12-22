(() => {
  const burger = document.querySelector('.burger');
  const nav = document.getElementById('menyu');
  const subs = [...document.querySelectorAll('.has-sub > button')];
  const closeSubs = (except) => subs.forEach((b) => b !== except && b.setAttribute('aria-expanded', 'false'));

  burger.addEventListener('click', () => {
    const open = burger.getAttribute('aria-expanded') !== 'true';
    burger.setAttribute('aria-expanded', open);
    nav.classList.toggle('open', open);
  });
  subs.forEach((b) => b.addEventListener('click', () => {
    closeSubs(b);
    b.setAttribute('aria-expanded', b.getAttribute('aria-expanded') !== 'true');
  }));
  document.addEventListener('click', (e) => { if (!e.target.closest('.has-sub')) closeSubs(); });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    const open = subs.find((b) => b.getAttribute('aria-expanded') === 'true');
    if (open) { closeSubs(); open.focus(); }
    else if (nav.classList.contains('open')) { burger.click(); burger.focus(); }
  });
})();
