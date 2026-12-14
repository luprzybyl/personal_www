(function () {
  'use strict';

  var KEY = 'pw-consent';
  var lang = document.documentElement.lang === 'en' ? 'en' : 'pl';
  var T = {
    pl: {
      text: 'Za Twoją zgodą włączam Google Analytics, który zapisuje cookies i pomaga mi zrozumieć, jak korzystasz ze strony. Więcej w polityce prywatności.',
      accept: 'Akceptuję', reject: 'Odrzucam', label: 'Zgoda na cookies'
    },
    en: {
      text: 'With your consent I enable Google Analytics, which sets cookies and helps me understand how the site is used. Details in the privacy policy.',
      accept: 'Accept', reject: 'Reject', label: 'Cookie consent'
    }
  }[lang];

  function read() {
    try { return window.localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function write(v) {
    try { window.localStorage.setItem(KEY, v); } catch (e) {}
  }

  var GA_EVENTS = {
    'cta-contact': 1, 'cta-how-i-start': 1, 'contact-email': 1,
    'contact-linkedin': 1, 'nav-click': 1, 'lang-switch': 1,
    'section-view': 1, 'training-view': 1
  };

  function gaName(name) { return name.replace(/-/g, '_'); }

  function track(name, data) {
    if (window.umami && typeof window.umami.track === 'function') window.umami.track(name, data);
    if (GA_EVENTS[name]) {
      window.dataLayer = window.dataLayer || [];
      var ev = { event: gaName(name) };
      if (data) for (var k in data) ev[k] = data[k];
      window.dataLayer.push(ev);
    }
  }

  /* Kliknięcia w elementy z data-umami-event -> te same eventy do dataLayer. */
  document.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('[data-umami-event]');
    if (!el) return;
    var data = {};
    Array.prototype.forEach.call(el.attributes, function (a) {
      if (a.name.indexOf('data-umami-event-') === 0) data[a.name.slice(17)] = a.value;
    });
    track(el.getAttribute('data-umami-event'), data);
  });

  function activateScripts() {
    var nodes = document.querySelectorAll('script[type="text/plain"][data-consent="analytics"]');
    Array.prototype.forEach.call(nodes, function (old) {
      var s = document.createElement('script');
      Array.prototype.forEach.call(old.attributes, function (a) {
        if (a.name !== 'type' && a.name !== 'data-consent') s.setAttribute(a.name, a.value);
      });
      s.text = old.text;
      old.parentNode.replaceChild(s, old);
    });
  }

  function closeBanner() {
    var b = document.getElementById('consent-banner');
    if (b) b.remove();
  }

  function decide(value) {
    write(value);
    closeBanner();
    if (value === 'granted') activateScripts();
  }

  function openBanner() {
    if (document.getElementById('consent-banner')) return;
    var b = document.createElement('div');
    b.id = 'consent-banner';
    b.className = 'consent';
    b.setAttribute('role', 'dialog');
    b.setAttribute('aria-label', T.label);
    b.innerHTML = '<p></p><a class="consent__link" data-privacy></a><div class="consent__actions"><button type="button" class="button" data-c="granted"></button><button type="button" class="button button--quiet" data-c="denied"></button></div>';
    b.querySelector('p').textContent = T.text;
    var pl=b.querySelector('[data-privacy]'); pl.href=lang==='en'?'/en/privacy.html':'/polityka-prywatnosci.html'; pl.textContent=lang==='en'?'privacy':'prywatność';
    b.querySelector('[data-c="granted"]').textContent = T.accept;
    b.querySelector('[data-c="denied"]').textContent = T.reject;
    b.addEventListener('click', function (e) {
      var v = e.target.getAttribute && e.target.getAttribute('data-c');
      if (v) decide(v);
    });
    document.body.appendChild(b);
  }

  function observeSections() {
    if (!('IntersectionObserver' in window)) return;
    var seen = {};
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        var section = el.getAttribute('data-section');
        var variant = el.getAttribute('data-variant');
        var key = section ? 's:' + section : 'v:' + variant;
        if (seen[key]) return;
        seen[key] = true;
        io.unobserve(el);
        if (section) track('section-view', { section: section });
        else track('training-view', { variant: variant });
      });
    }, { threshold: 0.5 });
    Array.prototype.forEach.call(document.querySelectorAll('[data-section], [data-variant]'), function (el) { io.observe(el); });
  }

  function observeScroll() {
    var marks = [25, 50, 75, 100], sent = {};
    function check() {
      var doc = document.documentElement;
      var max = doc.scrollHeight - window.innerHeight;
      var pct = max <= 0 ? 100 : (window.scrollY / max) * 100;
      marks.forEach(function (m) {
        if (!sent[m] && pct >= m - 0.5) { sent[m] = true; track('scroll-depth', { percent: m }); }
      });
    }
    window.addEventListener('scroll', check, { passive: true });
  }

  function init() {
    var c = read();
    if (c === 'granted') activateScripts();
    else if (c !== 'denied') openBanner();

    document.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('[data-consent-open]')) openBanner();
    });

    observeSections();
    observeScroll();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
