/* M1 · sitio.js: menú móvil, tablas desplazables, tooltips, gráficos adaptables al ancho y simulador de supuestos fiscales.
   Sin librerías ni red. Mejora progresiva: sin JavaScript se ven el SVG dibujado en el servidor y las tablas completas.
   Los datos de cada gráfico van en <script type="application/json" class="g-datos"> y salen de output/cifras_clave.csv o de CSV versionados. */
(function(){
'use strict';
var D=document, NS='http://www.w3.org/2000/svg';
var C={tinta:'#0B1A2E',tinta2:'#4A5568',tinta3:'#6B7686',rejilla:'#E9ECF1',regla:'#D9DEE5',marino:'#051C2C',azul:'#2251FF',cian:'#00A9F4',gris:'#A0AEC0'};

/* ── utilidades ── */
function fmt(v,dec){
  if(v===null||v===undefined||v===''||!isFinite(v))return '\u2014';
  dec=dec||0;var neg=v<0,s=Math.abs(+v).toFixed(dec),p=s.split('.');
  var r=p[0].replace(/\B(?=(\d{3})+(?!\d))/g,'.')+(p[1]?','+p[1]:'');
  return (neg&&/[1-9]/.test(r)?'\u2212':'')+r;
}
function ticks(lo,hi,n){
  var paso=(hi-lo)/Math.max(n,1),mag=paso>0?Math.pow(10,Math.floor(Math.log10(paso))):1,ms=[1,2,2.5,5,10],p=mag*10,i,out=[],v;
  for(i=0;i<ms.length;i++){if(ms[i]*mag>=paso){p=ms[i]*mag;break;}}
  v=Math.ceil(lo/p-1e-9)*p;
  while(v<=hi+1e-9){out.push(Math.round(v*1e6)/1e6);v+=p;}
  return out;
}
function decDe(t){var d=0;t.forEach(function(x){var s=String(x),k=s.indexOf('.');if(k>=0)d=Math.max(d,s.length-k-1);});return Math.min(d,2);}
function el(tag,at,par,txt){var e=D.createElementNS(NS,tag),k;for(k in at)if(at[k]!==null&&at[k]!==undefined)e.setAttribute(k,at[k]);if(txt!==undefined&&txt!==null)e.textContent=txt;if(par)par.appendChild(e);return e;}
function texto(par,x,y,s,o){o=o||{};return el('text',{x:x.toFixed(1),y:y.toFixed(1),'font-size':o.size||13,fill:o.fill||C.tinta2,'text-anchor':o.anchor||'start','font-weight':o.weight||400},par,s);}
function recorta(s,px,size){s=String(s);var maxc=Math.max(4,Math.floor(px/((size||13)*0.56)));return s.length>maxc?s.slice(0,maxc-1)+'\u2026':s;}
function parte(s,px,size){var maxc=Math.max(8,Math.floor(px/((size||13)*0.54))),l=[],c='';String(s||'').split(' ').forEach(function(w){if(c&&(c+' '+w).length>maxc){l.push(c);c=w;}else c=c?c+' '+w:w;});if(c)l.push(c);return l;}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function escala(d0,d1,r0,r1){return function(v){return r0+(v-d0)/((d1-d0)||1)*(r1-r0);};}
function svgNuevo(W,H,titulo){return el('svg',{viewBox:'0 0 '+W+' '+H,width:W,height:H,role:'group','aria-label':titulo||'Gráfico','font-family':'Inter, system-ui, sans-serif'});}
function nulo(v){return v===null||v===undefined||v==='';}
function metaId(spec,id){
  var c=spec.cif&&id?spec.cif[id]:null,m=[];
  if(id)m.push('Cifra '+id+(c?' · periodo '+c.p+' · capa '+c.c:''));
  if(c&&c.f)m.push('Fuente: '+c.f);else if(spec.fuente)m.push('Fuente: '+spec.fuente);
  return m;
}

/* ── tooltip único, con ratón, toque y teclado ── */
var tip=D.getElementById('tip'),activo=null,fijo=null;
function tipObj(n,x){return typeof n._tip==='function'?n._tip(x):n._tip;}
function tipHTML(o){
  var h='<b>'+esc(o.t)+'</b>';
  if(o.v)h+='<span class="t-v">'+esc(o.v)+'</span>';
  (o.l||[]).forEach(function(x){if(x)h+='<span style="display:block">'+esc(x)+'</span>';});
  (o.m||[]).forEach(function(x){if(x)h+='<span class="t-m">'+esc(x)+'</span>';});
  return h;
}
function plano(o){return [o.t,o.v].concat(o.l||[],o.m||[]).filter(Boolean).join('. ');}
function marca(n,o){n._tip=o;n.setAttribute('tabindex','0');n.setAttribute('role','img');n.setAttribute('aria-label',plano(o));
  n.setAttribute('class',((n.getAttribute('class')||'')+' m').trim());}
function muestra(o,x,y){
  if(!tip||!o)return;
  tip.innerHTML=tipHTML(o);tip.hidden=false;
  var w=tip.offsetWidth,h=tip.offsetHeight,vw=D.documentElement.clientWidth,vh=window.innerHeight;
  var l=Math.min(Math.max(8,x+14),vw-w-8),t=y-h-14;
  if(t<8)t=y+20;if(t+h>vh-8)t=Math.max(8,vh-h-8);
  tip.style.transform='translate('+Math.round(l)+'px,'+Math.round(t)+'px)';
}
function act(n){if(activo&&activo!==n&&activo.classList)activo.classList.remove('act');activo=n;if(n.classList)n.classList.add('act');}
function oculta(){if(tip)tip.hidden=true;if(activo&&activo.classList)activo.classList.remove('act');activo=null;}
function nodoTip(t){while(t&&t!==D){if(t._tip)return t;t=t.parentNode;}return null;}
D.addEventListener('pointermove',function(e){
  if(e.pointerType==='touch')return;
  var n=nodoTip(e.target);
  if(n){act(n);muestra(tipObj(n,e.clientX),e.clientX,e.clientY);}
  else if(!fijo&&activo)oculta();
},{passive:true});
D.addEventListener('click',function(e){
  var n=nodoTip(e.target);
  if(n){var r=n.getBoundingClientRect(),x=e.clientX||r.left+r.width/2,y=e.clientY||r.top;act(n);muestra(tipObj(n,x),x,y);fijo=n;}
  else if(fijo||activo){fijo=null;oculta();}
});
D.addEventListener('focusin',function(e){var n=nodoTip(e.target);if(n){var r=n.getBoundingClientRect();act(n);muestra(tipObj(n,null),r.left+r.width/2,r.top);}});
D.addEventListener('focusout',function(e){if(nodoTip(e.target)){fijo=null;oculta();}});
D.addEventListener('keydown',function(e){if(e.key==='Escape'){fijo=null;oculta();}});
window.addEventListener('scroll',function(){if(activo){fijo=null;oculta();}},{passive:true});

/* ── menú móvil ── */
(function(){
  var b=D.querySelector('.menu-b'),cab=D.querySelector('.cabecera');if(!b||!cab)return;
  function pon(si){cab.classList.toggle('abierto',si);b.setAttribute('aria-expanded',si?'true':'false');}
  b.addEventListener('click',function(){pon(b.getAttribute('aria-expanded')!=='true');});
  cab.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('.nav a,.caps a'))pon(false);});
  D.addEventListener('keydown',function(e){if(e.key==='Escape'&&cab.classList.contains('abierto')){pon(false);b.focus();}});
  window.addEventListener('resize',function(){if(window.innerWidth>760)pon(false);});
})();

