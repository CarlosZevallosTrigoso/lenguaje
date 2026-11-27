(function () {
  var indice = document.getElementById('indice');
  if (!indice) return;

  // Barra de progreso de lectura
  var barra = document.getElementById('barra');
  function progreso() {
    var h = document.documentElement;
    var max = h.scrollHeight - h.clientHeight;
    barra.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + '%';
  }

  // Sección activa en el índice
  var enlaces = Array.prototype.slice.call(indice.querySelectorAll('a'));
  var destinos = enlaces.map(function (a) {
    return document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));
  });
  function activa() {
    var y = window.scrollY + 110, actual = -1;
    for (var i = 0; i < destinos.length; i++) {
      if (destinos[i] && destinos[i].getBoundingClientRect().top + window.scrollY <= y) actual = i;
    }
    indice.querySelectorAll('.activa').forEach(function (e) { e.classList.remove('activa'); });
    if (actual < 0) return;
    var a = enlaces[actual];
    a.classList.add('activa');
    var li = a.closest('#indice > ol > li');
    if (li) li.classList.add('activa');
  }
  var pendiente = false;
  window.addEventListener('scroll', function () {
    if (pendiente) return;
    pendiente = true;
    requestAnimationFrame(function () { progreso(); activa(); pendiente = false; });
  }, { passive: true });
  progreso(); activa();

  // Índice en pantallas pequeñas
  var boton = document.getElementById('abrir-indice');
  function cerrar() { indice.classList.remove('abierto'); boton.setAttribute('aria-expanded', 'false'); boton.textContent = 'Índice'; }
  boton.addEventListener('click', function () {
    var abierto = indice.classList.toggle('abierto');
    boton.setAttribute('aria-expanded', abierto);
    boton.textContent = abierto ? 'Cerrar' : 'Índice';
  });
  indice.addEventListener('click', function (e) { if (e.target.tagName === 'A') cerrar(); });

  // Si se llega con un ancla dentro del solucionario, abrirlo
  if (location.hash === '#solucionario') document.getElementById('solucionario').open = true;
})();
