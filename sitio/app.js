/* Catta Nails 29 · comportamiento compartido. Sin librerías. */
(function(){
'use strict';
var $=function(s,r){return (r||document).querySelector(s)},$$=function(s,r){return Array.prototype.slice.call((r||document).querySelectorAll(s))};
var esc=function(x){return String(x==null?'':x).replace(/[&<>"']/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})};
var meta=function(n){var m=$('meta[name="'+n+'"]');return m?m.content:''};
var IMGB=meta('img-base')||'img/';
var DM='https://ig.me/m/catta_nails29';
var root=document.documentElement;
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
function img(n,w,h,alt,extra){return '<img src="'+IMGB+n+'.webp" width="'+w+'" height="'+h+'" alt="'+alt+'" '+(extra||'')+'>'}

/* tema */
try{var t=localStorage.getItem('catta-theme');if(t)root.setAttribute('data-theme',t)}catch(e){}
var tb=$('#theme');
if(tb)tb.addEventListener('click',function(){
  var dark=root.getAttribute('data-theme')==='dark'||(!root.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme: dark)').matches);
  var n=dark?'light':'dark';root.setAttribute('data-theme',n);try{localStorage.setItem('catta-theme',n)}catch(e){}
});

/* barra de progreso de lectura */
var prog=$('#prog');
function onScroll(){
  if(prog){var h=document.documentElement.scrollHeight-innerHeight;prog.style.transform='scaleX('+(h>0?Math.min(1,scrollY/h):0)+')'}
}

/* aparición suave: solo para lo que está bajo el pliegue; si falla JS, todo queda visible */
if(!reduce&&'IntersectionObserver' in window){
  var io=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('rv-in');e.target.classList.remove('rv-pre');io.unobserve(e.target)}})},{rootMargin:'0px 0px -8% 0px'});
  /* revelado suave para secciones que aún no tenían animación (mismo observador, solo transform/opacity) */
  var extra=$$('.sec-head,.three>.box,.svc3>.box,.steps>li,.fgrid,details,.fcard,.formgrid>.side,.ctaband,.sumline,.tec-tx,.tec-ph,.pro>li,.gal>figure,.course,.clases>img,.wall-g>figure,.svc-list>li,.strip>img');
  var seen=new Map();
  extra.forEach(function(el){if(el.classList.contains('rv')||(el.parentNode.closest&&el.parentNode.closest('.rv')))return;
    var n=(seen.get(el.parentNode)||0);seen.set(el.parentNode,n+1);el.style.transitionDelay=Math.min(n,5)*70+'ms';el.classList.add('rv')});
  $$('.rv').forEach(function(el){if(el.getBoundingClientRect().top>innerHeight*0.95){el.classList.add('rv-pre');io.observe(el)}});
}

addEventListener('scroll',onScroll,{passive:true});onScroll();

/* ---------- polaroids (inicio) ---------- */
var line=$('#line');
if(line){
  var P=[['c9',560,560,'Mi inicio','Llegó sin nada. Se fue con un oficio.','Pilar aterrizó en España desde Colombia sin contactos, sin clientas y sin un salón donde trabajar. Tenía sus manos y una decisión: vivir de su talento. Practicó cada técnica hasta que el resultado aguantara semanas, no días, porque entendió muy pronto que una clienta vuelve cuando su manicura dura.',['De Colombia a España','Desde cero','Constancia diaria'],'Quiero empezar como ella','form'],
    ['puesto',640,708,'Mi trayectoria','De sus primeras clientas a su propio salón.','Se formó con profesionales del sector hasta certificarse como Master Aplicador y como Future Instructor, y convirtió todo ese esfuerzo en su propio salón en Alcantarilla. Hoy sus clientas reservan la cita del mes siguiente antes de salir por la puerta: la mejor prueba de que su trabajo cumple lo que promete.',['Master Aplicador','Future Instructor','Salón propio en Alcantarilla'],'Reservar con Pilar','book'],
    ['c5',560,738,'Mi carrera','Ahora abre el camino a otras mujeres.','Pilar enseña lo que a ella le habría gustado que alguien le enseñara al empezar: técnica real de salón, cómo cuidar a una clienta para que vuelva y cómo convertir las uñas en tu profesión. Sus alumnas salen con su certificado, sus primeros trabajos completos y la confianza de saber hacerlo.',['Dos cursos presenciales','Certificado al terminar','Alumnas graduadas'],'Ver los cursos','form']];
  var ROT=[-2.4,1.6,-1.4];
  line.innerHTML=P.map(function(p,i){return '<button type="button" class="pol" data-i="'+i+'" style="transform:rotate('+ROT[i]+'deg)" aria-label="Ver foto: '+p[3]+'">'+img(p[0],p[1],p[2],p[3],'loading="lazy"')+'<em>'+p[3]+'</em></button>'}).join('');
  var modal=$('#modal');
  line.addEventListener('click',function(e){var b=e.target.closest('.pol');if(!b)return;var p=P[+b.dataset.i];
    modal.innerHTML='<div class="box story">'+img(p[0],p[1],p[2],p[3])+'<div class="txt"><button type="button" class="x" aria-label="Cerrar">✕</button><span class="st-k">'+p[3]+'</span><h3>'+p[4]+'</h3><p>'+p[5]+'</p><ul class="st-chips">'+p[6].map(function(c){return '<li>'+c+'</li>'}).join('')+'</ul><a class="pill solid" href="'+(p[8]==='book'?(meta('book-url')||'reservar'):meta('formacion-url'))+'" data-evt="'+(p[8]==='book'?'reserva_click':'curso_click')+'">'+p[7]+'</a></div></div>';
    modal.hidden=false;modal.querySelector('.x').focus()});
  modal.addEventListener('click',function(e){if(e.target===modal||e.target.closest('.x'))modal.hidden=true});
  addEventListener('keydown',function(e){if(e.key==='Escape')modal.hidden=true});
}

/* ---------- tarjetas flotantes ---------- */
var fl=$('#floaters');
if(fl){
  var FL=[{x:'4%',y:'8%',r:-8,k:'c6',h:538,n:'Primer curso'},{x:'6%',y:'58%',r:6,k:'c4',h:597,n:'Tu puesto'},{x:'80%',y:'4%',r:7,k:'c2',h:420,n:'Perfeccionamiento'},{x:'78%',y:'56%',r:-6,k:'df3',h:518,n:'Dual Form'}];
  fl.innerHTML=FL.map(function(f,i){return '<div class="fl" data-d="'+((i%2?-1:1)*(14+i*5))+'" style="left:'+f.x+';top:'+f.y+';transform:rotate('+f.r+'deg);--r2:'+(f.r+2)+'deg;animation-delay:'+(i*-1.4)+'s">'+img(f.k,560,f.h,f.n,'loading="lazy"')+'<span>'+f.n+'</span></div>'}).join('');
  if(!reduce)addEventListener('scroll',function(){var s=$('.learn').getBoundingClientRect();var k=s.top/innerHeight;$$('.fl').forEach(function(f){f.style.translate='0 '+(k*(+f.dataset.d)*2)+'px'})},{passive:true});
}