/* ── tablas anchas: aviso de desplazamiento ── */
function avisoTablas(){
  [].forEach.call(D.querySelectorAll('.tabla'),function(t){
    var p=t.previousElementSibling,ok=t.scrollWidth>t.clientWidth+2;
    if(!(p&&p.classList.contains('desliza'))){p=D.createElement('p');p.className='desliza';p.setAttribute('aria-hidden','true');p.textContent='Desliza la tabla en horizontal \u2192';t.parentNode.insertBefore(p,t);}
    p.classList.toggle('si',ok);
  });
}

/* ── renderizadores ── */
var R={};

/* Punto e intervalo por fila y serie (niveles de ajuste, convenciones, explorador) */
R.rangos=function(cont,spec,W){
  var vis=spec._vis||[],ser=spec.series.filter(function(s,i){return vis[i]!==false;});
  var movil=W<600,arriba=movil||spec.arriba,fs=movil?12:13;
  var etqDer=spec.etq&&!movil&&W>=720,margen=etqDer?Math.min(spec.margen||170,Math.round(W*0.36)):18;
  var izq=arriba?24:Math.min(210,Math.round(W*0.28)),der=W-margen;
  var ul=spec.unidad?parte(spec.unidad,arriba?W-16:der-izq,fs):[],extra=Math.max(0,ul.length-1)*16;
  var altoS=20,hueco=arriba?14:18,cab=arriba?(spec.dosLineas?36:20):0;
  var filas=spec.filas.filter(function(f){return ser.some(function(s){return f.v[s.n];});});
  var H=10;filas.forEach(function(f){var n=ser.filter(function(s){return f.v[s.n];}).length;H+=cab+Math.max(n*altoS,(!arriba&&f.s)?34:0)+hueco;});
  var ejeArriba=H>380,y0top=ejeArriba?24:0;H+=46+extra+y0top;
  var lo=spec.lo,hi=spec.hi,X=escala(lo,hi,izq,der);
  var svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg),tk=ticks(lo,hi,W<420?4:(W<700?5:6)),dec=spec.dec||0,y=10+y0top,base=H-40-extra,dt=decDe(tk);
  tk.forEach(function(t){var x=X(t),cero=Math.abs(t)<1e-9;
    el('line',{x1:x.toFixed(1),x2:x.toFixed(1),y1:6+y0top,y2:base,stroke:cero?C.tinta:C.rejilla,'stroke-width':cero?1.2:1},g);
    if(ejeArriba)texto(g,x,16,fmt(t,dt),{anchor:'middle',size:fs});
    texto(g,x,base+17,fmt(t,dt),{anchor:'middle',size:fs});});
  if(!nulo(spec.ref)&&spec.ref>=lo&&spec.ref<=hi)el('line',{x1:X(spec.ref).toFixed(1),x2:X(spec.ref).toFixed(1),y1:6+y0top,y2:base,stroke:C.tinta,'stroke-width':1.4,'stroke-dasharray':'4 3'},g);
  ul.forEach(function(u,k){texto(g,arriba?8:der,base+35+16*k,u,{anchor:arriba?'start':'end',size:fs-0.5});});
  filas.forEach(function(f){
    var titulo=(f.t||f.e)+(f.s?' ('+f.s+')':'');
    if(arriba&&spec.dosLineas){texto(g,8,y+14,recorta(f.e,W-16,fs),{fill:C.tinta,weight:600,size:fs});texto(g,8,y+30,recorta(f.s||'',W-16,12),{size:12});y+=cab;}
    else if(arriba){texto(g,8,y+14,recorta(f.e+(f.s?' · '+f.s:''),W-16,fs),{fill:C.tinta,weight:600,size:fs});y+=cab;}
    else{texto(g,izq-12,y+14,recorta(f.e,izq-16,13),{fill:f.d?C.azul:C.tinta,weight:f.d?700:600,anchor:'end'});if(f.s)texto(g,izq-12,y+30,recorta(f.s,izq-16,12.5),{anchor:'end',size:12.5});}
    var y0=y;
    ser.forEach(function(s){
      var t=f.v[s.n];if(!t)return;
      var v=t[0],a=t[1],b=t[2],nota=t[3],id=t[4],cy=y+altoS/2,u=spec.unidadCorta||(spec.cif&&id&&spec.cif[id]?spec.cif[id].u:'');
      var o={t:titulo+(spec.series.length>1?' · '+s.n:''),v:fmt(v,dec+(spec.decTip||0))+(u?' '+u:''),
             l:[(!spec.barra&&!nulo(a)&&!nulo(b))?'Intervalo: ['+fmt(a,dec+(spec.decTip||0))+', '+fmt(b,dec+(spec.decTip||0))+']':'',nota?String(nota).replace(/^· /,''):''],m:metaId(spec,id)};
      if(!nulo(a)&&!nulo(b)){
        var x0=Math.min(X(a),X(b)),x1=Math.max(X(a),X(b));
        var r=el('rect',{x:x0.toFixed(1),y:(cy-5).toFixed(1),width:Math.max(x1-x0,3).toFixed(1),height:10,rx:4,fill:s.c,opacity:spec.punto===false?1:0.72},g);
        if(spec.punto===false||nulo(v))marca(r,o);
        if(etqDer)texto(g,der+8,cy+4,recorta('['+fmt(a,dec)+', '+fmt(b,dec)+']',margen-10,12.5),{size:12.5});
      }
      if(spec.punto!==false&&!nulo(v)){marca(el('circle',{cx:X(v).toFixed(1),cy:cy.toFixed(1),r:movil?6:5,fill:s.c,stroke:'#fff','stroke-width':2},g),o);
        if(spec.valores){var xv=X(v),dcha=xv<W-70;texto(g,dcha?Math.max(xv,nulo(b)?xv:X(b))+9:Math.min(xv,nulo(a)?xv:X(a))-9,cy+4,fmt(v,dec+(spec.decTip||0)),{anchor:dcha?'start':'end',size:12,fill:C.tinta,weight:600});}}
      y+=altoS;
    });
    if(!arriba&&f.s&&y-y0<34)y=y0+34;
    y+=hueco;
    el('line',{x1:8,x2:W,y1:(y-hueco/2).toFixed(1),y2:(y-hueco/2).toFixed(1),stroke:C.rejilla},g);
  });
  cont.appendChild(svg);
};

