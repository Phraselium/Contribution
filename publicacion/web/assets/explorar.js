/* M1 · explorar.js: explorador de las cifras publicadas (cifras_clave.csv). Filtros guardados en la dirección (#...), gráfico de punto e
   intervalo por unidad con tope de filas, tabla ordenable y descarga del CSV filtrado. Solo muestra cifras ya publicadas: no calcula nada. */
(function(){
'use strict';
var D=document,M=window.M1_CIFRAS,G=window.M1G;if(!M||!G)return;
var ix={};M.cols.forEach(function(c,i){ix[c]=i;});
var filas=M.filas,TOPE=M.tope||40,PASO=100,limite=PASO;
var form=D.getElementById('ex-form'),sels=[].slice.call(form.querySelectorAll('select[data-f]')),q=form.querySelector('input[data-f="q"]');
var out=D.getElementById('ex-n'),aviso=D.getElementById('ex-aviso'),paneles=D.getElementById('ex-paneles'),tbody=D.querySelector('#ex-tabla tbody'),mas=D.getElementById('ex-mas');
var orden={o:'',d:1},AVISO0=aviso?aviso.textContent:'';
function norm(s){return String(s===null||s===undefined?'':s).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'');}
function val(f,k){var v=f[ix[k]];return v===null||v===undefined||v===''?'(sin dato)':String(v);}
var heno=filas.map(function(f){return norm([f[ix.id],f[ix.descripcion],f[ix.fuente],f[ix.grupo_origen],f[ix.periodo],f[ix.unidad]].join(' '));});
var cmp=function(a,b){if(a==='(sin dato)')return 1;if(b==='(sin dato)')return -1;if(/^Sin cita/.test(a))return 1;if(/^Sin cita/.test(b))return -1;return a.localeCompare(b,'es',{numeric:true});};
sels.forEach(function(s){
  var k=s.getAttribute('data-f'),vs={};filas.forEach(function(f){vs[val(f,k)]=1;});
  Object.keys(vs).sort(cmp).forEach(function(v){var o=D.createElement('option');o.value=v;o.textContent=v;o._base=v;s.appendChild(o);});
});
function estado(){var e={};sels.forEach(function(s){if(s.value)e[s.getAttribute('data-f')]=s.value;});if(q.value.trim())e.q=q.value.trim();if(orden.o){e.o=orden.o;e.d=String(orden.d);}return e;}
function pasa(i,e,excepto){
  var f=filas[i];
  for(var k in e){if(k==='q'||k==='o'||k==='d'||k===excepto)continue;if(val(f,k)!==e[k])return false;}
  return !e.q||heno[i].indexOf(norm(e.q))>=0;
}
function numero(v){return typeof v==='number'&&isFinite(v);}
function ordena(idx){
  if(!orden.o)return idx;
  var k=ix[orden.o],d=orden.d;
  return idx.slice().sort(function(a,b){var x=filas[a][k],y=filas[b][k];
    if(numero(x)&&numero(y))return (x-y)*d;if(numero(x))return -1;if(numero(y))return 1;
    return String(x||'').localeCompare(String(y||''),'es',{numeric:true})*d;});
}
function dec(v){if(!numero(v))return 0;var a=Math.abs(v);if(Number.isInteger(v))return 0;return a>=100?0:(a>=10?1:(a>=1?2:3));}
function f2(v){return numero(v)?G.fmt(v,dec(v)):(v===null||v===undefined?'':String(v));}
function celda(t,c){var td=D.createElement('td');if(c)td.className=c;td.textContent=t;return td;}
function tabla(idx){
  tbody.innerHTML='';
  idx.slice(0,limite).forEach(function(i){
    var f=filas[i],tr=D.createElement('tr');
    tr.appendChild(celda(f[ix.id],'id'));
    var td=celda(f[ix.descripcion],'d'),m=D.createElement('span');m.className='meta';m.style.display='block';m.textContent='Fuente: '+(f[ix.fuente]||'')+(f[ix.capitulo]?' · '+f[ix.capitulo]:'');td.appendChild(m);tr.appendChild(td);
    tr.appendChild(celda(f2(f[ix.valor]),'num'));
    tr.appendChild(celda(numero(f[ix.ic_inf])&&numero(f[ix.ic_sup])?'['+f2(f[ix.ic_inf])+', '+f2(f[ix.ic_sup])+']':'','ic'));
    ['unidad','capa','grupo_origen','nivel_ajuste','periodo'].forEach(function(k){tr.appendChild(celda(f[ix[k]]||''));});
    tbody.appendChild(tr);
  });
  mas.hidden=idx.length<=limite;
  mas.textContent='Mostrar más filas ('+Math.min(limite,idx.length)+' de '+idx.length+')';
}
function grafico(idx){
  paneles.innerHTML='';
  var num=idx.filter(function(i){return numero(filas[i][ix.valor]);}),dib=num.slice(0,TOPE),por={},ordenU=[];
  dib.forEach(function(i){var u=filas[i][ix.unidad]||'(sin unidad)';if(!por[u]){por[u]=[];ordenU.push(u);}por[u].push(i);});
  if(aviso){
    if(num.length>TOPE){aviso.textContent='Se dibujan las primeras '+TOPE+' de '+num.length+' cifras con valor numérico, en el orden de la tabla. Filtre o reordene para ver otras; la tabla y la descarga incluyen todas.';aviso.className='meta tope';}
    else{aviso.textContent=num.length?AVISO0:'Ninguna cifra con valor numérico en esta selección.';aviso.className='meta';}
  }
  ordenU.forEach(function(u){
    var ids=por[u],lo=Infinity,hi=-Infinity,cif={};
    ids.forEach(function(i){var f=filas[i];[f[ix.valor],f[ix.ic_inf],f[ix.ic_sup]].forEach(function(v){if(numero(v)){lo=Math.min(lo,v);hi=Math.max(hi,v);}});
      cif[f[ix.id]]={p:f[ix.periodo],f:f[ix.fuente],c:f[ix.capa],u:f[ix.unidad]};});
    if(lo>0&&lo<hi*0.6)lo=0;if(hi<0&&hi>lo*0.6)hi=0;
    if(lo===hi){var m=Math.abs(lo)*0.1||1;lo-=m;hi+=m;}
    var pad=(hi-lo)*0.05;lo-=pad;hi+=pad;
    var span=hi-lo,dd=span<1?3:(span<10?2:(span<100?1:0));
    var spec={tipo:'rangos',arriba:true,dosLineas:true,valores:true,punto:true,etq:false,lo:lo,hi:hi,dec:dd,decTip:1,unidad:u,series:[{n:'Valor',c:'#2251FF'}],cif:cif,
      filas:ids.map(function(i){var f=filas[i];return {e:f[ix.descripcion],t:f[ix.descripcion],s:[f[ix.id],f[ix.grupo_origen],f[ix.nivel_ajuste],f[ix.periodo]].filter(Boolean).join(' · '),v:{'Valor':[f[ix.valor],numero(f[ix.ic_inf])?f[ix.ic_inf]:null,numero(f[ix.ic_sup])?f[ix.ic_sup]:null,[f[ix.grupo_origen],f[ix.nivel_ajuste]].filter(Boolean).join(' · '),f[ix.id]]}};})};
    var p=D.createElement('div');p.className='panel';
    var h=D.createElement('h3');h.textContent=u+' ('+ids.length+')';p.appendChild(h);
    var c=D.createElement('div');c.className='lienzo';p.appendChild(c);paneles.appendChild(p);
    G.rangos(c,spec);
    G.observa(c,function(){G.rangos(c,spec);});
  });
}
function facetas(e){
  sels.forEach(function(s){
    var k=s.getAttribute('data-f'),cnt={};
    for(var i=0;i<filas.length;i++){if(pasa(i,e,k)){var v=val(filas[i],k);cnt[v]=(cnt[v]||0)+1;}}
    [].forEach.call(s.options,function(o){if(!o.value)return;var c=cnt[o.value]||0;o.textContent=o._base+' ('+c+')';o.disabled=c===0&&s.value!==o.value;});
  });
}
var resultado=[];
function aplica(escribe){
  var e=estado(),idx=[];
  for(var i=0;i<filas.length;i++)if(pasa(i,e))idx.push(i);
  resultado=ordena(idx);
  out.textContent=G.fmt(resultado.length)+' de '+G.fmt(filas.length)+' cifras';
  facetas(e);tabla(resultado);grafico(resultado);
  [].forEach.call(D.querySelectorAll('#ex-tabla th[aria-sort]'),function(th){var b=th.querySelector('button');th.setAttribute('aria-sort',b&&b.getAttribute('data-o')===orden.o?(orden.d>0?'ascending':'descending'):'none');});
  if(escribe!==false){
    var h=Object.keys(e).map(function(k){return encodeURIComponent(k)+'='+encodeURIComponent(e[k]);}).join('&');
    if(history.replaceState)history.replaceState(null,'',h?'#'+h:location.pathname+location.search);else location.hash=h;
  }
}
function leeHash(){
  var e={};location.hash.replace(/^#/,'').split('&').forEach(function(p){if(!p)return;var kv=p.split('=');try{e[decodeURIComponent(kv[0])]=decodeURIComponent(kv[1]||'');}catch(x){}});
  sels.forEach(function(s){var k=s.getAttribute('data-f'),v=e[k]||'';s.value=[].some.call(s.options,function(o){return o.value===v;})?v:'';});
  q.value=e.q||'';orden.o=e.o&&ix[e.o]!==undefined?e.o:'';orden.d=e.d==='-1'?-1:1;limite=PASO;
}
sels.forEach(function(s){s.addEventListener('change',function(){limite=PASO;aplica();});});
var tq;q.addEventListener('input',function(){clearTimeout(tq);tq=setTimeout(function(){limite=PASO;aplica();},180);});
[].forEach.call(D.querySelectorAll('#ex-tabla th button'),function(b){b.addEventListener('click',function(){
  var k=b.getAttribute('data-o');if(orden.o===k)orden.d=-orden.d;else{orden.o=k;orden.d=k==='valor'?-1:1;}aplica();});});
mas.addEventListener('click',function(){limite+=PASO;tabla(resultado);});
D.getElementById('ex-limpiar').addEventListener('click',function(){sels.forEach(function(s){s.value='';});q.value='';orden.o='';limite=PASO;aplica();});
D.getElementById('ex-csv').addEventListener('click',function(){
  var cols=M.cols,lin=[cols.join(',')];
  resultado.forEach(function(i){lin.push(filas[i].map(function(v){v=v===null||v===undefined?'':String(v);return /[",\n;]/.test(v)?'"'+v.replace(/"/g,'""')+'"':v;}).join(','));});
  var blob=new Blob(['\ufeff'+lin.join('\r\n')+'\r\n'],{type:'text/csv;charset=utf-8'}),a=D.createElement('a');
  a.href=URL.createObjectURL(blob);a.download='cifras_m1_filtradas.csv';D.body.appendChild(a);a.click();
  setTimeout(function(){URL.revokeObjectURL(a.href);a.parentNode.removeChild(a);},500);
});
D.getElementById('ex-enlace').addEventListener('click',function(){
  var u=location.href,ok=function(){out.textContent='Enlace copiado: '+resultado.length+' cifras';};
  if(navigator.clipboard&&navigator.clipboard.writeText)navigator.clipboard.writeText(u).then(ok,function(){window.prompt('Copie el enlace',u);});else window.prompt('Copie el enlace',u);
});
window.addEventListener('hashchange',function(){leeHash();aplica(false);});
leeHash();aplica(false);
})();
