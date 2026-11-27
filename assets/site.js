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
