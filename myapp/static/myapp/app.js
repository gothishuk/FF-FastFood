(function () {
  const toggle = document.querySelector('.menu-toggle');
  const nav = document.getElementById('main-nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      const opened = nav.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', opened ? 'true' : 'false');
    });
    nav.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () {
        nav.classList.remove('is-open');
        toggle.setAttribute('aria-expanded', 'false');
      });
    });
  }

  document.querySelectorAll('.qty').forEach(function (qty) {
    const input = qty.querySelector('input');
    qty.querySelectorAll('button[data-step]').forEach(function (button) {
      button.addEventListener('click', function () {
        const step = parseInt(button.dataset.step, 10) || 0;
        const value = Math.max(1, Math.min(99, (parseInt(input.value, 10) || 1) + step));
        input.value = value;
      });
    });
  });
})();
