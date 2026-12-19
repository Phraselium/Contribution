/* M1 · filtro.js: filtros de la tabla de afirmaciones (dirección, veredicto, origen y texto) con recuentos que se actualizan.
   Mejora progresiva: sin JavaScript se ven todas las afirmaciones y el recuento total. Los veredictos se leen de la tabla, no de una lista fija. */
(function(){
'use strict';
var D=document,form=D.querySelector('.filtros-af');if(!form)return;
var filas=[].slice.call(D.querySelectorAll('#t-afirmaciones tbody tr'));
var chips=[].slice.call(form.querySelectorAll('.chip[data-campo]'));
var q=D.getElementById('f-texto'),n=D.getElementById('f-n'),n2=D.getElementById('f-n2'),limpiar=D.getElementById('f-limpiar');
function norm(s){return String(s||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
filas.forEach(function(r){r._t=norm(r.getAttribute('data-texto'));});
function dato(r,k){return r.getAttribute('data-'+k);}
function seleccion(){var s={};chips.forEach(function(c){if(c.getAttribute('aria-pressed')==='true'){var k=c.getAttribute('data-campo');(s[k]=s[k]||[]).push(c.getAttribute('data-valor'));}});return s;}
function pasa(r,s,qq,excepto){
  for(var k in s){if(k!==excepto&&s[k].indexOf(dato(r,k))<0)return false;}
  return !qq||r._t.indexOf(qq)>=0;
}
function aplica(){
  var s=seleccion(),qq=norm(q?q.value.trim():''),k=0;
  filas.forEach(function(r){var ok=pasa(r,s,qq);r.hidden=!ok;if(ok)k++;});
  n.textContent=k+' de '+filas.length;
  chips.forEach(function(c){
    var campo=c.getAttribute('data-campo'),valor=c.getAttribute('data-valor');
    var m=filas.filter(function(r){return dato(r,campo)===valor&&pasa(r,s,qq,campo);}).length,sp=c.querySelector('.chip-n');
    if(sp)sp.textContent=m;
  });
  var vis=filas.filter(function(r){return !r.hidden;});
  [].forEach.call(D.querySelectorAll('#t-recuento tbody tr'),function(tr){
    var v=tr.getAttribute('data-veredicto'),tot=0;
    [].forEach.call(tr.querySelectorAll('td[data-sentido]'),function(td){
      var m=vis.filter(function(r){return dato(r,'veredicto')===v&&dato(r,'sentido')===td.getAttribute('data-sentido');}).length;td.textContent=m;tot+=m;});
    var t=tr.querySelector('td.tot');if(t)t.textContent=tot;
  });
  if(n2)n2.textContent=k<filas.length?'(con el filtro: '+k+' de '+filas.length+')':'';
  var fig=D.getElementById('g-balance');
  if(fig&&fig._spec&&window.M1G){
    fig._spec.filas.forEach(function(f){fig._spec.cats.forEach(function(c){
      f.seg[c.n]=vis.filter(function(r){return dato(r,'sentido')===f.k&&dato(r,'veredicto')===c.n;}).length;});});
    window.M1G.redibuja(fig);
  }
}
chips.forEach(function(c){c.addEventListener('click',function(){c.setAttribute('aria-pressed',c.getAttribute('aria-pressed')==='true'?'false':'true');aplica();});});
if(q)q.addEventListener('input',aplica);
if(limpiar)limpiar.addEventListener('click',function(){chips.forEach(function(c){c.setAttribute('aria-pressed','false');});if(q)q.value='';aplica();});
aplica();
})();