/* ---------- formulario de cursos ---------- */
var f=$('#cursoForm');
if(f){
  var t0=Date.now(),started=false,step=1;
  var s1=$('[data-step="1"]',f),s2=$('[data-step="2"]',f),bar=$('#pbar'),plab=$('#plabel');
  var RADIOS=['objetivo','experiencia','inicio','presencial','inversion'];
  function radioOk(n){return !!$('input[name="'+n+'"]:checked',f)}
  var RULES={
    nombre:function(v){v=v.trim();return v.length<5||v.indexOf(' ')<0?'Escribe tu nombre y apellidos.':''},
    telefono:function(v){return /^\+?[0-9 ()\-]{9,18}$/.test(v.trim())?'':'Escribe un teléfono válido, con prefijo si no es de España (ej. +34 600 000 000).'},
    instagram:function(v){return /^@?[A-Za-z0-9._]{2,30}$/.test(v.trim())?'':'Escribe tu usuario de Instagram, por ejemplo @tunombre.'},
    email:function(v){return !v.trim()||/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim())?'':'Revisa el correo: parece incompleto.'},
    objetivo:function(){return radioOk('objetivo')?'':'Elige una opción.'},
    experiencia:function(){return radioOk('experiencia')?'':'Cuéntanos tu punto de partida.'},
    inicio:function(){return radioOk('inicio')?'':'Elige una opción.'},
    presencial:function(){return radioOk('presencial')?'':'Elige una opción.'},
    inversion:function(){return radioOk('inversion')?'':'Elige una opción.'},
    consentimiento:function(){return $('#consentimiento').checked?'':'Necesitamos tu permiso para poder contactarte.'}
  };
  function val(n){var el=f.elements[n];if(!el)return '';if(el.tagName==='SELECT'||el.tagName==='INPUT'||el.tagName==='TEXTAREA')return el.type==='radio'?'':el.value;return ''}
  function setErr(n,m){
    var e=$('#e-'+n);if(e)e.textContent=m;
    var el=RADIOS.indexOf(n)>=0?$('input[name="'+n+'"]',f):f.elements[n];
    if(el)(el.length&&!el.tagName?[].slice.call(el):[el]).forEach(function(x){if(m)x.setAttribute('aria-invalid','true');else x.removeAttribute('aria-invalid')});
    return m
  }
  function check(names){
    var first=null;
    names.forEach(function(n){var m=setErr(n,RULES[n](val(n)));if(m&&!first)first=n});
    if(first){var el=RADIOS.indexOf(first)>=0?$('input[name="'+first+'"]',f):f.elements[first];if(el)el.focus();var sm=$('#summary');sm.hidden=false;sm.className='fmsg bad';sm.textContent='Revisa los campos marcados: algo falta o tiene un error.'}
    else $('#summary').hidden=true;
    return !first
  }
  /* los errores aparecen al salir del campo y se quitan al escribir (nunca al salir, para que el botón no se mueva antes del clic) */
  ['nombre','telefono','instagram'].forEach(function(n){var el=f.elements[n];if(!el)return;
    el.addEventListener('blur',function(){if(el.value){var m=RULES[n](el.value);if(m)setErr(n,m)}});
    var clear=function(){if(el.getAttribute('aria-invalid')&&!RULES[n](el.value))setErr(n,'')};
    el.addEventListener('input',clear);el.addEventListener('change',clear)});
  f.addEventListener('change',function(e){var t=e.target;
    if(RADIOS.indexOf(t.name)>=0)setErr(t.name,'');
    if(t.id==='consentimiento'&&t.checked)setErr('consentimiento','')});
  f.addEventListener('focusin',function(){if(!started){started=true;track('form_start')}});
  function go(n){
    step=n;s1.hidden=n!==1;s2.hidden=n!==2;
    bar.style.transform='scaleX('+(n===1?.5:1)+')';plab.textContent='Paso '+n+' de 2';
    var first=n===1?f.elements.nombre:$('input[name="objetivo"]',f);if(first)first.focus({preventScroll:false});
  }
  $('#next').addEventListener('click',function(){if(check(['nombre','telefono','instagram']))go(2)});
  $('#back').addEventListener('click',function(){go(1)});
  function pick(n){var x=$('input[name="'+n+'"]:checked',f);return x?x.value:''}
  function interes(){
    var sc=0,i=pick('inicio'),p=pick('presencial'),v=pick('inversion'),o=pick('objetivo');
    sc+=i==='Lo antes posible'?2:i==='En 1 a 3 meses'?1:0;
    sc+=p==='Sí, sin problema'?2:p==='Vivo lejos, pero me organizo'?1:0;
    sc+=v==='Tengo presupuesto para empezar'?2:v==='Depende del precio'?1:0;
    sc+=(o==='Trabajar en un salón'||o==='Montar mi propio negocio')?1:0;
    if(p==='No puedo desplazarme')return 'bajo';
    return sc>=5?'alto':sc>=3?'medio':'bajo'
  }
  function summaryText(){
    var ig=f.elements.instagram.value.trim();if(ig&&ig.charAt(0)!=='@')ig='@'+ig;
    return ['Hola Pilar, quiero solicitar plaza en el curso: Inicio en el mundo de las uñas.','Nombre: '+f.elements.nombre.value.trim(),'Teléfono: '+f.elements.telefono.value.trim(),'Instagram: '+ig,
      'Quiero aprender para: '+pick('objetivo'),'Punto de partida: '+pick('experiencia'),'Empezar: '+pick('inicio'),'Presencial en Alcantarilla: '+pick('presencial'),'Inversión: '+pick('inversion')].join('\n')
  }
  function fallback(){
    f.hidden=true;var fb=$('#fallback');fb.hidden=false;$('#fbText').value=summaryText();
    var hd=$('#fbHead');if(hd)hd.focus();
  }
  f.addEventListener('submit',function(ev){
    ev.preventDefault();
    if(step===1){if(check(['nombre','telefono','instagram']))go(2);return}
    if(!check(['nombre','telefono','instagram'].concat(RADIOS,['consentimiento'])))return;
    var thanks=f.getAttribute('data-thanks');
    var bot=f.elements['bot-field'].value||(Date.now()-t0<3500);
    if(bot){location.href=thanks;return}
    var btn=$('#send');btn.disabled=true;btn.textContent='Enviando…';
    var fd=new FormData(f);
    fd.set('form-name','curso');
    fd.set('texto_consentimiento',$('#consentimiento').closest('label').textContent.replace(/\s+/g,' ').trim());
    fd.set('politica_version',f.getAttribute('data-policy'));
    fd.set('interes_estimado',interes());
    fd.set('pagina_origen',location.pathname);
    fd.set('fecha_cliente',new Date().toISOString());
    var ig=f.elements.instagram.value.trim();fd.set('instagram',ig.charAt(0)==='@'?ig:'@'+ig);
    var body=new URLSearchParams();fd.forEach(function(v,k){body.append(k,v)});
    var ctl='AbortController' in window?new AbortController():null;var to=setTimeout(function(){ctl&&ctl.abort()},12000);
    var lv=interes(),ans={objetivo:pick('objetivo'),experiencia:pick('experiencia'),inicio:pick('inicio'),presencial:pick('presencial'),inversion:pick('inversion'),curso:pick('curso')};
    var toDb=rpc('catta_lead',{p:{kind:'curso',name:f.elements.nombre.value.trim(),phone:f.elements.telefono.value.trim(),instagram:fd.get('instagram'),answers:ans,score:lv==='alto'?90:lv==='medio'?60:30,
      newsletter:!!(f.elements.novedades&&f.elements.novedades.checked),consent:true,consent_text:fd.get('texto_consentimiento'),policy_version:fd.get('politica_version')}})
      .then(function(r){if(!r||!r.ok)throw new Error(r&&r.error||'db');return true});
    var toMail=window.__demoRpc?Promise.reject(new Error('demo')):fetch(f.getAttribute('data-post')||'/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:body.toString(),signal:ctl?ctl.signal:undefined})
      .then(function(r){if(!r.ok)throw new Error('http '+r.status);return true});
    try{sessionStorage.setItem('catta-curso',JSON.stringify({name:f.elements.nombre.value.trim(),phone:f.elements.telefono.value.trim(),ig:fd.get('instagram')||'',lv:lv,a:ans}))}catch(e){}
    toMail.catch(function(){});
    toDb.catch(function(){return toMail}).then(function(){clearTimeout(to);track('form_submit');setTimeout(function(){location.href=thanks},400)})
      .catch(function(){clearTimeout(to);btn.disabled=false;btn.textContent='Enviar mi solicitud';fallback()});
  });
  var cp=$('#fbCopy');
  if(cp)cp.addEventListener('click',function(){
    var ta=$('#fbText'),ok=$('#fbOk');
    function done(m){ok.hidden=false;ok.textContent=m}
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(ta.value).then(function(){done('Copiado. Pega el mensaje en el chat con Pilar.')},function(){ta.select();done('Selecciona el texto y cópialo con Ctrl+C o mantén pulsado en el móvil.')})}
    else{ta.select();done('Selecciona el texto y cópialo con Ctrl+C o mantén pulsado en el móvil.')}
  });
  var again=$('#fbBack');if(again)again.addEventListener('click',function(){$('#fallback').hidden=true;f.hidden=false;go(2)});
}

/* ---------- reservas del salón (Baltium Agenda en Supabase: horas libres, reservar y cancelar) ---------- */
var SBU=meta('sb-url'),SBK=meta('sb-key');
function rpc(name,body){
  if(window.__demoRpc)return window.__demoRpc(name,body);
  var ctl='AbortController' in window?new AbortController():null;var to=setTimeout(function(){ctl&&ctl.abort()},10000);
  return fetch(SBU+'/rest/v1/rpc/'+name,{method:'POST',headers:{'Content-Type':'application/json',apikey:SBK,Authorization:'Bearer '+SBK},body:JSON.stringify(body||{}),signal:ctl?ctl.signal:undefined})
    .then(function(r){clearTimeout(to);if(!r.ok)throw new Error('http '+r.status);return r.json()},function(e){clearTimeout(to);throw e})
}
function fmtDay(iso){var p=iso.split('-');var d=new Date(+p[0],+p[1]-1,+p[2]);var t=d.toLocaleDateString('es-ES',{weekday:'long',day:'numeric',month:'long'});return t.charAt(0).toUpperCase()+t.slice(1)}
function hashParams(){var o={};location.hash.replace(/^#/,'').split('&').forEach(function(x){var k=x.split('=');if(k[0])o[k[0]]=decodeURIComponent(k[1]||'')});return o}
function icsHref(title,date,time,mins){
  var s=date.replace(/-/g,'')+'T'+time.replace(':','')+'00';var d=new Date(+date.slice(0,4),+date.slice(5,7)-1,+date.slice(8,10),+time.slice(0,2),+time.slice(3,5)+mins);
  var e=''+d.getFullYear()+('0'+(d.getMonth()+1)).slice(-2)+('0'+d.getDate()).slice(-2)+'T'+('0'+d.getHours()).slice(-2)+('0'+d.getMinutes()).slice(-2)+'00';
  var ics=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//Catta Nails 29//ES','BEGIN:VEVENT','UID:'+s+'@cattanails','DTSTAMP:'+s,'DTSTART;TZID=Europe/Madrid:'+s,'DTEND;TZID=Europe/Madrid:'+e,'SUMMARY:'+title,'LOCATION:Alcantarilla\\, Murcia','END:VEVENT','END:VCALENDAR'].join('\r\n');
  return 'data:text/calendar;charset=utf-8,'+encodeURIComponent(ics)
}
/* ---------- galería del salón: filtro por estilo ---------- */
var gf=$('.gfil'),gl=$('#gal');
if(gf&&gl)gf.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var f=b.getAttribute('data-f'),n=0;
  $$('button',gf).forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false')});
  $$('figure',gl).forEach(function(g){var on=f==='todo'||(' '+g.getAttribute('data-c')+' ').indexOf(' '+f+' ')>=0;g.hidden=!on;if(on)n++});
  var em=$('#galEmpty');if(em)em.hidden=n>0});
/* ---------- comunidad: compartir el curso y lista de próximas fechas ---------- */
var sb=$('#shareBtn');
if(sb)sb.addEventListener('click',function(){var u=location.href.split('#')[0],ok=$('#shareOk'),t=sb.getAttribute('data-text');
  if(navigator.share){navigator.share({title:document.title,text:t,url:u}).catch(function(){})}
  else if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(t+': '+u).then(function(){ok.textContent='Enlace copiado. Pégalo en WhatsApp.'},function(){ok.textContent='Copia este enlace: '+u})}
  else ok.textContent='Copia este enlace: '+u;
  track('compartir_curso')});