/* Series temporales: retícula vertical que se recorre con el puntero o con las flechas */
R.lineas=function(cont,spec,W){
  var vis=spec._vis||[],ser=spec.series.filter(function(s,i){return vis[i]!==false;});
  var movil=W<600,fs=movil?12:13,H=movil?260:330,top=16,base=H-44;
  var ymin=spec.ymin,ymax=spec.ymax,tk=ticks(ymin,ymax,5),dec=spec.dec||0,dt=decDe(tk);
  var izq=12+Math.max.apply(null,tk.map(function(t){return fmt(t,dt).length;}))*7.4,der=W-(movil?14:Math.min(240,Math.round(W*0.3)));
  var xs=[];spec.series.forEach(function(s){s.p.forEach(function(p){if(xs.indexOf(p[0])<0)xs.push(p[0]);});});xs.sort(function(a,b){return a-b;});
  var X=escala(xs[0],xs[xs.length-1],izq,der),Y=escala(ymin,ymax,base,top);
  var svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg),i;
  tk.forEach(function(t){el('line',{x1:izq,x2:der,y1:Y(t).toFixed(1),y2:Y(t).toFixed(1),stroke:Math.abs(t)<1e-9?C.tinta:C.rejilla},g);texto(g,izq-8,Y(t)+4,fmt(t,dt),{anchor:'end',size:fs});});
  var paso=1;while(paso<xs.length-1&&(X(xs[paso])-X(xs[0]))<(movil?46:52))paso++;
  for(i=0;i<xs.length;i+=paso){var xt=X(xs[i]);texto(g,Math.min(xt,W-17),base+20,String(xs[i]),{anchor:'middle',size:fs});}
  var usados=[];
  ser.forEach(function(s){
    var d=s.p.filter(function(p){return !nulo(p[1]);}).map(function(p,k){return (k?'L':'M')+X(p[0]).toFixed(1)+','+Y(p[1]).toFixed(1);}).join(' ');
    el('path',{d:d,fill:'none',stroke:s.c,'stroke-width':s.w||2,'stroke-linejoin':'round'},g);
    var u=s.p[s.p.length-1];el('circle',{cx:X(u[0]).toFixed(1),cy:Y(u[1]).toFixed(1),r:4,fill:s.c,stroke:'#fff','stroke-width':2},g);
    if(!movil){var yy=Y(u[1])+4;while(usados.some(function(q){return Math.abs(q-yy)<16;}))yy+=16;usados.push(yy);
      texto(g,X(u[0])+10,yy,recorta(s.n+': '+fmt(u[1],dec),W-der-14,13),{fill:C.tinta,weight:600});}
  });
  var cruz=el('line',{x1:0,x2:0,y1:top,y2:base,stroke:C.marino,'stroke-width':1,'stroke-dasharray':'3 3',visibility:'hidden'},g);
  var puntos=el('g',{},g),idx=xs.length-1;
  var zona=el('rect',{x:izq,y:top,width:Math.max(der-izq,1),height:base-top,fill:'transparent','class':'zona'},svg);
  function obj(){
    var x=xs[idx];cruz.setAttribute('x1',X(x).toFixed(1));cruz.setAttribute('x2',X(x).toFixed(1));cruz.setAttribute('visibility','visible');
    while(puntos.firstChild)puntos.removeChild(puntos.firstChild);
    var l=[];ser.forEach(function(s){s.p.forEach(function(p){if(p[0]===x&&!nulo(p[1])){l.push(s.n+': '+fmt(p[1],dec));el('circle',{cx:X(x).toFixed(1),cy:Y(p[1]).toFixed(1),r:5,fill:s.c,stroke:'#fff','stroke-width':2},puntos);}});});
    return {t:String(x),l:l,m:[spec.unidad,'Fuente: '+(spec.fuente||'')]};
  }
  zona._tip=function(cx){
    if(cx!==null&&cx!==undefined){var r=svg.getBoundingClientRect(),k=W/(r.width||W),px=(cx-r.left)*k,best=0;
      xs.forEach(function(x,j){if(Math.abs(X(x)-px)<Math.abs(X(xs[best])-px))best=j;});idx=best;}
    return obj();
  };
  zona.setAttribute('tabindex','0');zona.setAttribute('role','img');
  zona.setAttribute('aria-label',(spec.titulo||'Serie')+'. Use las flechas izquierda y derecha para recorrer los años; Inicio y Fin para el primero y el último.');
  zona.addEventListener('keydown',function(e){
    var k=e.key,n=idx;if(k==='ArrowLeft')n=Math.max(0,idx-1);else if(k==='ArrowRight')n=Math.min(xs.length-1,idx+1);else if(k==='Home')n=0;else if(k==='End')n=xs.length-1;else return;
    e.preventDefault();idx=n;var o=obj(),r=svg.getBoundingClientRect(),k2=(r.width||W)/W;muestra(o,r.left+X(xs[idx])*k2,r.top+top*k2);
  });
  zona.addEventListener('pointerleave',function(){if(!fijo){cruz.setAttribute('visibility','hidden');while(puntos.firstChild)puntos.removeChild(puntos.firstChild);}});
  texto(g,izq,H-2,movil?recorta(spec.unidad||'',W-izq-4,11.5):(spec.unidad||''),{size:movil?11.5:12.5});
  cont.appendChild(svg);
};

