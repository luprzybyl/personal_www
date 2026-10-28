/* ============================================================
   Przełącznik stylu: jeden HTML, trzy arkusze CSS.
   - wybór zapamiętywany w localStorage (z bezpiecznym fallbackiem,
     bo na file:// magazyn bywa zablokowany),
   - można wymusić styl parametrem ?styl=terminal|professional|birthday,
   - podmiana arkusza bez przeładowania strony, z krótkim wygaszeniem,
   - respektuje prefers-reduced-motion.
   ============================================================ */

(function () {
  'use strict';

  var STYLES = ['terminal', 'professional', 'professional2', 'birthday'];
  var STORAGE_KEY = 'pw-theme';
  var DEFAULT_STYLE = 'terminal';

  function safeGet(key) {
    try {
      return window.localStorage.getItem(key);
    } catch (err) {
      return null;
    }
  }

  function safeSet(key, value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (err) {
      /* tryb prywatny / file:// — po prostu nie zapamiętujemy wyboru */
    }
  }

  function isValid(name) {
    return STYLES.indexOf(name) !== -1;
  }

  /* Styl z adresu ma pierwszeństwo (przydatne do podglądów i linków). */
  function styleFromUrl() {
    try {
      var params = new URLSearchParams(window.location.search);
      var value = params.get('styl') || params.get('style');
      return isValid(value) ? value : null;
    } catch (err) {
      return null;
    }
  }

  function prefersReducedMotion() {
    return (
      window.matchMedia &&
      window.matchMedia('(prefers-reduced-motion: reduce)').matches
    );
  }

  function stylesheetFor(name) {
    return 'css/style-' + name + '.css';
  }

  /* Delikatne przejście między stylami — tylko przez opacity, bez skoków layoutu. */
  function injectTransition() {
    if (document.getElementById('pw-theme-transition')) return;

    var style = document.createElement('style');
    style.id = 'pw-theme-transition';
    style.textContent =
      'html.pw-theme-switching body{opacity:.45;transition:opacity .16s ease}' +
      '@media (prefers-reduced-motion: reduce){html.pw-theme-switching body{opacity:1;transition:none}}';
    document.head.appendChild(style);
  }

  function applyTheme(name, options) {
    var opts = options || {};
    var link = document.getElementById('theme-css');
    var select = document.getElementById('theme-select');
    if (!link) return;

    if (!isValid(name)) name = DEFAULT_STYLE;

    var next = stylesheetFor(name);
    var current = link.getAttribute('href') || '';

    document.documentElement.setAttribute('data-theme', name);
    if (select && select.value !== name) select.value = name;

    if (current === next) {
      document.documentElement.classList.remove('pw-theme-switching');
      return;
    }

    var finalize = function () {
      document.documentElement.classList.remove('pw-theme-switching');
    };

    if (opts.animate && !prefersReducedMotion()) {
      injectTransition();
      document.documentElement.classList.add('pw-theme-switching');
      window.setTimeout(function () {
        link.setAttribute('href', next);
        window.setTimeout(finalize, 180);
      }, 120);
    } else {
      link.setAttribute('href', next);
      finalize();
    }
  }

  function init() {
    var select = document.getElementById('theme-select');

    var initial =
      styleFromUrl() ||
      (function () {
        var saved = safeGet(STORAGE_KEY);
        return isValid(saved) ? saved : DEFAULT_STYLE;
      })();

    applyTheme(initial, { animate: false });

    if (!select) return;

    select.addEventListener('change', function () {
      var value = select.value;
      if (!isValid(value)) return;
      applyTheme(value, { animate: true });
      safeSet(STORAGE_KEY, value);
    });

    /* Skrót klawiszowy: Alt+1/2/3 przełącza styl. */
    document.addEventListener('keydown', function (event) {
      if (!event.altKey || event.ctrlKey || event.metaKey) return;
      var index = ['1', '2', '3', '4'].indexOf(event.key);
      if (index === -1) return;
      event.preventDefault();
      var name = STYLES[index];
      select.value = name;
      applyTheme(name, { animate: true });
      safeSet(STORAGE_KEY, name);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
