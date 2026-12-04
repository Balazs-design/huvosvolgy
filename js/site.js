(function () {
  var root = document.documentElement;

  // Menü
  var toggle = document.querySelector('.nav__toggle');
  if (toggle) {
    toggle.addEventListener('click', function () {
      var open = root.classList.toggle('menu-open');
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    document.querySelectorAll('.overlay a').forEach(function (a) {
      a.addEventListener('click', function () { root.classList.remove('menu-open'); });
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { root.classList.remove('menu-open'); toggle.setAttribute('aria-expanded', 'false'); }
    });
  }

  // Nav vonal + mobil hívássáv görgetéskor
  var nav = document.querySelector('.nav');
  var bar = document.querySelector('.callbar');
  function onScroll() {
    var y = window.scrollY;
    if (nav) nav.classList.toggle('is-solid', y > 20);
    if (bar) bar.classList.toggle('is-on', y > window.innerHeight * 0.6);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Beúszás görgetésre
  var items = document.querySelectorAll('.rv');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('in'); });
  }

  // Ha egy kép nem tölt be, a sötét háttér marad
  document.querySelectorAll('.ph img').forEach(function (img) {
    img.addEventListener('error', function () { img.style.visibility = 'hidden'; });
  });

  // Árak: autóméret választó
  var sizeBtns = document.querySelectorAll('[data-size]');
  if (sizeBtns.length) {
    var setSize = function (s) {
      sizeBtns.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.size === s ? 'true' : 'false'); });
      document.querySelectorAll('[data-p]').forEach(function (el) {
        var v = JSON.parse(el.dataset.p);
        el.querySelector('.v').textContent = v[s];
      });
    };
    sizeBtns.forEach(function (b) { b.addEventListener('click', function () { setSize(b.dataset.size); }); });
  }

  // Ajánlatkérő űrlap: előre kitöltött e-mailt nyit
  var form = document.querySelector('.form');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var get = function (n) { var f = form.elements[n]; return f ? f.value.trim() : ''; };
      var lines = [
        'Név: ' + get('nev'),
        'Telefon: ' + get('tel'),
        'Autó: ' + get('auto'),
        'Szolgáltatás: ' + get('szolg'),
        get('nap') ? 'Melyik nap lenne jó: ' + get('nap') : '',
        get('uzenet') ? '\n' + get('uzenet') : ''
      ].filter(Boolean).join('\n');
      var to = form.dataset.mail;
      window.location.href = 'mailto:' + to +
        '?subject=' + encodeURIComponent('Időpontkérés – ' + get('szolg') + ' – ' + get('nev')) +
        '&body=' + encodeURIComponent(lines);
      form.classList.add('is-done');
    });
  }
})();