/* Columnas agrupadas (descomposición por percentil) */
R.columnas=function(cont,spec,W){
  var vis=spec._vis||[],ser=spec.series.filter(function(s,i){return vis[i]!==false;});
  var movil=W<600,fs=movil?12:13,H=movil?260:300,top=14,base=H-30,tk=ticks(spec.lo,spec.hi,5);
  var izq=12+Math.max.apply(null,tk.map(function(t){return fmt(t).length;}))*7.4,der=W-12,Y=escala(spec.lo,spec.hi,base,top);
  var n=spec.cats.length,banda=(der-izq)/n,bw=Math.max(4,Math.min(18,banda*0.8/Math.max(ser.length,1)));
  var svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg);
  tk.forEach(function(t){el('line',{x1:izq,x2:der,y1:Y(t).toFixed(1),y2:Y(t).toFixed(1),stroke:Math.abs(t)<1e-9?C.tinta:C.rejilla},g);texto(g,izq-8,Y(t)+4,fmt(t),{anchor:'end',size:fs});});
  var cada=banda<34?2:1;
  spec.cats.forEach(function(cat,i){
    var cx=izq+banda*(i+0.5),x0=cx-bw*ser.length/2;
    ser.forEach(function(s,j){var v=s.v[i],y0=Y(0),y1=Y(v);
      var r=el('rect',{x:(x0+j*bw).toFixed(1),y:Math.min(y0,y1).toFixed(1),width:(bw-1).toFixed(1),height:Math.max(Math.abs(y1-y0),1).toFixed(1),rx:2,fill:s.c},g);
      marca(r,{t:cat+' · '+s.n,v:fmt(v,spec.dec||1)+' %',m:[spec.unidad,'Fuente: '+(spec.fuente||'')]});});
    if(i%cada===0)texto(g,cx,base+20,cat,{anchor:'middle',size:fs});
  });
  cont.appendChild(svg);
};

