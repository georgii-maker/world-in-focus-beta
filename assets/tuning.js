window.TUNING = {"animations": true, "smooth": true, "effects": true, "perf": false, "sound": false, "respectReduced": true, "preload": true, "newyear": false};
/* Настройки анимаций — файл собирается БЕТА-редактором.
   Править вручную не нужно: настройки задаются в редакторе. */
(function () {
  var T = window.TUNING || {};
  var r = document.documentElement;

  if (T.animations === false) {
    r.classList.add('lite', 'still');
  }
  if (T.smooth === false) r.classList.add('no-smooth');
  if (T.effects === false) r.classList.add('no-effects');
  if (T.perf === true) r.classList.add('perf-low');

  /* не реагировать на системное «уменьшить движение» */
  if (T.respectReduced === false) {
    try {
      var orig = window.matchMedia.bind(window);
      window.matchMedia = function (q) {
        if (/prefers-reduced-motion/i.test(String(q))) {
          return {
            matches: false, media: q,
            addEventListener: function () {}, removeEventListener: function () {},
            addListener: function () {}, removeListener: function () {},
            dispatchEvent: function () {}, onchange: null
          };
        }
        return orig(q);
      };
    } catch (e) {}
  }

  /* отключить звук, если он выключен в настройках */
  if (T.sound === false) {
    try { window.__SOUND_OFF = true; } catch (e) {}
  }

  /* предзагрузка главного фото */
  if (T.preload === true) {
    try {
      var link = document.createElement('link');
      link.rel = 'preload'; link.as = 'image'; link.href = 'assets/lilac.webp';
      document.head.appendChild(link);
    } catch (e) {}
  }

  window.__TUNING = T;
})();