var lf=$('#listaForm');
if(lf){var lt0=Date.now();
  var LR={lnombre:function(v){return v.trim().length<2?'Escribe tu nombre.':''},lcontacto:function(v){v=v.trim();return (/^\+?[0-9 ()\-]{9,18}$/.test(v)||/^@?[A-Za-z0-9._]{2,30}$/.test(v))?'':'Escribe un teléfono o tu Instagram con @.'},lconsent:function(){return $('#lconsent').checked?'':'Necesitamos tu permiso para avisarte.'}};
  lf.addEventListener('submit',function(ev){ev.preventDefault();var bad=null;
    ['lnombre','lcontacto','lconsent'].forEach(function(n){var el=$('#'+n),m=LR[n](el.value||'');$('#e-'+n).textContent=m;if(m){el.setAttribute('aria-invalid','true');if(!bad)bad=el}else el.removeAttribute('aria-invalid')});
    if(bad){bad.focus();return}
    var msg=$('#lmsg'),btn=$('#lsend');
    function done(){lf.querySelectorAll('.field,.actions').forEach(function(x){x.hidden=true});msg.hidden=false;msg.className='fmsg';msg.textContent='Listo, '+$('#lnombre').value.trim()+'. Pilar te avisará cuando abra plazas. ';
      var wl=$('a.pill.wa[href^="https://wa.me/"]');if(wl){var b=document.createElement('a');b.className='pill wa solid';b.target='_blank';b.rel='noopener';b.href=wl.href.split('?')[0];
        setWaText(b,'Hola Pilar, me apunté a la lista del próximo curso de uñas.\n👤 '+$('#lnombre').value.trim()+'\n📱 '+$('#lcontacto').value.trim());b.textContent='Avisar a Pilar por WhatsApp';msg.appendChild(document.createElement('br'));msg.appendChild(b)}
      track('lista_submit')}
    if(lf.elements['bot-field'].value||Date.now()-lt0<2500){done();return}
    btn.disabled=true;btn.textContent='Enviando…';
    var fd=new FormData(lf);
    var dbl=rpc('catta_lead',{p:{kind:'lista',name:$('#lnombre').value.trim(),contact:$('#lcontacto').value.trim(),consent:true,newsletter:true,policy_version:lf.getAttribute('data-policy'),consent_text:$('#lconsent').closest('label').textContent.replace(/\s+/g,' ').trim()}})
      .then(function(r){if(!r||!r.ok)throw 0});
    if(window.__demoRpc){dbl.then(done,function(){btn.disabled=false;btn.textContent='Avisadme'});return}fd.set('politica_version',lf.getAttribute('data-policy'));fd.set('texto_consentimiento',$('#lconsent').closest('label').textContent.replace(/\s+/g,' ').trim());fd.set('fecha_cliente',new Date().toISOString());
    var body=new URLSearchParams();fd.forEach(function(v,k){body.append(k,v)});
    var mail=fetch(lf.getAttribute('data-post')||'/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:body.toString()}).then(function(r){if(!r.ok)throw 0});
    dbl.catch(function(){return mail}).then(function(){mail.catch(function(){});done()}).catch(function(){btn.disabled=false;btn.textContent='Avisadme';msg.hidden=false;msg.className='fmsg bad';msg.textContent='No pudimos apuntarte desde aquí. Escríbele a Pilar por Instagram (@catta_nails29) y dile que quieres saber las próximas fechas.'})
  })}
var rf=$('#reservaForm');
if(rf){
  var rt0=Date.now(),rstarted=false,rstep=1,live=false,SVC={},reqId=0;
  var rs1=$('[data-rstep="1"]',rf),rs2=$('[data-rstep="2"]',rf),rbar=$('#rpbar'),rplab=$('#rplabel');
  function pad(n){return (n<10?'0':'')+n}
  function iso(d){return d.getFullYear()+'-'+pad(d.getMonth()+1)+'-'+pad(d.getDate())}
  var today=new Date(),maxd=new Date();maxd.setDate(maxd.getDate()+60);
  var fe=rf.elements.fecha;if(fe){fe.min=iso(today);fe.max=iso(maxd)}
  function rpick(n){var x=$('input[name="'+n+'"]:checked',rf);return x?x.value:''}
  function setLive(on){live=on;$('#horaBox').hidden=!on;$('#franjaBox').hidden=on}
  /* servicios y duraciones desde la agenda; si no hay conexión, se pide solo la franja */
  setLive(false);
  rpc('catta_services').then(function(list){
    if(!list||!list.length)throw new Error('empty');
    list.forEach(function(s){SVC[s.name]=s});
    $$('input[name="servicio"]',rf).forEach(function(r){var s=SVC[r.value];if(s){var l=r.parentNode;l.appendChild(document.createTextNode(' ('+s.duration+' min)'))}});
    setLive(true);loadSlots()
  }).catch(function(){setLive(false)});
  function shortDay(d,i){if(i===0)return 'Hoy';if(i===1)return 'Mañana';var t=d.toLocaleDateString('es-ES',{weekday:'short',day:'numeric'}).replace('.','');return t.charAt(0).toUpperCase()+t.slice(1)}
  /* días rápidos: evita abrir el calendario para lo más habitual */
  var dc=$('#dayChips');
  if(dc&&fe){var hh='';for(var di=0;di<7;di++){var dd=new Date(today.getFullYear(),today.getMonth(),today.getDate()+di);if(dd.getDay()===0)continue;hh+='<button type="button" data-d="'+iso(dd)+'" aria-pressed="false">'+shortDay(dd,di)+'</button>'}
    dc.innerHTML=hh;
    dc.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;fe.value=b.getAttribute('data-d');rerr('fecha','');markDay();loadSlots();upWa()})}
  function markDay(){if(dc)$$('button',dc).forEach(function(b){b.setAttribute('aria-pressed',b.getAttribute('data-d')===fe.value?'true':'false')})}
  /* si el día está lleno, propone las próximas horas libres para no perder la reserva */
  function findNext(sv,d,id){
    var nf=$('#nextFree');if(!nf)return;var p=d.split('-'),base=new Date(+p[0],+p[1]-1,+p[2]),days=[];
    for(var k=1;k<=10;k++){var x=new Date(base.getFullYear(),base.getMonth(),base.getDate()+k);if(x<=maxd)days.push(iso(x))}
    nf.hidden=false;nf.innerHTML='<span class="hint-s">Buscando las próximas horas libres…</span>';
    Promise.all(days.map(function(x){return rpc('catta_slots',{p_service:sv.id,p_date:x}).then(function(h){return {d:x,h:h||[]}},function(){return {d:x,h:[]}})})).then(function(res){
      if(id!==reqId)return;var out=[];res.forEach(function(r){if(out.length<4&&r.h.length)out.push(r)});
      if(!out.length){nf.innerHTML='<span class="hint-s">No vemos horas libres en los próximos días. Escríbele a Pilar con el enlace de abajo y te busca hueco.</span>';return}
      nf.innerHTML='<span class="hint-s">Próximas horas libres:</span><div class="days">'+out.map(function(r){return '<button type="button" data-d="'+r.d+'" data-h="'+r.h[0]+'">'+fmtDay(r.d).replace(/ de \w+$/,'')+' · '+r.h[0]+'</button>'}).join('')+'</div>'
    })
  }
  var nfb=$('#nextFree');if(nfb)nfb.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;fe.value=b.getAttribute('data-d');markDay();loadSlots(b.getAttribute('data-h'));upWa()});
  /* salida por WhatsApp con lo ya elegido */
  function upWa(){var w=$('#waAlt');if(!w||!w.getAttribute('data-wa'))return;var m='Hola Pilar, quiero reservar una cita y no encuentro hora en la web.';if(rpick('servicio'))m+=' Servicio: '+rpick('servicio')+'.';if(fe.value)m+=' Día que me viene bien: '+fmtDay(fe.value)+'.';var n=rf.elements.nota.value.trim();if(n)m+=' Diseño: '+n+'.';w.href='https://wa.me/'+w.getAttribute('data-wa')+'?text='+encodeURIComponent(m)}
  /* llega desde la galería con un diseño elegido */
  var hp0=hashParams(),preH=hp0.h||'';
  var REF=(/[?&]ref=([A-Za-z0-9]{3,12})/.exec(location.search)||[])[1]||hp0.r||'';try{if(REF)sessionStorage.setItem('catta-ref',REF);else REF=sessionStorage.getItem('catta-ref')||''}catch(e){}
  REF=String(REF).toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,12);
  if(REF){var sd0=$('.side p');if(sd0){var rn=document.createElement('p');rn.className='picked';rn.textContent='Vienes de parte de una amiga: cuando vengas a tu cita, ella suma un sello en su tarjeta Catta.';sd0.parentNode.insertBefore(rn,sd0.nextSibling)}}
  if(hp0.s){var rs0=$$('input[name="servicio"]',rf).filter(function(x){return x.value===hp0.s})[0];if(rs0)rs0.checked=true}
  if(hp0.f&&fe&&/^\d{4}-\d{2}-\d{2}$/.test(hp0.f)){fe.value=hp0.f;setTimeout(markDay,0)}
  if(hp0.d){rf.elements.nota.value='Diseño de la web: '+hp0.d.slice(0,80);if(!hp0.s){var rd=$('input[name="servicio"][value="Manos semipermanente"]',rf);if(rd)rd.checked=true}
    var sd=$('.side p');if(sd){var tg=document.createElement('p');tg.className='picked';tg.textContent='Diseño elegido: '+hp0.d.slice(0,80);sd.parentNode.insertBefore(tg,sd.nextSibling)}}
  function loadSlots(pre){
    if(!pre&&preH){pre=preH;preH=''}
    var nf0=$('#nextFree');if(nf0){nf0.hidden=true;nf0.innerHTML=''}
    if(!live)return;
    var box=$('#slots'),sv=SVC[rpick('servicio')],d=fe.value,id=++reqId;
    $('#rhora').value='';
    if(!sv||!d){box.innerHTML='<span class="hint-s" id="slotsMsg">Elige servicio y día para ver las horas libres.</span>';return}
    if(RR.fecha()){box.innerHTML='<span class="hint-s">'+RR.fecha()+'</span>';return}
    box.innerHTML='<span class="hint-s">Buscando horas libres…</span>';
    rpc('catta_slots',{p_service:sv.id,p_date:d}).then(function(h){
      if(id!==reqId)return;
      if(!h.length){box.innerHTML='<span class="hint-s">No quedan horas libres ese día.</span>';findNext(sv,d,id);return}
      box.innerHTML=h.map(function(t){return '<label><input type="radio" name="hora" value="'+t+'"'+(t===pre?' checked':'')+'> '+t+'</label>'}).join('')
    }).catch(function(){if(id===reqId){setLive(false)}})
  }
  var RR={
    servicio:function(){return rpick('servicio')?'':'Elige un servicio.'},
    fecha:function(){var v=fe.value;if(!v)return 'Elige un día.';if(v<iso(today))return 'Elige un día a partir de hoy.';if(v>iso(maxd))return 'Elige un día dentro de los próximos 60 días.';return ''},
    hora:function(){return rpick('hora')?'':'Elige una hora libre.'},
    franja:function(){return rpick('franja')?'':'Elige una franja.'},
    nombre:function(v){return v.trim().length<2?'Escribe tu nombre.':''},
    telefono:function(v){return /^\+?[0-9 ()\-]{9,18}$/.test(v.trim())?'':'Escribe un teléfono válido, con prefijo si no es de España (ej. +34 600 000 000).'},
    consentimiento:function(){return $('#rconsentimiento').checked?'':'Necesitamos tu permiso para poder contactarte.'}
  };
  var RRAD=['servicio','franja','hora'];
  function rid(n){return n==='nombre'||n==='telefono'||n==='consentimiento'?'r'+n:n}
  function rval(n){var el=rf.elements[n];return el&&el.value!==undefined&&!el.length?el.value:''}
  function rerr(n,m){
    var e=$('#e-'+rid(n));if(e)e.textContent=m;
    var el=RRAD.indexOf(n)>=0?$('input[name="'+n+'"]',rf):$('#'+rid(n));
    if(el){if(m)el.setAttribute('aria-invalid','true');else el.removeAttribute('aria-invalid')}
    return m
  }
  function rcheck(names){
    var first=null;
    names.forEach(function(n){var m=rerr(n,RR[n](rval(n)));if(m&&!first)first=n});
    var sm=$('#rsummary');
    if(first){var el=RRAD.indexOf(first)>=0?$('input[name="'+first+'"]',rf):$('#'+rid(first));if(el)el.focus();sm.hidden=false;sm.textContent='Revisa los campos marcados: algo falta o tiene un error.'}
    else sm.hidden=true;
    return !first
  }
  ['telefono','nombre'].forEach(function(n){var el=$('#'+rid(n));if(!el)return;
    el.addEventListener('blur',function(){if(el.value){var m=RR[n](el.value);if(m)rerr(n,m)}});
    el.addEventListener('input',function(){if(el.getAttribute('aria-invalid')&&!RR[n](el.value))rerr(n,'')})});
  if(fe)fe.addEventListener('change',function(){if(!RR.fecha())rerr('fecha','');markDay();loadSlots();upWa()});
  rf.addEventListener('change',function(e){if(e.target.name==='servicio')upWa()});rf.elements.nota.addEventListener('input',upWa);
  rf.addEventListener('change',function(e){var t=e.target;if(RRAD.indexOf(t.name)>=0)rerr(t.name,'');if(t.name==='servicio')loadSlots();if(t.id==='rconsentimiento'&&t.checked)rerr('consentimiento','')});
  rf.addEventListener('focusin',function(){if(!rstarted){rstarted=true;track('reserva_start')}});
  function s1names(){return ['servicio','fecha',live?'hora':'franja']}
  function rgo(n){rstep=n;rs1.hidden=n!==1;rs2.hidden=n!==2;rbar.style.transform='scaleX('+(n===1?.5:1)+')';rplab.textContent='Paso '+n+' de 2';
    if(n===2)$('#rsum').textContent=rpick('servicio')+', '+fmtDay(fe.value)+(live?', a las '+rpick('hora'):', '+rpick('franja').toLowerCase());
    var first=n===1?$('input[name="servicio"]',rf):$('#rnombre');if(first)first.focus()}
  $('#rnext').addEventListener('click',function(){if(rcheck(s1names()))rgo(2)});
  $('#rback').addEventListener('click',function(){rgo(1)});
  function fdate(v){var p=v.split('-');return p[2]+'/'+p[1]+'/'+p[0]}
  function rsummary(code){
    var L=['Hola Pilar, quiero reservar una cita.'+(code?' Código: '+code:''),'Servicio: '+rpick('servicio'),'Día: '+fdate(fe.value),live?'Hora: '+rpick('hora'):'Franja: '+rpick('franja'),'Nombre: '+rval('nombre').trim(),'Teléfono: '+rval('telefono').trim()];
    if(rf.elements.nota.value.trim())L.push('Diseño: '+rf.elements.nota.value.trim());
    return L.join('\n')
  }
  function newCode(){var a='ABCDEFGHJKLMNPQRSTUVWXYZ23456789',o='CN-';var r=new Uint8Array(4);(window.crypto||{getRandomValues:function(x){for(var i=0;i<x.length;i++)x[i]=Math.random()*256}}).getRandomValues(r);for(var i=0;i<4;i++)o+=a.charAt(r[i]%a.length);return o}
  function fail(code){var btn=$('#rsend');btn.disabled=false;btn.textContent=live?'Reservar mi hora':'Pedir mi cita';rf.hidden=true;var fb=$('#rfallback');fb.hidden=false;$('#rfbText').value=rsummary(code);var hd=$('#rfbHead');if(hd)hd.focus()}
  var ERR={slot_unavailable:'Esa hora acaba de ocuparse. Elige otra, por favor.',too_many:'Has hecho demasiados intentos. Prueba más tarde o escribe a Pilar.',limit_active:'Ya tienes 2 citas pendientes. Cancela una o escribe a Pilar si necesitas más.',bad_phone:'Revisa el teléfono.',bad_name:'Revisa tu nombre.',no_consent:'Necesitamos tu permiso para poder reservar.',closed:'Las reservas en línea están cerradas ahora mismo.',bad_service:'Elige un servicio.',bad_input:'Revisa el día y la hora.'};
  function netlify(extra){
    var fd=new FormData(rf);fd.set('form-name','reserva');
    fd.set('texto_consentimiento',$('#rconsentimiento').closest('label').textContent.replace(/\s+/g,' ').trim());
    fd.set('politica_version',rf.getAttribute('data-policy'));fd.set('pagina_origen',location.pathname);fd.set('fecha_cliente',new Date().toISOString());
    for(var k in extra)fd.set(k,extra[k]);
    var body=new URLSearchParams();fd.forEach(function(v,k){body.append(k,v)});
    var ctl='AbortController' in window?new AbortController():null;var to=setTimeout(function(){ctl&&ctl.abort()},12000);
    return fetch(rf.getAttribute('data-post')||'/',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded'},body:body.toString(),signal:ctl?ctl.signal:undefined}).then(function(r){clearTimeout(to);if(!r.ok)throw new Error('http '+r.status)})
  }
  rf.addEventListener('submit',function(ev){
    ev.preventDefault();
    if(rstep===1){if(rcheck(s1names()))rgo(2);return}
    if(!rcheck(s1names().concat(['nombre','telefono','consentimiento'])))return;
    var thanks=rf.getAttribute('data-thanks');
    var bot=rf.elements['bot-field'].value||(Date.now()-rt0<3500);
    if(bot){location.href=thanks;return}
    var btn=$('#rsend');btn.disabled=true;btn.textContent='Reservando…';
    if(live){
      var sv=SVC[rpick('servicio')],hora=rpick('hora');
      rpc('catta_book',{p:{service_id:sv.id,date:fe.value,time:hora,name:rval('nombre').trim(),phone:rval('telefono').trim(),consent:true,note:rf.elements.nota.value,first_time:rpick('cliente'),
        ref:REF,policy_version:rf.getAttribute('data-policy'),consent_text:$('#rconsentimiento').closest('label').textContent.replace(/\s+/g,' ').trim()}})
      .then(function(r){
        if(!r.ok){btn.disabled=false;btn.textContent='Reservar mi hora';
          var sm=$('#rsummary');sm.hidden=false;sm.textContent=ERR[r.error]||'No pudimos completar la reserva. Inténtalo de nuevo o escribe a Pilar.';
          if(r.error==='slot_unavailable'||r.error==='bad_input'){rgo(1);loadSlots()}
          return}
        track('reserva_submit');try{if(r.card)sessionStorage.setItem('catta-card',r.card)}catch(e){}
        $('#rcodigo').value=r.code;$('#rhora').value=r.date+' '+r.time;
        keepLast({code:r.code,name:rval('nombre').trim(),phone:rval('telefono').trim(),service:r.service,date:r.date,time:r.time,note:rf.elements.nota.value.trim()});
        var go=function(){location.href=thanks+'#c='+encodeURIComponent(r.code)+'&t='+encodeURIComponent(r.token)};
        /* aviso a Pilar por correo (Netlify Forms); si falla, la cita ya está en la agenda */
        Promise.race([netlify({codigo:r.code,hora_reservada:r.date+' '+r.time,servicio:r.service}).catch(function(){}),new Promise(function(x){setTimeout(x,2500)})]).then(go)
      }).catch(function(){fail(null)});
    }else{
      var code=newCode();$('#rcodigo').value=code;
      keepLast({code:code,name:rval('nombre').trim(),phone:rval('telefono').trim(),service:rpick('servicio'),date:fe.value,franja:rpick('franja'),note:rf.elements.nota.value.trim()});
      netlify({}).then(function(){track('reserva_submit');location.href=thanks+'?c='+encodeURIComponent(code)}).catch(function(){fail(code)})
    }
  });
  var rcp=$('#rfbCopy');
  if(rcp)rcp.addEventListener('click',function(){
    var ta=$('#rfbText'),ok=$('#rfbOk');
    function done(m){ok.hidden=false;ok.textContent=m}
    if(navigator.clipboard&&navigator.clipboard.writeText){navigator.clipboard.writeText(ta.value).then(function(){done('Copiado. Pega el mensaje en el chat con Pilar.')},function(){ta.select();done('Selecciona el texto y cópialo con Ctrl+C o mantén pulsado en el móvil.')})}
    else{ta.select();done('Selecciona el texto y cópialo con Ctrl+C o mantén pulsado en el móvil.')}
  });
  var rag=$('#rfbBack');if(rag)rag.addEventListener('click',function(){$('#rfallback').hidden=true;rf.hidden=false;rgo(2)});
}