/* Barras horizontales por secciones (vivienda) */
R.barras=function(cont,spec,W){
  var movil=W<600,fs=movil?12:13,izq=movil?8:Math.min(200,Math.round(W*0.27)),der=W-(movil?58:70),X=escala(0,spec.max,izq,der);
  var H=10;spec.secciones.forEach(function(s){H+=24+s.filas.length*(movil?46:30)+10;});
  var svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg),y=10;
  spec.secciones.forEach(function(s){
    texto(g,8,y+14,recorta(s.t,W-16,14),{fill:C.tinta,weight:600,size:movil?13:14});y+=24;
    var y0=y;
    s.filas.forEach(function(f){
      if(movil){texto(g,izq,y+13,f.e,{fill:C.tinta,size:fs});y+=17;}
      else texto(g,izq-10,y+16,f.e,{fill:C.tinta,anchor:'end'});
      var w=Math.max(X(f.v)-izq,1),r=el('rect',{x:izq,y:y,width:w.toFixed(1),height:22,rx:3,fill:f.c},g);
      marca(r,{t:s.t+' · '+f.e,v:fmt(f.v,spec.dec)+' '+spec.unidad,m:metaId(spec,f.id)});
      texto(g,izq+w+6,y+16,fmt(f.v,spec.dec)+' %',{fill:C.tinta,weight:600,size:fs});
      y+=movil?29:30;
    });
    el('line',{x1:izq,x2:izq,y1:y0-2,y2:y-6,stroke:C.tinta,'stroke-width':1.5},g);y+=10;
  });
  cont.appendChild(svg);
};

/* Barras apiladas de recuentos (veredictos por dirección) */
function oscuro(h){var r=parseInt(h.substr(1,2),16)/255,g=parseInt(h.substr(3,2),16)/255,b=parseInt(h.substr(5,2),16)/255;return 0.2126*r+0.7152*g+0.0722*b<0.5;}
R.apiladas=function(cont,spec,W){
  var vis=spec._vis||[],cats=spec.cats.filter(function(c,i){return vis[i]!==false;});
  var movil=W<600,fs=movil?12:13,izq=movil?8:Math.min(200,Math.round(W*0.27)),der=W-12;
  var tot=spec.filas.map(function(f){return cats.reduce(function(a,c){return a+(f.seg[c.n]||0);},0);}),mx=Math.max.apply(null,tot.concat([1]));
  var X=escala(0,mx,izq,der),H=10+spec.filas.length*(movil?62:44)+30,svg=svgNuevo(W,H,spec.titulo),g=el('g',{},svg),y=10;
  spec.filas.forEach(function(f,i){
    var et=f.e+' ('+tot[i]+')';
    if(movil){texto(g,izq,y+13,et,{fill:C.tinta,weight:600,size:fs});y+=20;}else texto(g,izq-10,y+20,et,{fill:C.tinta,weight:600,anchor:'end'});
    var x0=izq;
    cats.forEach(function(c){var n=f.seg[c.n]||0;if(!n)return;var w=X(n)-izq;
      var r=el('rect',{x:x0.toFixed(1),y:y,width:Math.max(w-2,1).toFixed(1),height:30,rx:3,fill:c.c},g);
      marca(r,{t:f.e+' · '+c.n,v:n+' '+(n===1?'afirmación':'afirmaciones'),m:['Fuente: '+(spec.fuente||'')]});
      if(w>22)texto(g,x0+(w-2)/2,y+20,String(n),{anchor:'middle',weight:700,fill:oscuro(c.c)?'#fff':C.tinta,size:fs}).setAttribute('class','dentro');
      x0+=w;});
    y+=movil?42:44;
  });
  texto(g,izq,y+12,'Número de afirmaciones',{size:12});
  cont.appendChild(svg);
};

