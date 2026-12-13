/* Новогодние ёлки — слой добавляется скриптом. */
(function () {
  if (document.querySelector('.ny-layer')) return;
  var root = document.documentElement;
  var tree = function (side) {
    return '<svg class="ny-tree ' + side + '" viewBox="0 0 120 190" aria-hidden="true">' +
      '<defs><linearGradient id="nyt' + side + '" x1="0" y1="0" x2="0" y2="1">' +
      '<stop offset="0" stop-color="#2f6f52"/><stop offset="1" stop-color="#123c2c"/></linearGradient></defs>' +
      '<rect x="55" y="150" width="10" height="26" rx="2" fill="#2a1d12"/>' +
      '<path d="M60 16 L96 78 L24 78 Z" fill="url(#nyt' + side + ')"/>' +
      '<path d="M60 48 L104 122 L16 122 Z" fill="url(#nyt' + side + ')"/>' +
      '<path d="M60 86 L112 166 L8 166 Z" fill="url(#nyt' + side + ')"/>' +
      '<circle cx="60" cy="14" r="5" fill="#ffe9a8"/>' +
      '<circle cx="42" cy="70" r="3.2" fill="#bfe6ff"/><circle cx="78" cy="70" r="3.2" fill="#ffd98a"/>' +
      '<circle cx="34" cy="112" r="3.4" fill="#bfe6ff"/><circle cx="86" cy="112" r="3.4" fill="#ffd98a"/>' +
      '<circle cx="52" cy="96" r="2.8" fill="#fff"/><circle cx="66" cy="140" r="3" fill="#bfe6ff"/>' +
      '<circle cx="30" cy="152" r="3" fill="#ffd98a"/><circle cx="92" cy="152" r="3" fill="#bfe6ff"/>' +
      '</svg>';
  };
  var layer = document.createElement('div');
  layer.className = 'ny-layer';
  layer.innerHTML = '<div class="ny-garland"></div><div class="ny-snow"></div>' + tree('left') + tree('right');
  document.body.appendChild(layer);
})();