/* ---------- aviso a Pilar por WhatsApp: el mensaje sale ya escrito con todo el resumen ---------- */
function keepLast(o){try{sessionStorage.setItem('catta-last',JSON.stringify(o))}catch(e){}}
function getLast(k){try{return JSON.parse(sessionStorage.getItem(k)||'null')}catch(e){return null}}
function setWaText(el,txt){if(!el)return;el.href=el.href.split('?')[0]+'?text='+encodeURIComponent(txt)}
function bookMsg(o){var L=['Hola Pilar, acabo de reservar en la web:','👤 '+(o.name||''),'💅 '+(o.service||''),'📅 '+(o.date?fmtDay(o.date):'')+(o.time?' a las '+o.time:o.franja?' · '+o.franja+' (pendiente de confirmar hora)':'')];
  if(o.note)L.push('✨ '+o.note);if(o.phone)L.push('📱 '+o.phone);if(o.code)L.push('Código: '+o.code);return L.join('\n')}
var thw=$('#thWa');
if(thw){var cs=getLast('catta-curso');if(cs){var LV={alto:'Quiero empezar pronto',medio:'Me interesa',bajo:'Me estoy informando'};
  var M=['Hola Pilar, acabo de pedir plaza en el curso de uñas:','👤 '+cs.name,'📱 '+cs.phone+(cs.ig?' · '+cs.ig:'')];
  [['objetivo','Para qué'],['experiencia','Experiencia'],['inicio','Cuándo empezar'],['presencial','Puedo ir'],['inversion','Inversión']].forEach(function(q){if(cs.a&&cs.a[q[0]])M.push('• '+q[1]+': '+cs.a[q[0]])});
  M.push('Me gustaría recibir más información.');setWaText($('#thWaBtn'),M.join('\n'));thw.hidden=false;var tn=$('#thName');if(tn)tn.textContent=cs.name.split(' ')[0]}}