/* Mapas: el SVG del servidor escala con viewBox; aquí, tooltips, teclado y una leyenda que resalta clases */
function mapa(fig,spec){
  var svg=fig.querySelector('.lienzo svg');if(!svg)return;
  [].forEach.call(svg.querySelectorAll('path[data-n]'),function(p){
    var t=p.querySelector('title');if(t)p.removeChild(t);
    marca(p,{t:p.getAttribute('data-n'),v:p.getAttribute('data-v'),m:['Fuente: '+(spec.fuente||''),spec.cif?'Cifras de resumen: '+Object.keys(spec.cif).join(', '):'']});
  });
  var bs=[].slice.call(fig.querySelectorAll('.ley-b'));
  function aplica(){
    var on=bs.filter(function(b){return b.getAttribute('aria-pressed')==='true';}).map(function(b){return b.getAttribute('data-k');});
    svg.classList.toggle('resalta',on.length>0);
    [].forEach.call(svg.querySelectorAll('path[data-k]'),function(p){p.classList.toggle('on',on.indexOf(p.getAttribute('data-k'))>=0);});
  }
  bs.forEach(function(b){b.addEventListener('click',function(){b.setAttribute('aria-pressed',b.getAttribute('aria-pressed')==='true'?'false':'true');aplica();});});
}

/* Botones para mostrar u ocultar series (niveles, convenciones, escenarios, veredictos) */
function controles(fig,spec){
  var box=fig.querySelector('.g-ctrl'),lista=spec.series||spec.cats;
  if(!box||!lista||lista.length<2)return;
  spec._vis=spec._vis||lista.map(function(){return true;});
  box.innerHTML='';box.setAttribute('aria-label','Mostrar u ocultar series del gráfico');
  lista.forEach(function(s,i){
    var b=D.createElement('button');b.type='button';b.setAttribute('aria-pressed',spec._vis[i]?'true':'false');
    b.innerHTML='<i style="background:'+s.c+'"></i>'+esc(s.n);b.title='Mostrar u ocultar: '+s.n;
    b.addEventListener('click',function(){
      var n=spec._vis.filter(Boolean).length;if(spec._vis[i]&&n===1)return;
      spec._vis[i]=!spec._vis[i];b.setAttribute('aria-pressed',spec._vis[i]?'true':'false');dibuja(fig,true);
    });
    box.appendChild(b);
  });
}

function dibuja(fig,forzar){
  var spec=fig._spec,cont=fig.querySelector('.lienzo');if(!spec||!cont||!R[spec.tipo])return;
  var W=Math.floor(cont.clientWidth);if(W<40)return;
  if(!forzar&&fig._w===W)return;fig._w=W;
  try{var nuevo=D.createElement('div');R[spec.tipo](nuevo,spec,W);cont.innerHTML='';while(nuevo.firstChild)cont.appendChild(nuevo.firstChild);fig.classList.add('js-ok');}
  catch(err){if(window.console)console.warn('gráfico',spec.tipo,err);}
}

var observados=[];
var ro=window.ResizeObserver?new ResizeObserver(function(es){es.forEach(function(e){observados.forEach(function(o){if(o.c===e.target){var w=Math.floor(e.contentRect.width);if(Math.abs(w-o.w)>2){o.w=w;window.requestAnimationFrame(o.f);}}});});}):null;
function observa(cont,fn){observados.push({c:cont,f:fn,w:Math.floor(cont.clientWidth)});if(ro)ro.observe(cont);}
if(!ro)window.addEventListener('resize',function(){observados.forEach(function(o){o.f();});});
window.addEventListener('resize',avisoTablas);

[].forEach.call(D.querySelectorAll('figure.exhibit'),function(fig){
  var j=fig.querySelector('script.g-datos');if(!j)return;
  try{fig._spec=JSON.parse(j.textContent);}catch(e){return;}
  if(fig._spec.tipo==='mapa'){mapa(fig,fig._spec);return;}
  if(!R[fig._spec.tipo])return;
  controles(fig,fig._spec);dibuja(fig,true);
  observa(fig.querySelector('.lienzo'),function(){dibuja(fig);});
});

/* API para explorar.js y filtro.js */
window.M1G={fmt:fmt,ticks:ticks,marca:marca,el:el,texto:texto,recorta:recorta,observa:observa,esc:esc,
  rangos:function(cont,spec){var W=Math.floor(cont.clientWidth);if(W<40)return;cont.innerHTML='';R.rangos(cont,spec,W);},
  redibuja:function(fig){dibuja(fig,true);}};

