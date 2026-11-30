(function () {
  function store(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  function read(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }

  // Settings popover
  var btn = document.getElementById('settings-btn');
  var panel = document.getElementById('settings-panel');
  if (btn && panel) {
    btn.addEventListener('click', function () {
      var open = panel.hasAttribute('hidden');
      if (open) { panel.removeAttribute('hidden'); } else { panel.setAttribute('hidden', ''); }
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.addEventListener('click', function (e) {
      if (!panel.hasAttribute('hidden') && !panel.contains(e.target) && !btn.contains(e.target)) {
        panel.setAttribute('hidden', ''); btn.setAttribute('aria-expanded', 'false');
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !panel.hasAttribute('hidden')) {
        panel.setAttribute('hidden', ''); btn.setAttribute('aria-expanded', 'false'); btn.focus();
      }
    });
  }

  // Theme
  function markTheme() {
    var cur = document.documentElement.getAttribute('data-theme') || 'auto';
    document.querySelectorAll('[data-theme-set]').forEach(function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-theme-set') === cur ? 'true' : 'false');
    });
  }
  document.querySelectorAll('[data-theme-set]').forEach(function (b) {
    b.addEventListener('click', function () {
      var m = b.getAttribute('data-theme-set');
      document.documentElement.setAttribute('data-theme', m);
      store('prim-theme', m);
      markTheme();
    });
  });
  markTheme();

  // Remember language choice so the front page stops auto-redirecting
  document.querySelectorAll('[data-lang]').forEach(function (a) {
    a.addEventListener('click', function () { store('prim-lang', a.getAttribute('data-lang')); });
  });
  if (!read('prim-lang')) { /* first visit: nothing stored until the reader chooses */ }
})();

// Feedback and newsletter forms (Formspree): submit without leaving the page
(function () {
  document.querySelectorAll('form.js-form').forEach(function (f) {
    f.addEventListener('submit', function (e) {
      if (!window.fetch || !window.FormData) { return; }
      e.preventDefault();
      var st = f.querySelector('.form-status');
      var b = f.querySelector('button[type="submit"]');
      st.textContent = f.getAttribute('data-sending'); b.disabled = true;
      fetch(f.action, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } })
        .then(function (r) {
          if (!r.ok) { throw new Error('bad'); }
          st.textContent = f.getAttribute('data-ok'); f.reset();
        })
        .catch(function () { st.textContent = f.getAttribute('data-err'); })
        .then(function () { b.disabled = false; });
    });
  });
})();