/* ---------- página de reserva enviada ---------- */
var okc=$('#okCode');
if(okc){
  var hp=hashParams(),mm=/[?&]c=(CN-[A-Z0-9]{4})/.exec(location.search),code=hp.c||(mm&&mm[1]);
  if(code){okc.hidden=false;$('#okCodeV').textContent=code}
  if(hp.c&&hp.t){
    rpc('catta_get',{p_code:hp.c,p_token:hp.t}).then(function(r){
      if(!r.ok)return;
      var oe=$('#okEye');if(oe)oe.textContent='Cita confirmada';$('#okH').innerHTML='Tu hora está <em>reservada.</em>';
      $('#okMsg').textContent='Guarda este código. Puedes cancelar o cambiar tu cita desde el botón de abajo.';
      var d=$('#okDet');d.hidden=false;d.textContent=r.service+' · '+fmtDay(r.date)+' · '+r.time;
      var mg=$('#okManage');mg.hidden=false;mg.href=mg.getAttribute('href').split('#')[0]+'#c='+encodeURIComponent(hp.c)+'&t='+encodeURIComponent(hp.t);
      var ic=$('#okIcs');ic.hidden=false;ic.href=icsHref('Cita en Catta Nails 29 · '+r.service,r.date,r.time,60);ic.setAttribute('download','cita-catta-nails.ics');
      var cd=null;try{cd=sessionStorage.getItem('catta-card')}catch(e){}var ck=$('#okCard');if(ck&&cd){ck.href=cd;ck.hidden=false}
      var ls=getLast('catta-last');if(!ls||ls.code!==hp.c)ls={code:hp.c};ls.service=r.service;ls.date=r.date;ls.time=r.time;setWaText($('#okWa'),bookMsg(ls));
    }).catch(function(){});
  }else if(code){var l2=getLast('catta-last');setWaText($('#okWa'),l2&&l2.code===code?bookMsg(l2):'Hola Pilar, acabo de pedir una cita en la web. Mi código es '+code+'.')}
  if(code){var l0=getLast('catta-last');if(l0&&l0.code===code)setWaText($('#okWa'),bookMsg(l0))}
}

/* ---------- gestionar mi cita: ver y cancelar (libera la hora) ---------- */
var mg=$('#mgWrap');
if(mg){
  var P=hashParams();
  function show(ids){['mgCancel','mgBook','mgWa','mgIg','mgConfirm'].forEach(function(i){var e=$('#'+i);if(e)e.hidden=ids.indexOf(i)<0});var c=$('#mgConfirm');if(c)c.style.display=ids.indexOf('mgConfirm')>=0?'flex':'none'}
  function say(h,m){$('#mgH').innerHTML=h;$('#mgMsg').textContent=m||''}
  show([]);
  if(!P.c||!P.t){say('No encontramos <em>tu cita.</em>','Abre el enlace que te dimos al reservar. Si lo perdiste, escribe a Pilar.');show(['mgWa','mgIg','mgBook'])}
  else rpc('catta_get',{p_code:P.c,p_token:P.t}).then(function(r){
    if(!r.ok){say('No encontramos <em>tu cita.</em>','Revisa que el enlace esté completo.');show(['mgWa','mgIg','mgBook']);return}
    var d=$('#mgDet');d.hidden=false;d.textContent=r.service+' · '+fmtDay(r.date)+' · '+r.time;
    if(r.status==='cancelada'){say('Tu cita está <em>cancelada.</em>','La hora ya quedó libre. Si quieres, reserva otra.');show(['mgBook']);return}
    if(r.status!=='pendiente'&&r.status!=='confirmada'){say('Esta cita <em>ya no está activa.</em>','');show(['mgBook']);return}
    if(r.can_cancel){say('Tu cita <em>está reservada.</em>','Puedes cancelarla hasta '+r.cancel_limit_hours+' horas antes. Al cancelar, la hora queda libre para otra persona. Para cambiarla, cancela y reserva otra hora.');show(['mgCancel'])}
    else{say('Ya no puedes cancelar <em>en línea.</em>','Faltan menos de '+r.cancel_limit_hours+' horas para tu cita. Escribe a Pilar y lo resolvéis.');show(['mgWa','mgIg'])}
  }).catch(function(){say('No pudimos <em>cargar tu cita.</em>','Revisa tu conexión e inténtalo de nuevo, o escribe a Pilar.');show(['mgWa','mgIg'])});
  $('#mgCancel').addEventListener('click',function(){show(['mgConfirm']);$('#mgNo').focus()});
  $('#mgNo').addEventListener('click',function(){show(['mgCancel']);$('#mgCancel').focus()});
  $('#mgYes').addEventListener('click',function(){
    $('#mgYes').disabled=true;
    rpc('catta_cancel',{p_code:P.c,p_token:P.t}).then(function(r){
      $('#mgYes').disabled=false;
      if(r.ok){track('reserva_cancel');say('Cita <em>cancelada.</em>','La hora ya está libre. Gracias por avisar. Cuando quieras, reserva otra.');$('#mgDet').hidden=true;show(['mgBook'])}
      else if(r.error==='too_late'){say('Ya no puedes cancelar <em>en línea.</em>','Faltan menos de '+r.cancel_limit_hours+' horas. Escribe a Pilar.');show(['mgWa','mgIg'])}
      else if(r.error==='not_active'){say('Esta cita <em>ya estaba cancelada.</em>','');show(['mgBook'])}
      else{say('No pudimos <em>cancelarla.</em>','Inténtalo de nuevo o escribe a Pilar.');show(['mgCancel','mgWa','mgIg'])}
    }).catch(function(){$('#mgYes').disabled=false;say('No pudimos <em>cancelarla.</em>','Revisa tu conexión e inténtalo de nuevo.');show(['mgCancel','mgIg'])})
  });
}