/* ── simulador de supuestos fiscales (cuentas-publicas.html#simulador) ── */
(function(){
  var nodo=D.getElementById('sim-datos'),form=D.querySelector('.sim-f'),res=D.getElementById('sim-res'),graf=D.getElementById('sim-graf');
  if(!nodo||!form||!res||!graf)return;
  var d;try{d=JSON.parse(nodo.textContent);}catch(e){return;}
  var ci={};d.cols.forEach(function(c,i){ci[c]=i;});
  var colorConv={medio:C.azul,marginal:C.cian,congestion:C.gris};
  var nomVal={};d.ejes.forEach(function(x){x.v.forEach(function(v){nomVal[x.k+'|'+v.k]=v.n;});});
  var nomMed={};d.medidas.forEach(function(m){nomMed[m.k]=m.n;});
  function estado(){var e={};d.ejes.forEach(function(x){var r=form.querySelector('input[name="sim-'+x.k+'"]:checked');e[x.k]=r?r.value:'*';});
    var m=form.querySelector('input[name="sim-medida"]:checked');e.medida=m?m.value:'dif_nat';return e;}
  function marcaChips(){[].forEach.call(form.querySelectorAll('label.chip'),function(l){var i=l.querySelector('input');l.classList.toggle('on',!!(i&&i.checked));});}
  function desc(f){return d.ejes.map(function(x){return x.n+': '+(nomVal[x.k+'|'+String(f[ci[x.k]])]||f[ci[x.k]]);});}
  function calcula(){
    var e=estado();marcaChips();
    var grupos=d.grupos.map(function(g){
      var fs=d.filas.filter(function(f){
        if(f[ci.grupo]!==g.k||f[ci.medida]!==e.medida)return false;
        for(var i=0;i<d.ejes.length;i++){var k=d.ejes[i].k;if(e[k]!=='*'&&String(f[ci[k]])!==e[k])return false;}
        return true;});
      var s={g:g,f:fs,n:fs.length,pos:0,icp:0,icn:0,ic:0,min:Infinity,max:-Infinity};
      fs.forEach(function(f){var p=f[ci.punto],a=f[ci.p025],b=f[ci.p975];s.min=Math.min(s.min,p);s.max=Math.max(s.max,p);if(p>0)s.pos++;
        if(!nulo(a)&&!nulo(b)){s.ic++;if(a>0)s.icp++;if(b<0)s.icn++;}});
      return s;});
    pinta(e,grupos);
  }
  function tarjeta(e,s){
    var h='<div class="sim-c"><h3>'+esc(s.g.n)+'</h3>';
    if(!s.n){return h+'<p>'+(s.g.k==='España'&&e.medida!=='neta_pc'?'Es la referencia de las diferencias (cero por construcción).':'Sin cifra publicada para esta medida con estos supuestos.')+'</p></div>';}
    if(s.n===1){var f=s.f[0],a=f[ci.p025],b=f[ci.p975];
      h+='<p class="sim-v">'+fmt(f[ci.punto])+'<small>€</small></p>';
      h+='<p>'+(!nulo(a)&&!nulo(b)?'Intervalo de muestreo del 95 %: ['+fmt(a)+', '+fmt(b)+']':'Sin intervalo de muestreo publicado')+'</p>';
    }else{
      h+='<p class="sim-v">'+fmt(s.min)+' a '+fmt(s.max)+'<small>€</small></p><p>Rango de las '+s.n+' combinaciones seleccionadas</p>';
    }
    h+='<p>Estimación positiva en '+s.pos+' de '+s.n+(s.ic?'; intervalo por encima de cero en '+s.icp+', por debajo en '+s.icn+', contiene el cero en '+(s.ic-s.icp-s.icn):'')+'.</p></div>';
    return h;
  }
  function pinta(e,grupos){
    var tot=grupos.reduce(function(a,s){return Math.max(a,s.n);},0);
    var convs=[];grupos.forEach(function(s){s.f.forEach(function(f){var c=f[ci.bienes];if(convs.indexOf(c)<0)convs.push(c);});});
    res.innerHTML='<p class="sim-n"><strong>'+esc(nomMed[e.medida])+'</strong>, '+esc(d.unidad)+'. Combinaciones de supuestos que cumplen la selección: '+tot+
      ' (de 96: 64 de la rejilla y 32 de la convención de congestión).</p><div class="sim-g">'+grupos.map(function(s){return tarjeta(e,s);}).join('')+'</div>'+
      '<div class="g-ctrl sim-ley" aria-hidden="true">'+convs.map(function(c){return '<span class="chip sim-chip"><i style="background:'+colorConv[c]+'"></i>'+esc(nomVal['bienes|'+c])+'</span>';}).join('')+'</div>';
    dibujaSim(e,grupos);
  }
  var ultimo=null;
  function dibujaSim(e,grupos){
    ultimo=[e,grupos];
    var W=Math.floor(graf.clientWidth);if(W<40)return;
    graf.innerHTML='';
    var vis=grupos.filter(function(s){return s.n>0;});if(!vis.length)return;
    var lo=Infinity,hi=-Infinity;
    vis.forEach(function(s){s.f.forEach(function(f){[f[ci.punto],f[ci.p025],f[ci.p975]].forEach(function(v){if(!nulo(v)&&isFinite(v)){lo=Math.min(lo,v);hi=Math.max(hi,v);}});});});
    lo=Math.min(lo,0);hi=Math.max(hi,0);var pad=(hi-lo)*0.04||100;lo-=pad;hi+=pad;
    var movil=W<600,fs=movil?12:13,izq=movil?8:Math.min(190,Math.round(W*0.24)),der=W-16,X=escala(lo,hi,izq,der);
    var alto=function(s){return Math.max(s.n<=8?s.n*16+6:Math.min(90,30+Math.ceil(s.n/16)*6),movil?20:30);};
    var H=10;vis.forEach(function(s){H+=(movil?20:0)+alto(s)+16;});H+=40;
    var svg=svgNuevo(W,H,'Simulador: '+nomMed[e.medida]),g=el('g',{},svg),tk=ticks(lo,hi,movil?4:6),base=H-34,y=10;
    tk.forEach(function(t){var x=X(t),c0=Math.abs(t)<1e-9;el('line',{x1:x.toFixed(1),x2:x.toFixed(1),y1:4,y2:base,stroke:c0?C.tinta:C.rejilla,'stroke-width':c0?1.4:1},g);texto(g,x,base+17,fmt(t),{anchor:'middle',size:fs});});
    texto(g,movil?izq:der,base+33,d.unidad,{anchor:movil?'start':'end',size:fs-0.5});
    vis.forEach(function(s){
      if(movil){texto(g,izq,y+13,s.g.n,{fill:C.tinta,weight:600,size:fs});y+=20;}else texto(g,izq-12,y+16,recorta(s.g.n,izq-16,13),{fill:C.tinta,weight:600,anchor:'end'});
      var h=alto(s);
      if(s.n>1)el('rect',{x:X(s.min).toFixed(1),y:y,width:Math.max(X(s.max)-X(s.min),2).toFixed(1),height:h,fill:C.rejilla,rx:3},g);
      s.f.forEach(function(f,i){
        var p=f[ci.punto],a=f[ci.p025],b=f[ci.p975],col=colorConv[f[ci.bienes]]||C.azul,cy;
        if(s.n<=8){cy=y+11+i*16;if(!nulo(a)&&!nulo(b))el('line',{x1:X(a).toFixed(1),x2:X(b).toFixed(1),y1:cy,y2:cy,stroke:col,'stroke-width':3,'stroke-linecap':'round',opacity:0.45},g);}
        else cy=y+8+((i*37)%Math.max(h-16,1));
        var o={t:s.g.n+' · '+nomMed[e.medida],v:fmt(p)+' €'+(!nulo(a)&&!nulo(b)?' [IC 95 %: '+fmt(a)+', '+fmt(b)+']':''),l:desc(f),m:['Fuente: output/a4/bootstrap_combinaciones.csv, output/r6/bootstrap_congestion.csv y output/f4/rejilla.csv']};
        marca(el('circle',{cx:X(p).toFixed(1),cy:cy.toFixed(1),r:s.n<=8?5.5:4,fill:col,stroke:'#fff','stroke-width':1.2,opacity:s.n<=8?1:0.85},g),o);
      });
      y+=h+16;
      el('line',{x1:movil?izq:8,x2:W,y1:(y-8).toFixed(1),y2:(y-8).toFixed(1),stroke:C.rejilla},g);
    });
    graf.appendChild(svg);
  }
  form.addEventListener('change',calcula);
  var bp=D.getElementById('sim-principal'),bt=D.getElementById('sim-todas');
  if(bp)bp.addEventListener('click',function(){d.ejes.forEach(function(x){var r=form.querySelector('input[name="sim-'+x.k+'"]');if(r)r.checked=true;});calcula();});
  if(bt)bt.addEventListener('click',function(){d.ejes.forEach(function(x){var r=form.querySelector('input[name="sim-'+x.k+'"][value="*"]');if(r)r.checked=true;});calcula();});
  observa(graf,function(){if(ultimo)dibujaSim(ultimo[0],ultimo[1]);});
  calcula();
})();

