/* World In Focus — поведение просмотра: обычное окно + полноэкранный режим по кнопке. */
(function () {
  function init() {
    var lb = document.getElementById('lightbox');
    if (!lb || lb.dataset.wifFix) return;
    lb.dataset.wifFix = '1';

    var btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'pill white enlarge wif-full-btn';
    btn.innerHTML = '<svg aria-hidden="true"><use href="#i-expand"/></svg><span>Во весь экран</span>';
    btn.onclick = function () {
      var on = lb.classList.toggle('is-full');
      btn.querySelector('span').textContent = on ? 'Обычный размер' : 'Во весь экран';
    };

    var tools = lb.querySelector('.viewer-tools') || lb;
    tools.appendChild(btn);

    lb.addEventListener('close', function () {
      lb.classList.remove('is-full');
      btn.querySelector('span').textContent = 'Во весь экран';
    });
    lb.addEventListener('cancel', function () {
      lb.classList.remove('is-full');
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
