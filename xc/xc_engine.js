/* ===== XC: conclusions & forecast tab for older dashboards (scoped) ===== */
function pct1x(a,b){return f1(a/b*100)+'%';}
function cagrx(a,b,n){return (Math.pow(b/a,1/n)-1)*100;}
function Fx(d){return d===0?f0:d===2?f2:f1;}
var P=document.getElementById('panel-xc'),drawnX=false;(function(){var P=document.getElementById('panel-xc');if(!P)return;var M=P.parentElement;var F=[].slice.call(M.children).filter(function(c){return c.tagName==='FOOTER'})[0];if(F&&(F.compareDocumentPosition(P)&4))M.insertBefore(P,F);})();
function q(id){return document.getElementById(id);}
function drawConclX(){var h=q('xc-concl');h.innerHTML='';X.con.forEach(function(c,i){h.appendChild(el('div',{cls:'concl'},'<div class="cn">'+(i+1)+'</div><div><h4>'+esc(c.h)+'</h4><div class="cg"><div><b>עובדות</b><ul>'+c.f.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')+'</ul></div><div><b>פרשנות</b><p>'+esc(c.i)+'</p></div><div><b>סיכון</b><p>'+esc(c.r)+'</p></div></div></div>'));});MV.rows(h);}
function drawHiddenX(){var h=q('xc-hidden');if(!h)return;h.innerHTML='';X.hidden.forEach(function(x,i){h.appendChild(el('div',{cls:'card'},'<h5>'+(i+1)+'. '+esc(x.h)+'</h5><p><b>עובדה:</b> '+esc(x.f)+'</p><p><b>פרשנות:</b> '+esc(x.i)+'</p><p><b>סיכון:</b> '+esc(x.r)+'</p>'));});MV.rows(h);}
function drawLinksX(){var host=q('xc-links');if(!host)return;var keys=[];X.links.forEach(function(l){if(keys.indexOf(l.s)<0)keys.push(l.s);});var sel=new Sel(keys.length,draw);
 function draw(){var h=q('xc-flt');h.innerHTML='';h.appendChild(el('span',{cls:'lab'},'שוק'));keys.forEach(function(k,i){var b=el('button',{cls:'chip','aria-pressed':String(sel.on!==null&&sel.has(i))},esc(k));if(sel.on!==null&&!sel.has(i))b.classList.add('off');b.onclick=function(){sel.click(i);};h.appendChild(b);});var a=el('button',{cls:'chip','aria-pressed':String(sel.on===null)},'הכול');a.onclick=function(){sel.reset();};h.appendChild(a);
  var rows=X.links.filter(function(l){return sel.has(keys.indexOf(l.s));});
  table(host,[{h:'שוק',key:'s',fmt:function(v,r){return r.href?'<a class="stag" href="'+r.href+'">'+esc(v)+'</a>':esc(v);}},{h:'סוג',key:'t'},{h:'הקשר',key:'d'},{h:'למה זה חשוב',key:'w'}],rows,{s:'סך הקשרים',t:'',d:rows.length+' מתוך '+X.links.length,w:''});}
 draw();}
var fcK=0,selFC=new Sel(4,drawFCX);
function projx(base,g){var o=[],v=base;g.forEach(function(x){v=v*(1+x/100);o.push(Math.round(v*10)/10);});return o;}
function drawFCX(){var m=X.fc[fcK],n=m.labels.length,last=m.v[n-1],fy=m.fy||['2027','2028','2029'];
 var pad=function(arr){var o=[];for(var i=0;i<n-1;i++)o.push(null);o.push(last);return o.concat(arr);};
 var S=[{n:'בפועל',c:'#d9dee6',v:m.v.concat(fy.map(function(){return null;}))},{n:'תרחיש חיובי',c:'#9bd65f',v:pad(projx(last,m.g.bull))},{n:'תרחיש בסיס',c:'#9fd6f0',v:pad(projx(last,m.g.base))},{n:'תרחיש שלילי',c:'#e5566a',v:pad(projx(last,m.g.bear))}];
 legend(q('xc-lgfc'),S,selFC);lineChart(q('xc-chfc'),{labels:m.labels.concat(fy),series:S,sel:selFC,noTot:true,fmt:Fx(m.axdec||0)});
 var d=m.dec==null?0:m.dec,rows=['bull','base','bear'].map(function(k,i){var p=projx(last,m.g[k]);return {n:['חיובי','בסיס','שלילי'][i],a:p[0],b:p[1],c:p[2],g:cagrx(last,p[2],3)};});
 var hist=m.histFrom!=null?cagrx(m.v[m.histFrom],m.v[m.histTo],m.histTo-m.histFrom):null;
 table(q('xc-tbfc'),[{h:'תרחיש · '+m.n,key:'n'},{h:fy[0],key:'a',num:true,fmt:Fx(d)},{h:fy[1],key:'b',num:true,fmt:Fx(d)},{h:fy[2],key:'c',num:true,fmt:Fx(d)},{h:'קצב שנתי',key:'g',num:true,fmt:function(v){return v==null?'—':f1(v)+'%';}}],rows,{n:'בסיס: '+m.labels[n-1]+' = '+Fx(d)(last)+' '+(m.unit||''),a:null,b:null,c:null,g:hist},{sort:false});
 q('xc-tbfc').appendChild(el('div',{cls:'note'},(hist!=null?'שורת הסיכום: קצב שנתי בפועל '+m.labels[m.histFrom]+'–'+m.labels[m.histTo]+' ('+f1(hist)+'%), להשוואה. ':'')+(m.note||'')+' 🟠 אומדן.'));}
function drawRestX(){
 (function(){var h=q('xc-segfc');h.innerHTML='';X.fc.forEach(function(m,i){var b=el('button',{'aria-pressed':String(i===fcK)},esc(m.short||m.n));b.onclick=function(){fcK=i;h.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',String(x===b));});drawFCX();};h.appendChild(b);});})();
 table(q('xc-tbfca'),[{h:'תרחיש',key:'s'},{h:'הנחות',key:'a'},{h:'מה זה עושה',key:'m'}],X.fca,{s:'סך: 3 תרחישים',a:X.probs,m:''},{sort:false});
 var rr=X.risk.map(function(r){return {k:r.k,n:r.n,p:r.p,i:r.i,s:r.p*r.i/100,d:r.d,w:r.w};}),nr=rr.filter(function(r){return r.k==='סיכון';}).length;
 table(q('xc-risk'),[{h:'סוג',key:'k'},{h:'אירוע',key:'n'},{h:'הסתברות ל-3 שנים',key:'p',num:true,fmt:function(v){return f0(v)+'%';}},{h:'השפעה 1–5',key:'i',num:true,fmt:function(v){return v%1?f1(v):f0(v);}},{h:'ציון',key:'s',num:true,fmt:f2},{h:'מה זה עושה',key:'d'},{h:'מה לעקוב',key:'w'}],rr,{k:'סך: '+rr.length,n:nr+' סיכונים, '+(rr.length-nr)+' סיכויים',p:sum(rr.map(function(r){return r.p;}))/rr.length,i:sum(rr.map(function(r){return r.i;}))/rr.length,s:sum(rr.map(function(r){return r.s;}))/rr.length,d:'שורת הסיכום: ממוצע (הסתברויות לא מצטברות)',w:''});
 table(q('xc-plan'),[{h:'שנה',key:'y'},{h:'למי',key:'w'},{h:'מה לעשות',key:'a'},{h:'מדד הצלחה',key:'k'}],X.plan,{y:'סך: '+X.plan.length+' צעדים',w:'',a:'פרשנות 🟠',k:''},{sort:false});
 table(q('xc-gaps'),[{h:'מה חסר',key:'g'},{h:'למה זה חשוב',key:'w'},{h:'איפה להשיג',key:'s'}],X.gaps,{g:'סך: '+X.gaps.length+' פערים',w:'',s:''},{sort:false});
 var ok=X.audit.filter(function(c){return /מאומת/.test(c.r)&&!/לא אומת/.test(c.r);}).length;
 table(q('xc-audit'),[{h:'מה נבדק',key:'w'},{h:'סוג המידע',key:'t'},{h:'מקור ואיך',key:'h'},{h:'סטטוס',key:'r'}],X.audit,{w:'סך: '+X.audit.length+' בדיקות',t:'',h:ok+' מאומתות',r:''},{sort:false});}
function drawAllX(){if(!drawnX){drawnX=true;onResize(function(){if(!P.hidden)drawFCX();});drawConclX();drawHiddenX();drawLinksX();drawRestX();}drawFCX();}
/* ---- tab wiring: works with any tablist; hides the page's own main content while open ---- */
(function(){var tl=document.querySelector('.top [role=tablist], .top .tabs, [role=tablist]');if(!tl||!P)return;
 var proto=tl.querySelector('[role=tab]');var btn=document.createElement('button');btn.type='button';btn.className=proto?proto.className.replace(/\b(active|on|is-active)\b/g,''):'tab';btn.setAttribute('role','tab');btn.id='tab-xc';btn.setAttribute('aria-controls','panel-xc');btn.setAttribute('aria-selected','false');btn.textContent='מסקנות ותחזית';btn.title='מסקנות, תחזית ותוכנית ל-3 שנים';tl.appendChild(btn);var TOP=tl.closest('.top')||tl.parentElement;var row=tl.parentElement;var hOf=function(){return Math.round(row.getBoundingClientRect().height)};var wraps=function(){var cs=[].slice.call(row.children).filter(function(c){return c.offsetParent});if(cs.length<2)return false;var t0=Math.round(cs[0].getBoundingClientRect().top),b0=0;var tops=cs.map(function(c){var r=c.getBoundingClientRect();return Math.round(r.top+r.height/2)});return Math.max.apply(null,tops)-Math.min.apply(null,tops)>12};var fit=function(){TOP.classList.remove('xc-tight');btn.textContent='מסקנות ותחזית';if(innerWidth<821||!wraps())return;btn.textContent='מסקנות';if(!wraps())return;btn.textContent='מסקנות ותחזית';TOP.classList.add('xc-tight');if(!wraps())return;btn.textContent='מסקנות';};fit();var rz=0;addEventListener('resize',function(){clearTimeout(rz);rz=setTimeout(fit,150)});
 var others=[].slice.call(tl.querySelectorAll('[role=tab]')).filter(function(b){return b!==btn;});var main=P.parentNode,saved=[],selPrev=null;
 function open(){if(!P.hidden)return;saved=[];[].slice.call(main.children).forEach(function(e){if(e!==P&&!e.hidden){e.hidden=true;saved.push(e);}});
  [].slice.call(document.querySelectorAll('nav.lk')).forEach(function(n){if(!n.hidden){n.hidden=true;saved.push(n);}});
  selPrev=others.filter(function(b){return b.getAttribute('aria-selected')==='true';})[0];others.forEach(function(b){b.setAttribute('aria-selected','false');b.classList.remove('active','on','is-active');});
  P.hidden=false;btn.setAttribute('aria-selected','true');btn.classList.add('active');drawAllX();window.scrollTo(0,0);try{history.replaceState(null,'','#xc');}catch(e){}}
 function close(){if(P.hidden)return;P.hidden=true;btn.setAttribute('aria-selected','false');btn.classList.remove('active');saved.forEach(function(e){e.hidden=false;});saved=[];if(selPrev)selPrev.setAttribute('aria-selected','true');}
 btn.addEventListener('click',open);
 others.forEach(function(b){b.addEventListener('click',function(){close();},true);});
 document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var h=a.getAttribute('href');if(h.length<2)return;
  if(P.contains(a)){e.preventDefault();e.stopPropagation();var t=document.querySelector(h);if(t){var top=(document.getElementById('top')||document.querySelector('.top'));var y=t.getBoundingClientRect().top+scrollY-(top?top.offsetHeight:0)-8;window.scrollTo({top:y,behavior:MV.calm()?'auto':'smooth'});}return;}
  if(!P.hidden&&!P.contains(a))close();},true);
 if(location.hash==='#xc'||/[?&]tab=xc\b/.test(location.search))open();
 window.__XC={open:open,close:close};})();
