// Filtro de la tabla de afirmaciones (mejora progresiva: sin JS se ven todas).
(function(){var s=document.getElementById('f-sentido'),v=document.getElementById('f-veredicto'),n=document.getElementById('f-n');
var filas=[].slice.call(document.querySelectorAll('#t-afirmaciones tbody tr'));
function f(){var k=0;filas.forEach(function(r){var ok=(!s.value||r.dataset.sentido===s.value)&&(!v.value||r.dataset.veredicto===v.value);
r.hidden=!ok;if(ok)k++;});n.textContent=k+' de '+filas.length;}
s.addEventListener('change',f);v.addEventListener('change',f);})();