avisoTablas();
/* ── un enlace a una sección plegada la abre antes de desplazarse ── */
function abrePlegado(){
  var h=decodeURIComponent(location.hash.slice(1)),e=h&&D.getElementById(h);if(!e)return;
  for(var p=e,q=false;p;p=p.parentElement)if(p.tagName==='DETAILS'&&!p.open){p.open=true;q=true;}
  if(q){avisoTablas();e.scrollIntoView();}
}
window.addEventListener('hashchange',abrePlegado);abrePlegado();
D.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a[href^="#"]');if(a&&a.getAttribute('href')===location.hash)abrePlegado();});
[].forEach.call(D.querySelectorAll('details'),function(d){d.addEventListener('toggle',avisoTablas);});
window.addEventListener('beforeprint',function(){[].forEach.call(D.querySelectorAll('details'),function(d){d.open=true;});});
/* ── hilo de preguntas: aparición progresiva; la clase «anim», que oculta, solo se pone aquí: sin guion o con movimiento reducido, todo visible ── */
(function(){
  var pasos=D.querySelectorAll('.paso');if(!pasos.length||!('IntersectionObserver' in window))return;
  if(window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  D.documentElement.classList.add('anim');
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('visto');io.unobserve(e.target);}});},{rootMargin:'0px 0px -8% 0px'});
  function barre(){[].forEach.call(pasos,function(p){if(p.getBoundingClientRect().top<window.innerHeight*0.95)p.classList.add('visto');});}
  [].forEach.call(pasos,function(p){io.observe(p);});barre();
  var pend=false;window.addEventListener('scroll',function(){if(pend)return;pend=true;requestAnimationFrame(function(){pend=false;barre();});},{passive:true});
})();
})();