/* ---------- analítica con consentimiento (se activa solo si hay ID en <meta name="ga-id">) ---------- */
var GA=meta('ga-id');
function track(name){if(window.dataLayer&&window.__cattaGA)window.dataLayer.push({event:name})}
document.addEventListener('click',function(e){var a=e.target.closest('[data-evt]');if(a)track(a.getAttribute('data-evt'))});
if(GA){
  /* Guía de cookies de la AEPD: nada de analítica antes de aceptar, aceptar y rechazar con el mismo peso,
     retirar el permiso tan fácil como darlo (enlace «Configurar cookies» en el pie) y volver a preguntar a los 24 meses. */
  var KEY='catta-consent',MAXAGE=730*864e5,saved=null;
  try{var raw=JSON.parse(localStorage.getItem(KEY)||'null');if(raw&&raw.v&&raw.t&&Date.now()-raw.t<MAXAGE)saved=raw.v}catch(e){}
  window.dataLayer=window.dataLayer||[];window.gtag=function(){window.dataLayer.push(arguments)};
  window.gtag('consent','default',{ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied',analytics_storage:'denied'});
  var load=function(){
    if(window.__cattaGA)return;
    window.gtag('consent','update',{analytics_storage:'granted'});
    var s=document.createElement('script');s.async=true;
    if(/^GTM-/.test(GA)){window.dataLayer.push({'gtm.start':Date.now(),event:'gtm.js'});s.src='https://www.googletagmanager.com/gtm.js?id='+encodeURIComponent(GA)}
    else{s.src='https://www.googletagmanager.com/gtag/js?id='+encodeURIComponent(GA);window.gtag('js',new Date());window.gtag('config',GA,{anonymize_ip:true})}
    document.head.appendChild(s);window.__cattaGA=true};
  var wipe=function(){
    var host=location.hostname,doms=['',host,'.'+host,'.'+host.split('.').slice(-2).join('.')];
    document.cookie.split(';').forEach(function(c){var n=c.split('=')[0].trim();if(/^_ga|^_gid$|^_gat/.test(n))doms.forEach(function(d){document.cookie=n+'=; Max-Age=0; path=/'+(d?'; domain='+d:'')})})};
  var ban=$('#consent');
  var decide=function(v){var was=saved;saved=v;try{localStorage.setItem(KEY,JSON.stringify({v:v,t:Date.now()}))}catch(e){}if(ban)ban.hidden=true;
    if(v==='granted')load();else if(was==='granted'||window.__cattaGA){window.gtag('consent','update',{analytics_storage:'denied'});wipe();location.reload()}};
  if(ban){$('#cAcc').addEventListener('click',function(){decide('granted')});$('#cRej').addEventListener('click',function(){decide('denied')})}
  if(saved==='granted')load();else if(!saved&&ban)ban.hidden=false;
  $$('[data-cookies]').forEach(function(a){a.addEventListener('click',function(e){e.preventDefault();if(ban){ban.hidden=false;var b=$('#cAcc');if(b)b.focus()}})});
}
$$('[data-year]').forEach(function(n){n.textContent=new Date().getFullYear()});
/* ---------- contenido editable desde el panel (si falla, la web se queda con los textos originales) ---------- */
rpc('catta_content').then(function(r){
  if(!r||!r.c)return;var c=r.c;
  $$('[data-k]').forEach(function(el){var v=c[el.getAttribute('data-k')];if(typeof v==='string'&&v.trim()){el.textContent=v.trim();el.hidden=false}});
  if(r.wa&&/^\d{9,15}$/.test(r.wa))$$('a[href^="https://wa.me/"]').forEach(function(a){a.href=a.href.replace(/wa\.me\/\d+/,'wa.me/'+r.wa)});
  var gal=$('#gal');if(!gal)return;
  var hid=Array.isArray(c['gal.ocultar'])?c['gal.ocultar']:[];
  $$('figure',gal).forEach(function(fg){var s=$('strong',fg);if(s&&hid.indexOf(s.textContent)>=0)fg.remove()});
  var ex=Array.isArray(c['gal.extra'])?c['gal.extra']:[],ok=(SBU||'').replace(/\/$/,'')+'/storage/v1/object/public/media/';
  var tpl=$('figure a',gal),book=tpl?tpl.getAttribute('href').split('#')[0]:'reservar.html';
  ex.slice(0,40).forEach(function(g){if(!g||typeof g.url!=='string'||!(g.url.indexOf(ok)===0||(window.__demoRpc&&/^data:image\//.test(g.url))))return;
    var nm=String(g.nombre||'Diseño').slice(0,40),fg=document.createElement('figure');fg.setAttribute('data-c',String(g.estilos||'').replace(/[^a-z ]/g,''));
    var im=document.createElement('img');im.src=g.url;im.alt=nm;im.loading='lazy';im.width=560;im.height=700;
    var cap=document.createElement('figcaption'),st=document.createElement('strong');st.textContent=nm;
    var a=document.createElement('a');a.className='pill solid';a.href=book+'#d='+encodeURIComponent(nm);a.setAttribute('data-evt','diseno_click');a.textContent='Quiero este';
    cap.appendChild(st);cap.appendChild(a);fg.appendChild(im);fg.appendChild(cap);gal.insertBefore(fg,gal.firstChild)});
}).catch(function(){});

/* ---------- inicio: próximas horas libres en el hero (si la agenda no responde, queda el enlace normal) ---------- */
var hs=$('#heroSlots');
if(hs){
  var hbk=($('.hsc .pill.solid')||{}).getAttribute?$('.hsc .pill.solid').getAttribute('href'):'reservar';
  var pd=function(n){return (n<10?'0':'')+n},isoD=function(d){return d.getFullYear()+'-'+pd(d.getMonth()+1)+'-'+pd(d.getDate())};
  rpc('catta_services').then(function(list){
    var sv=(list||[]).filter(function(x){return x.name==='Manos semipermanente'})[0]||(list||[])[0];if(!sv)throw new Error('sin servicios');
    var t=new Date(),days=[];for(var k=0;k<8;k++){var x=new Date(t.getFullYear(),t.getMonth(),t.getDate()+k);if(x.getDay()!==0)days.push(isoD(x))}
    return Promise.all(days.map(function(d){return rpc('catta_slots',{p_service:sv.id,p_date:d}).then(function(h){return {d:d,h:h||[]}},function(){return {d:d,h:[]}})})).then(function(res){
      var out=[];res.forEach(function(r){r.h.slice(0,2).forEach(function(h){if(out.length<4)out.push({d:r.d,h:h})})});
      if(!out.length)return;
      var td=isoD(t),tm=isoD(new Date(t.getFullYear(),t.getMonth(),t.getDate()+1));
      var lab=function(d){if(d===td)return 'Hoy';if(d===tm)return 'Mañana';var p=d.split('-'),x=new Date(+p[0],+p[1]-1,+p[2]),s=x.toLocaleDateString('es-ES',{weekday:'short',day:'numeric'}).replace('.','');return s.charAt(0).toUpperCase()+s.slice(1)};
      $('.days',hs).innerHTML=out.map(function(o){return '<a href="'+hbk+'#s='+encodeURIComponent(sv.name)+'&f='+o.d+'&h='+encodeURIComponent(o.h)+'" data-evt="reserva_click">'+lab(o.d)+', '+o.h+'</a>'}).join('')+'<a class="more" href="'+hbk+'" data-evt="reserva_click">Más horas</a>';
      $('p',hs).textContent='Próximas horas libres para manos';
    });
  }).catch(function(){});
}

/* ---------- formación: el botón de cada curso deja el curso marcado en el formulario ---------- */
$$('[data-curso]').forEach(function(b){b.addEventListener('click',function(){var v=b.getAttribute('data-curso');$$('input[name="curso"]').forEach(function(r){r.checked=r.value===v})})});

/* ---------- vídeo de Soft Gel: solo se descarga al tocarlo ---------- */
$$('.tvid').forEach(function(b){b.addEventListener('click',function(){
  var v=document.createElement('video');v.src=b.getAttribute('data-src');v.poster=b.getAttribute('data-poster');v.muted=true;v.loop=true;v.playsInline=true;v.setAttribute('playsinline','');v.controls=true;v.autoplay=!reduce;
  v.setAttribute('aria-label','Vídeo de uñas Soft Gel');var box=b.parentNode;box.classList.add('playing');box.appendChild(v);b.remove();if(!reduce){var p=v.play();if(p&&p.catch)p.catch(function(){})}
})});

/* ---------- tarjeta Catta (sellos y amigas) ---------- */
var cw=$('#cardWrap');
if(cw){
  var tk=(hashParams().t||'').toLowerCase();
  var fail0=function(){cw.innerHTML='<h1>No encontramos <em>tu tarjeta.</em></h1><p>Abre el enlace exacto que te envió Pilar por WhatsApp o pídeselo de nuevo.</p>'};
  if(!/^[0-9a-f]{32}$/.test(tk))fail0();
  else rpc('catta_card',{p_token:tk}).then(function(c){
    if(!c||!c.ok)return fail0();
    var m=c.meta||5,n=c.sellos||0,full=Math.min(n,m),bk=meta('book-url')||'reservar';
    var st='';for(var i=0;i<m;i++)st+='<li class="'+(i<full?'on':'')+'"><span>'+(i+1)+'</span></li>';
    var share='Te recomiendo a Pilar de Catta Nails 29 (uñas en Alcantarilla). Reserva tu cita con mi enlace: '+c.enlace;
    cw.innerHTML='<h1>Hola, '+esc(c.nombre)+'. <em>Esta es tu tarjeta.</em></h1>'+
      '<div class="ccard"><div class="ccard-top"><span class="ccard-brand">CATTA <small>Nails 29</small></span><span class="ccard-n">'+n+'/'+m+'</span></div><ol class="stamps" aria-label="'+n+' sellos de '+m+'">'+st+'</ol>'+
      '<p class="ccard-p">'+(n>=m?'¡Tarjeta completa! Te has ganado '+esc(c.premio)+'. Díselo a Pilar en tu próxima cita.':'Te faltan '+(m-n)+' para '+esc(c.premio)+'.')+'</p></div>'+
      '<div class="ctas" style="justify-content:center"><a class="pill solid" href="'+bk+'" data-evt="reserva_click">Reservar mi próxima cita</a></div>'+
      (c.referidos?'<section class="refbox"><h2>Trae a una amiga <em>y suma un sello.</em></h2><p>Cuando una amiga reserva con tu enlace y viene a su cita, sumas un sello. Tu código es <b>'+esc(c.codigo)+'</b>.</p>'+
        '<div class="ctas" style="justify-content:center"><a class="pill wa" href="https://wa.me/?text='+encodeURIComponent(share)+'" target="_blank" rel="noopener" data-evt="ref_share">Enviar mi enlace por WhatsApp</a><button type="button" class="pill" id="cpRef">Copiar enlace</button></div><p class="hint-c" id="cpOk" role="status"></p></section>':'')+
      '<p class="cstats">'+(+c.visitas)+' visita(s) · '+(+c.amigas)+' amiga(s) traída(s)'+(c.proxima?' · próxima cita: '+esc(fmtDay(c.proxima.slice(0,10)))+' a las '+esc(c.proxima.slice(11)):'')+'</p>';
    var cp=$('#cpRef');if(cp)cp.onclick=function(){var ok=$('#cpOk');(navigator.clipboard?navigator.clipboard.writeText(c.enlace):Promise.reject()).then(function(){ok.textContent='Enlace copiado.'},function(){ok.textContent=c.enlace})};
  }).catch(fail0);
}

/* ---------- text reveal: los titulares se revelan palabra a palabra al entrar en pantalla ---------- */
if(!reduce&&'IntersectionObserver' in window){
  var tio=new IntersectionObserver(function(es){es.forEach(function(e){if(e.isIntersecting){e.target.classList.add('tr-in');tio.unobserve(e.target)}})},{rootMargin:'0px 0px -12% 0px'});
  $$('main h2').forEach(function(h){if(h.getBoundingClientRect().top<innerHeight*.9||h.closest('.hsc'))return;var k=0;
    (function walk(n){[].slice.call(n.childNodes).forEach(function(c){if(c.nodeType===3){var f=document.createDocumentFragment();c.textContent.split(/(\s+)/).forEach(function(w){if(!w)return;if(/^\s+$/.test(w)){f.appendChild(document.createTextNode(w));return}
      var sp=document.createElement('span');sp.className='tw';sp.style.transitionDelay=(k++*55)+'ms';sp.textContent=w;f.appendChild(sp)});c.parentNode.replaceChild(f,c)}else if(c.nodeType===1)walk(c)})})(h);
    h.classList.add('tr');tio.observe(h)});
}

/* ---------- ink fill: la tinta del botón nace desde donde entra el puntero ---------- */
$$('.pill.solid,.pill.wa,.gal .pill,.hslots a').forEach(function(b){b.classList.add('ink');
  var set=function(e){var r=b.getBoundingClientRect();b.style.setProperty('--ix',(e.clientX-r.left)+'px');b.style.setProperty('--iy',(e.clientY-r.top)+'px')};
  b.addEventListener('pointerenter',set);b.addEventListener('pointerleave',set)});

/* ---------- todo se mueve con el scroll: hero, mazos de técnicas, galería, collage y carril de clases ---------- */
var clamp=function(v,a,b){return Math.max(a,Math.min(b,v))};
var wide=matchMedia('(min-width:900px)');
/* progreso 0..1 de un elemento: fijado (sticky) o mientras cruza la pantalla */
function pinP(sec){var r=sec.getBoundingClientRect(),t=sec.offsetHeight-innerHeight;return t>0?clamp(-r.top/t,0,1):0}
function passP(el){var r=el.getBoundingClientRect();return clamp((innerHeight-r.top)/(innerHeight+r.height),0,1)}
/* ---------- técnicas rápidas: carrusel que se desliza, con flechas ---------- */
(function(){var tr=$('#tzsTrack');if(!tr)return;
  $$('.tzs-b').forEach(function(b){b.addEventListener('click',function(){var c=tr.querySelector('.tz');tr.scrollBy({left:(+b.dataset.d)*(c?c.offsetWidth+16:300),behavior:reduce?'auto':'smooth'})})});
  tr.addEventListener('keydown',function(e){if(e.key==='ArrowRight'||e.key==='ArrowLeft'){e.preventDefault();tr.scrollBy({left:(e.key==='ArrowRight'?1:-1)*(tr.querySelector('.tz').offsetWidth+16),behavior:'smooth'})}})})();

/* ---------- hero con scroll: el vídeo avanza con el desplazamiento (hscVid), 4 capítulos de texto, puntos y barra ---------- */
var hsc=$('#hsc'),hVid=$('#hscVid'),hV=$('#hscV'),hChs=$$('.hsc-ch'),hDots=$$('#hscDots b'),hHint=$('#hscHint'),hBar=$('#hscBar'),hDur=0,hCur=0,hTgt=0,hRun=false;
if(hsc&&hVid){
  if(reduce){hVid.loop=true;hVid.setAttribute('autoplay','');var pl=hVid.play&&hVid.play();if(pl&&pl.catch)pl.catch(function(){});hChs[0].style.opacity=1}
  else{hVid.addEventListener('loadedmetadata',function(){hDur=hVid.duration||10;frame()});if(hVid.readyState>=1){hDur=hVid.duration||10}}}
function hLoop(){hRun=false;if(!hDur)return;hCur+=(hTgt-hCur)*.18;
  if(Math.abs(hTgt-hCur)>.004){if(Math.abs(hVid.currentTime-hCur)>.02&&!hVid.seeking)hVid.currentTime=hCur;hRun=true;requestAnimationFrame(hLoop)}
  else if(!hVid.seeking)hVid.currentTime=hTgt}
function heroFrame(){
  if(!hsc||!hVid||reduce)return;
  var sp=pinP(hsc);hTgt=sp*(hDur||10)*.985;
  hV.style.transform='scale('+(1+sp*.12).toFixed(4)+') translate3d(0,'+(-sp*2).toFixed(2)+'%,0)';
  var n=hChs.length,seg=1/n,act=Math.min(n-1,Math.floor(sp/seg));
  hChs.forEach(function(c,i){var m=(i+.5)*seg,d=(sp-m)/(seg*.5),a=1-Math.abs(d)*1.15;a=clamp(a*1.6,0,1);
    if(i===0&&sp<seg*.5)a=1;if(i===n-1&&sp>m)a=1;
    c.style.opacity=a.toFixed(3);c.style.transform='translate3d(0,'+(d*36).toFixed(1)+'px,0)';c.style.pointerEvents=a>.6?'auto':'none';c.classList.toggle('on',a>.6);
    hDots[i].className=i===act?'on':''});
  hHint.style.opacity=sp<.04?1:0;hBar.style.transform='scaleX('+sp.toFixed(4)+')';
  if(!hRun&&hDur){hRun=true;requestAnimationFrame(hLoop)}}
var decks=$$('.tec-ph').filter(function(ph){return $$('img.tp',ph).length>1});
decks.forEach(function(ph){ph.classList.add('deck');ph._m=null;
  var cs=$$('img.tp',ph),n=cs.length,x0=0,y0=0,base=0,dn=false,mv=false;
  ph.setAttribute('tabindex','0');ph.setAttribute('role','group');ph.setAttribute('aria-label','Fotos: desliza hacia los lados para ver todas');
  var dots=document.createElement('div');dots.className='deck-dots';
  dots.innerHTML=cs.map(function(_,i){return '<button type="button" aria-label="Ver foto '+(i+1)+' de '+n+'"></button>'}).join('');ph.appendChild(dots);
  var bt=$$('button',dots);
  function cur(){return ph._m!==null?ph._m:null}
  function set(v,snap){ph._m=clamp(v,0,n-1);ph.classList.add('used');ph.classList.toggle('snap',!!snap);frame();if(snap)setTimeout(function(){ph.classList.remove('snap')},420)}
  bt.forEach(function(b,i){b.addEventListener('click',function(e){e.stopPropagation();set(i,true)})});
  function idxNow(){if(ph._m!==null)return Math.round(ph._m);var p=passP(ph);return Math.round(clamp((p-.2)/.6,0,1)*(n-1))}
  ph.addEventListener('keydown',function(e){if(e.key==='ArrowRight'){e.preventDefault();set(idxNow()+1,true)}else if(e.key==='ArrowLeft'){e.preventDefault();set(idxNow()-1,true)}});
  ph.addEventListener('pointerdown',function(e){if(e.target.closest('.tvid,.deck-dots'))return;dn=true;mv=false;x0=e.clientX;y0=e.clientY;base=ph._m!==null?ph._m:idxNow()});
  ph.addEventListener('pointermove',function(e){if(!dn)return;var dx=e.clientX-x0,dy=e.clientY-y0;if(!mv){if(Math.abs(dx)<8)return;if(Math.abs(dy)>Math.abs(dx)){dn=false;return}mv=true;try{ph.setPointerCapture(e.pointerId)}catch(_){}}
    set(base-dx/(ph.offsetWidth*.55),false)});
  function end(){if(!dn)return;dn=false;if(mv){set(Math.round(ph._m),true)}mv=false}
  ph.addEventListener('pointerup',end);ph.addEventListener('pointercancel',end);
  ph.addEventListener('click',function(e){if(mv)e.preventDefault()},true);
});
var gal=$('#gal'),pars=$$('[data-par]'),hrz=$('.hrz'),trk=$('.hrz-track'),bar=$('#hrzBar');
function frame(){
  heroFrame();
  decks.forEach(function(ph){var cs=$$('img.tp',ph),n=cs.length,p=passP(ph),f=ph._m!==null?ph._m:clamp((p-.2)/.6,0,1)*(n-1),rr=ph.getBoundingClientRect(),dir=(rr.left+rr.width/2<innerWidth/2||!wide.matches)?1:-1;
    cs.forEach(function(c,i){var d=i-f;if(d<0){c.style.transform='translate3d('+(d*120*dir)+'%,'+(d*20)+'%,0) rotate('+(d*24*dir)+'deg)';c.style.opacity=clamp(1+d*1.2,0,1)}
      else{c.style.transform='translate3d('+(d*16)+'px,'+(d*12)+'px,0) rotate('+(d*5)+'deg) scale('+(1-d*.05)+')';c.style.opacity=1}c.style.zIndex=String(20-Math.round(Math.abs(d)*3))});var di=Math.round(f);$$('.deck-dots button',ph).forEach(function(b,i){b.classList.toggle('on',i===di)})});
  if(gal&&wide.matches){var r=gal.getBoundingClientRect(),c=clamp((r.top+r.height/2-innerHeight/2)/innerHeight,-1,1),k=0;
    $$('figure',gal).forEach(function(fg){if(fg.hidden)return;var col=k++%3;fg.style.translate='0 '+(col===1?c*70:col===2?c*-40:c*20)+'px'})}
  pars.forEach(function(el){var r=el.getBoundingClientRect(),c=r.top+r.height/2-innerHeight/2;el.style.transform='translate3d(0,'+(c*(+el.dataset.par))+'px,0)'});
  if(hrz&&trk){var p2=pinP(hrz),mx=trk.scrollWidth-innerWidth+40;trk.style.transform='translate3d('+(-p2*Math.max(0,mx))+'px,0,0)';if(bar)bar.style.transform='scaleX('+p2+')'}
}
if(!reduce){var tick=false;addEventListener('scroll',function(){if(!tick){tick=true;requestAnimationFrame(function(){tick=false;frame()})}},{passive:true});addEventListener('resize',frame);frame();
  if(hrz&&trk){var setH=function(){hrz.style.height=(innerHeight+Math.max(0,trk.scrollWidth-innerWidth+40))+'px';frame()};setH();addEventListener('resize',setH);addEventListener('load',setH)}}
else document.documentElement.classList.add('rm');

/* ---------- microinteracción: corazón para guardar diseños favoritos y reservar con ellos ---------- */
var FK='catta-favs',favs=[];try{favs=JSON.parse(localStorage.getItem(FK))||[]}catch(e){}
function favUI(){$$('.fav').forEach(function(b){b.setAttribute('aria-pressed',favs.indexOf(b.dataset.fav)>=0?'true':'false')});
  var fb=$('#favBar');if(!fb)return;fb.hidden=!favs.length;$('#favTxt').textContent=favs.length===1?'Guardaste 1 diseño.':'Guardaste '+favs.length+' diseños.';
  var g=$('#favGo');g.href=g.getAttribute('href').split('#')[0]+'#d='+encodeURIComponent(favs.join(', ').slice(0,80))}
$$('.fav').forEach(function(b){b.addEventListener('click',function(){var n=b.dataset.fav,i=favs.indexOf(n);if(i>=0)favs.splice(i,1);else{favs.push(n);b.classList.remove('pop');void b.offsetWidth;b.classList.add('pop')}
  try{localStorage.setItem(FK,JSON.stringify(favs))}catch(e){}favUI();track('favorito')})});
favUI();
/* ---------- asistente de chat (responde dudas, ayuda a reservar y deriva a Pilar) ---------- */
(function(){
if(/\/admin/.test(location.pathname)||$('#cw'))return;
var FN=(SBU||'').replace(/\/$/,'')+'/functions/v1/catta-chat',KEY='catta-chat-v1',st={sid:'',msgs:[],open:false,cfg:null,bk:{}},busy=false;
try{var sv=JSON.parse(sessionStorage.getItem(KEY)||'{}');if(sv.sid){st.sid=sv.sid;st.msgs=sv.msgs||[]}}catch(e){}
if(!st.sid)st.sid=(window.crypto&&crypto.randomUUID?crypto.randomUUID():String(Date.now())+Math.random().toString(16).slice(2)).replace(/[^a-z0-9-]/gi,'').slice(0,40);
function save(){try{sessionStorage.setItem(KEY,JSON.stringify({sid:st.sid,msgs:st.msgs.slice(-30)}))}catch(e){}}
var pageUrl=function(n,d){return meta(n)||d};
var root=document.createElement('div');root.id='cw';
root.innerHTML='<button type="button" class="cw-fab" id="cwFab" aria-label="Abrir el chat de Catta Nails" aria-expanded="false"><svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20.5l1.5-4.6A8 8 0 1 1 21 12z"/><path d="M8.5 11.5h.01M12 11.5h.01M15.5 11.5h.01"/></svg><span>¿Te ayudo?</span></button>'+
'<div class="cw-nudge" id="cwNudge" hidden>Hola, ¿quieres reservar o te cuento de los cursos?<button type="button" aria-label="Cerrar aviso">✕</button></div>'+
'<section class="cw-panel" id="cwPanel" role="dialog" aria-label="Chat con el asistente de Catta Nails" hidden><header><div class="cw-av" aria-hidden="true">C</div><div><b>Asistente de Catta Nails</b><small>Reserva y dudas, al momento</small></div><button type="button" class="cw-x" id="cwX" aria-label="Cerrar el chat">✕</button></header>'+
'<div class="cw-log" id="cwLog" aria-live="polite"></div><div class="cw-chips" id="cwChips"></div>'+
'<form class="cw-in" id="cwForm" autocomplete="off"><input id="cwIn" maxlength="500" placeholder="Escribe tu pregunta…" aria-label="Tu mensaje"><button class="cw-send" aria-label="Enviar"><svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg></button></form>'+
'<p class="cw-note">No escribas datos personales aquí. Guardamos la conversación 90 días para atenderte mejor. <a href="'+esc(pageUrl('legal-url','/aviso-legal-privacidad'))+'">Privacidad</a></p></section>';
document.body.appendChild(root);
var fab=$('#cwFab'),panel=$('#cwPanel'),log=$('#cwLog'),chips=$('#cwChips'),inp=$('#cwIn'),nudge=$('#cwNudge');
function demoReply(b){if(b.mode==='init')return Promise.resolve({enabled:true,saludo:'Hola, ¿en qué te ayudo? (vista de ejemplo)'});var t=(b.text||'').toLowerCase(),cur=/curso|formaci|aprender|clase/.test(t),pr=/precio|cuest|cuanto/.test(t);return Promise.resolve({reply:cur?'Pilar da dos cursos presenciales en Alcantarilla: uno para empezar desde cero y otro de perfeccionamiento. Te dejo el acceso a la información.':pr?'El precio depende del diseño y Pilar te lo confirma antes de empezar. ¿Reservamos?':'Te ayudo a reservar tu cita aquí mismo. Elige el servicio y te enseño las horas libres.',actions:[cur?{t:'curso',label:'Quiero información del curso'}:{t:'book',label:'Reservar mi cita'}],ai:false})}
function post(b){b.sid=st.sid;if(!SBU)return demoReply(b);return fetch(FN,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}).then(function(r){if(!r.ok)throw new Error('http');return r.json()})}
function scroll(){log.scrollTop=log.scrollHeight}
function add(role,html,plain){var d=document.createElement('div');d.className='cw-m '+role;d.innerHTML=html;log.appendChild(d);scroll();if(plain!=null){st.msgs.push({r:role==='u'?'u':'b',t:plain});save()}return d}
function say(t){return add('b','<p>'+esc(t)+'</p>',t)}
function mine(t){return add('u','<p>'+esc(t)+'</p>',t)}
function typing(){return add('b t','<i></i><i></i><i></i>')}
function evt(e){try{rpc('catta_chat_event',{p_sid:st.sid,p_ev:e}).catch(function(){})}catch(x){}}
function setChips(list){chips.innerHTML='';list.forEach(function(c){var b=document.createElement('button');b.type='button';b.textContent=c[0];b.addEventListener('click',c[1]);chips.appendChild(b)});setTimeout(scroll,40)}
function home(){setChips([['Reservar cita',startBook],['Ver cursos',function(){ask('Quiero información de los cursos')}],['Horarios',function(){ask('¿Qué horario tenéis?')}],['Técnicas',function(){ask('¿Qué técnicas hacéis?')}]]);setTimeout(scroll,40)}
function actions(list){(list||[]).slice(0,3).forEach(function(a){
  var d=document.createElement('div');d.className='cw-act';
  var b=document.createElement('a');b.className='pill solid';b.textContent=a.label||'Abrir';
  if(a.t==='book'){b.href='#';b.addEventListener('click',function(e){e.preventDefault();startBook()})}
  else if(a.t==='curso'){b.href=pageUrl('formacion-url','/formacion')+'#solicitar';b.addEventListener('click',function(){evt('curso')})}
  else if(a.t==='wa'){b.className='pill wa solid';b.href=a.href||'#';b.target='_blank';b.rel='noopener';b.addEventListener('click',function(){evt('wa');track('wa_click')})}
  else{b.href=a.href||'#';if(/^https?:/.test(b.href)&&b.href.indexOf(location.origin)!==0){b.target='_blank';b.rel='noopener'}}
  d.appendChild(b);log.appendChild(d)});scroll()}
function ask(t){if(busy||!t)return;t=t.trim().slice(0,500);if(!t)return;mine(t);inp.value='';busy=true;var ty=typing();
  var hist=st.msgs.slice(-9,-1);
  post({text:t,history:hist}).then(function(r){ty.remove();say(r.reply||'Cuéntame un poco más.');actions(r.actions);if((r.actions||[]).some(function(a){return a.t==='wa'}))evt('wa')})
  .catch(function(){ty.remove();say('Ahora no puedo responder. Escribe a Pilar y te atiende ella.');var w=document.querySelector('a[href^="https://wa.me/"]');actions([{t:'wa',label:'Hablar con Pilar por WhatsApp',href:w?w.href:'https://ig.me/m/catta_nails29'}])})
  .then(function(){busy=false})}
/* ---- reserva dentro del chat (la agenda real; el servidor decide qué horas hay) ---- */
var pd=function(n){return (n<10?'0':'')+n},isoD=function(d){return d.getFullYear()+'-'+pd(d.getMonth()+1)+'-'+pd(d.getDate())};
function startBook(){mine('Quiero reservar una cita');var ty=typing();evt('book_start');
  rpc('catta_services').then(function(list){ty.remove();list=list||[];
    if(!list.length){say('Ahora mismo las reservas en línea están pausadas. Escribe a Pilar y te busca hueco.');return}
    say('Perfecto. ¿Qué te quieres hacer?');
    setChips(list.slice(0,8).map(function(s){return [s.name,function(){pickSvc(s)}]}))}).catch(function(){ty.remove();say('No consigo ver la agenda ahora. Puedes reservar en la página de reservas.');actions([{t:'link',label:'Ir a reservar',href:pageUrl('book-url','/reservar')}])})}
function pickSvc(s){mine(s.name);st.bk={svc:s};var ty=typing(),days=[],t=new Date();for(var i=0;i<12;i++){var d=new Date(t.getFullYear(),t.getMonth(),t.getDate()+i);days.push(isoD(d))}
  Promise.all(days.map(function(x){return rpc('catta_slots',{p_service:s.id,p_date:x}).then(function(h){return {d:x,h:h||[]}},function(){return {d:x,h:[]}})})).then(function(res){ty.remove();
    var ok=res.filter(function(x){return x.h.length});
    if(!ok.length){say('No veo horas libres en los próximos días para eso. Pilar te busca hueco por WhatsApp.');setChips([]);actions([{t:'wa',label:'Hablar con Pilar por WhatsApp',href:(document.querySelector('a[href^="https://wa.me/"]')||{}).href||'https://ig.me/m/catta_nails29'}]);return}
    st.bk.days=ok;say('Estos son los próximos días con hueco. ¿Cuál te viene bien?');
    setChips(ok.slice(0,6).map(function(x){var p=x.d.split('-'),dt=new Date(+p[0],+p[1]-1,+p[2]);var l=dt.toLocaleDateString('es-ES',{weekday:'short',day:'numeric',month:'short'});return [l.charAt(0).toUpperCase()+l.slice(1)+' · '+x.h.length+' h',function(){pickDay(x)}]}))})}
function pickDay(x){mine(fmtDay(x.d));st.bk.date=x.d;say('Estas son las horas libres:');
  setChips(x.h.slice(0,12).map(function(h){var hh=typeof h==='string'?h:(h.time||h.hora||String(h));return [hh,function(){pickHour(hh)}]}))}
function pickHour(h){mine(h);st.bk.time=h;setChips([]);
  var f=document.createElement('form');f.className='cw-bk';f.innerHTML='<p><b>'+esc(st.bk.svc.name)+'</b><br>'+esc(fmtDay(st.bk.date))+' · '+esc(h)+'</p><label>Tu nombre<input name="n" required maxlength="80" autocomplete="name"></label><label>Tu teléfono<input name="t" required inputmode="tel" maxlength="20" autocomplete="tel"></label><label class="chk"><input type="checkbox" name="c" required> <span>Acepto que Catta Nails use mis datos para gestionar mi cita (<a href="'+esc(pageUrl('legal-url','/aviso-legal-privacidad'))+'" target="_blank" rel="noopener">política de privacidad</a>).</span></label><p class="cw-err" hidden></p><button class="pill solid">Confirmar mi cita</button>';
  var w=document.createElement('div');w.className='cw-m b form';w.appendChild(f);log.appendChild(w);scroll();f.elements.n.focus();
  f.addEventListener('submit',function(ev){ev.preventDefault();var er=$('.cw-err',f),bt=$('button',f);
    if(!/^[+\d][\d\s().-]{7,18}$/.test(f.elements.t.value.trim())){er.hidden=false;er.textContent='Revisa el teléfono (con prefijo si es de fuera de España).';return}
    bt.disabled=true;bt.textContent='Reservando…';var ref='';try{ref=sessionStorage.getItem('catta-ref')||''}catch(e){}
    rpc('catta_book',{p:{service_id:st.bk.svc.id,date:st.bk.date,time:st.bk.time,name:f.elements.n.value.trim(),phone:f.elements.t.value.trim(),consent:true,note:'Reservada desde el chat de la web',ref:ref,policy_version:meta('policy-v')||'v1-2026-11',consent_text:f.querySelector('.chk').textContent.replace(/\s+/g,' ').trim()}})
    .then(function(r){
      if(!r||!r.ok){bt.disabled=false;bt.textContent='Confirmar mi cita';er.hidden=false;er.textContent=(r&&r.error==='slot_unavailable')?'Esa hora acaba de ocuparse. Elige otra.':'No pudimos completar la reserva. Inténtalo otra vez o escribe a Pilar.';if(r&&r.error==='slot_unavailable')pickSvc(st.bk.svc);return}
      w.remove();evt('book');track('reserva_submit');try{if(r.card)sessionStorage.setItem('catta-card',r.card)}catch(e){}
      if(typeof netlify==='function')netlify({codigo:r.code,hora_reservada:r.date+' '+r.time,servicio:r.service}).catch(function(){});
      say('¡Listo! Tu cita está reservada: '+r.service+', '+fmtDay(r.date)+' a las '+r.time+'. Tu código es '+r.code+'.');
      actions([{t:'link',label:'Ver o cambiar mi cita',href:pageUrl('manage-url','/mi-cita')+'#c='+encodeURIComponent(r.code)+'&t='+encodeURIComponent(r.token)},r.card&&/^https?:/.test(r.card)?{t:'link',label:'Mi tarjeta de sellos',href:r.card}:null].filter(Boolean));
      st.bk={};home()}).catch(function(){bt.disabled=false;bt.textContent='Confirmar mi cita';er.hidden=false;er.textContent='No pudimos conectar. Inténtalo otra vez o escribe a Pilar.'})})}
/* ---- abrir / cerrar ---- */
function open(){st.open=true;panel.hidden=false;fab.setAttribute('aria-expanded','true');nudge.hidden=true;root.classList.add('on');
  if(!log.childElementCount){
    if(st.msgs.length)st.msgs.forEach(function(m){add(m.r==='u'?'u':'b','<p>'+esc(m.t)+'</p>')});
    else{post({mode:'init'}).then(function(c){st.cfg=c;if(c&&c.enabled===false){say('El asistente está descansando. Escribe a Pilar y te atiende ella.');return}say(c.saludo||'Hola, ¿en qué te ayudo?')}).catch(function(){say('Hola, soy el asistente de Catta Nails. ¿Reservamos tu cita o te cuento de los cursos?')})}
    home()}
  setTimeout(function(){inp.focus({preventScroll:true})},50);track('chat_open')}
function close(){st.open=false;panel.hidden=true;fab.setAttribute('aria-expanded','false');root.classList.remove('on');fab.focus()}
fab.addEventListener('click',function(){st.open?close():open()});$('#cwX').addEventListener('click',close);
addEventListener('keydown',function(e){if(e.key==='Escape'&&st.open)close()});
$('#cwForm').addEventListener('submit',function(e){e.preventDefault();ask(inp.value)});
$('button',nudge).addEventListener('click',function(){nudge.hidden=true;try{sessionStorage.setItem('catta-nudge','1')}catch(e){}});
nudge.addEventListener('click',function(e){if(e.target.tagName!=='BUTTON')open()});
try{if(!sessionStorage.getItem('catta-nudge')&&!/reservar|reserva-enviada|gracias|mi-cita|tarjeta/.test(location.pathname)){setTimeout(function(){if(!st.open){nudge.hidden=false;sessionStorage.setItem('catta-nudge','1')}},15000)}}catch(e){}
})();

})();
