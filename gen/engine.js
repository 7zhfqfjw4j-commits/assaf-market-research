/* ===================== GENERIC SECTOR ENGINE v1 (Assaf Market Research) ===================== */
var G=%%CFG%%;
function pct1(a,b){return f1(a/b*100)+'%';}
function sgn(v){return v==null?'—':(v>=0?'+':'−')+f1(Math.abs(v))+'%';}
function sgv(v,d){return v==null?'—':(v>=0?'':'−')+(d===0?f0:d===2?f2:f1)(Math.abs(v));}
function cagr(a,b,n){return (Math.pow(b/a,1/n)-1)*100;}
function F(d){return d===0?f0:d===2?f2:f1;}
function blocksOf(n){if(n<=7)return [[0,n]];var h=Math.ceil(n/2);return [[0,h],[h,n]];}
var CH={};

/* ---------- KPIs ---------- */
kpis($('#kpiM'),G.kpis);

/* ---------- section renderers ---------- */
function rChart(s){var sel=new Sel(s.series.length,draw);if(s.sel)sel.on=s.sel.slice();CH[s.id]={s:s,sel:sel};
 function draw(){legend($('#lg-'+s.id),s.series,sel);lineChart($('#ch-'+s.id),{labels:s.labels,series:s.series,stacked:s.kind==='stack',sel:sel,trend:s.trend!==false,trendSkipLast:!!s.partialLast,fmt:F(s.axdec==null?0:s.axdec),noTot:s.kind!=='stack'&&!s.sumable,totLabel:s.totLabel});}
 draw();onResize(draw);
 var d=s.dec==null?1:s.dec,f=F(d),host=$('#tb-'+s.id),mode=s.table||'stock';if(mode==='none')return;
 var showT=s.kind==='stack'||s.sumable;
 var cols=[{h:s.first||'שנה',key:'y'}].concat(s.series.map(function(x,i){return {h:x.n,key:'s'+i,num:true,fmt:function(v,r){if(v==null)return '<span class="na">—</span>';if(r&&r._tot)return r._fmt(v);return (mode==='flow'?sgv(v,d):f(v))+(showT&&r.t&&r.pos&&s.series.length>1?'<small>'+pc(v,r.t)+'</small>':'');}};}));
 if(showT)cols.push({h:s.totName||'סך',key:'t',num:true,fmt:function(v,r){if(v==null)return '—';if(r&&r._tot)return r._fmt(v);return mode==='flow'?sgv(v,d):f(v);}});
 var rows=s.labels.map(function(l,j){var r={y:l},t=0,any=false;s.series.forEach(function(x,i){r['s'+i]=x.v[j];if(x.v[j]!=null){t+=x.v[j];any=true;}});r.t=any?Math.round(t*1000)/1000:null;r.pos=s.series.every(function(x){return x.v[j]==null||x.v[j]>=0;});return r;}).filter(function(r){return s.series.some(function(x,i){return r['s'+i]!=null;});});
 host.innerHTML='';var B=blocksOf(rows.length);
 B.forEach(function(b,bi){var dv=el('div',{style:'margin-top:10px'});dv.appendChild(el('div',{cls:'colh'},esc((s.unit||'')+' · '+rows[b[0]].y+'–'+rows[b[1]-1].y)));var sub=el('div');dv.appendChild(sub);host.appendChild(dv);
  var rr=rows.slice(b[0],b[1]),tt=null;
  if(mode==='flow'){tt={y:'סך '+rr[0].y+'–'+rr[rr.length-1].y,_tot:1,_fmt:function(v){return sgv(v,d);}};s.series.forEach(function(x,i){tt['s'+i]=sum(rr.map(function(r){return r['s'+i]||0;}));});tt.t=sum(rr.map(function(r){return r.t||0;}));}
  else if(mode==='avg'){tt={y:'ממוצע '+rr[0].y+'–'+rr[rr.length-1].y+(s.avgWhy?' ('+s.avgWhy+')':''),_tot:1,_fmt:f};s.series.forEach(function(x,i){var vv=rr.map(function(r){return r['s'+i];}).filter(function(v){return v!=null;});tt['s'+i]=vv.length?sum(vv)/vv.length:null;});var tv=rr.map(function(r){return r.t;}).filter(function(v){return v!=null;});tt.t=tv.length?sum(tv)/tv.length:null;}
  else if(bi===B.length-1){var F0=rows[0],L=rows[rows.length-1];tt={y:'שינוי '+F0.y+' → '+L.y,_tot:1,_fmt:sgn};s.series.forEach(function(x,i){var a=null,z=null;rows.forEach(function(r){if(r['s'+i]!=null){if(a==null)a=r['s'+i];z=r['s'+i];}});tt['s'+i]=(a&&z!=null&&a>0)?(z/a-1)*100:null;});tt.t=(F0.t&&L.t)?(L.t/F0.t-1)*100:null;}
  table(sub,cols,rr,tt);});
 host.appendChild(el('div',{cls:'note'},s.tnote||(mode==='stock'?'ערכים לנקודת זמן אינם מצטברים, ולכן שורת הסיכום היא השינוי מהתקופה הראשונה לאחרונה'+(showT?'; ה-% מתחת לכל ערך הוא חלקו מהסך באותה תקופה.':'.'):mode==='flow'?'זרם שנתי: שורת הסיכום היא סכום התקופות בכל בלוק.':'שורת הסיכום היא ממוצע, כי הסדרה לא מצטברת.')));}
function rTm(s){var tot=sum(s.items.map(function(x){return x.v;})),f=F(s.dec==null?1:s.dec);
 if(s.pie)donut($('#tm-'+s.id),s.items,{fmt:function(v){return (s.pre||'')+f(v)+(s.post||'');},label:s.pieLabel||''});
 else treemap($('#tm-'+s.id),s.items.map(function(x){return {n:x.n,v:x.v,c:x.c,tip:x.tip||((s.pre||'')+f(x.v)+(s.post||''))};}),{fmt:function(v){return (s.pre||'')+f(v)+(s.post||'');}});
 table($('#tb-'+s.id),[{h:s.colN||'פריט',key:'n'},{h:s.colV||'ערך',key:'v',num:true,fmt:function(v){return f(v);},pct:true,base:tot}].concat(s.items.some(function(x){return x.note;})?[{h:'הערה',key:'note'}]:[]),s.items,{n:s.totN||'סך הכול',v:tot,note:''});}
function rTable(s){var cols=s.cols.map(function(c){var o={h:c.h,key:c.k,num:!!c.num};if(c.num)o.fmt=function(v,r){if(v==null||v==='')return '<span class="na">—</span>';if(typeof v==='string')return esc(v);return F(c.dec==null?1:c.dec)(v)+(c.pct&&r&&!r._isT?'<small>'+pc(v,c._base)+'</small>':'');};if(c.pct)o._pct=1;return o;});
 s.cols.forEach(function(c,i){if(c.pct)cols[i].fmt=(function(cc){return function(v,r){if(v==null)return '<span class="na">—</span>';var base=sum(s.rows.map(function(x){return typeof x[cc.k]==='number'?x[cc.k]:0;}));return F(cc.dec==null?1:cc.dec)(v)+'<small>'+pc(v,base)+'</small>';};})(c);});
 var tot=s.total;if(tot==='sum'){tot={};s.cols.forEach(function(c,i){tot[c.k]=i===0?'סך הכול':(c.num&&c.sum!==false?sum(s.rows.map(function(r){return typeof r[c.k]==='number'?r[c.k]:0;})):'');});}
 table($('#tb-'+s.id),cols,s.rows,tot,{sort:s.sort!==false,search:s.search?'#q-'+s.id:undefined});}
function rCards(s){var h=$('#cd-'+s.id);h.innerHTML='';s.items.forEach(function(x,i){h.appendChild(el('div',{cls:'card'},'<h5>'+(i+1)+'. '+esc(x.h)+'</h5><p><b>עובדה:</b> '+esc(x.f)+'</p><p><b>פרשנות:</b> '+esc(x.i)+'</p><p><b>סיכון:</b> '+esc(x.r)+'</p>'));});MV.rows(h);}
function rLinks(s){var keys=[];s.items.forEach(function(l){if(keys.indexOf(l.s)<0)keys.push(l.s);});var sel=new Sel(keys.length,draw);
 function draw(){var h=$('#fl-'+s.id);h.innerHTML='';h.appendChild(el('span',{cls:'lab'},'שוק'));keys.forEach(function(k,i){var b=el('button',{cls:'chip','aria-pressed':String(sel.on!==null&&sel.has(i))},esc(k));if(sel.on!==null&&!sel.has(i))b.classList.add('off');b.onclick=function(){sel.click(i);};h.appendChild(b);});var a=el('button',{cls:'chip','aria-pressed':String(sel.on===null)},'הכול');a.onclick=function(){sel.reset();};h.appendChild(a);
  var rows=s.items.filter(function(l){return sel.has(keys.indexOf(l.s));});
  table($('#tb-'+s.id),[{h:'שוק',key:'s',fmt:function(v,r){return r.href?'<a class="stag" href="'+r.href+'">'+esc(v)+'</a>':esc(v);}},{h:'סוג',key:'t'},{h:'הקשר',key:'d'},{h:'למה זה חשוב',key:'w'}],rows,{s:'סך הקשרים',t:'',d:rows.length+' מתוך '+s.items.length,w:''});}
 draw();}
function rSrc(s){table($('#tb-'+s.id),[{h:'מקור',key:'s',fmt:function(v,r){return r.u?'<a href="'+esc(r.u)+'" target="_blank" rel="noopener">'+esc(v)+'</a>':esc(v);}},{h:'מה נמשך',key:'w'},{h:'תקופה',key:'p',fmt:function(v){return '<bdi dir=\"ltr\">'+esc(v)+'</bdi>';}},{h:'פורסם / נמשך',key:'d'}],s.rows,{s:'סך הכול: '+s.rows.length+' מקורות',w:'',p:'',d:''},{sort:false});}
G.sections.forEach(function(s){if(s.type==='chart')rChart(s);else if(s.type==='tm')rTm(s);else if(s.type==='table')rTable(s);else if(s.type==='cards')rCards(s);else if(s.type==='links')rLinks(s);else if(s.type==='src')rSrc(s);});

/* ---------- companies ---------- */
var P=G.companies,selC=null,per=null;
if(P){var Q=P.Q,PER=P.per||[{t:Q[Q.length-1],ix:[Q.length-1]},{t:'4 רבעונים אחרונים',ix:[Q.length-4,Q.length-3,Q.length-2,Q.length-1]},{t:Q.length+' רבעונים',ix:Q.map(function(q,i){return i;})}];
 per=PER[P.perDefault==null?1:P.perDefault];selC=new Sel(P.co.length,drawP);
 (function(){var h=$('#seg-per');PER.forEach(function(p,i){var b=el('button',{'aria-pressed':String(p===per)},esc(p.t));b.onclick=function(){per=p;h.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',String(x===b));});drawP();};h.appendChild(b);});})();
 $('#q-co').addEventListener('input',drawP);}
function agg(c,k){var v=per.ix.map(function(i){return c[k][i];});if(v.some(function(x){return x==null;}))return null;return sum(v);}
function drawP(){var on=P.co.filter(function(c,i){return selC.has(i);});legend($('#flt-co'),P.co,selC);
 var withR=on.filter(function(c){return agg(c,'rev')!=null;}),tr=sum(withR.map(function(c){return agg(c,'rev');})),tn=sum(withR.map(function(c){return agg(c,'net');}));
 kpis($('#kpiP'),[{l:'הכנסות, '+per.t,v:P.cur+f0(tr)+' '+P.unitS,n:withR.length+' חברות עם נתון מלא 🟢'},{l:'סך רווח נקי',v:P.cur+f0(tn)+' '+P.unitS,n:'כולל זכויות מיעוט 🟢'},{l:'שולי רווח נקי',v:tr?pct1(tn,tr):'—',n:'חישוב'}].concat(P.kpiExtra||[]));
 donut($('#dn-rev'),withR.map(function(c){return {n:c.n,v:agg(c,'rev'),c:c.c};}),{fmt:function(v){return P.cur+f0(v)+' '+P.unitS;},label:per.t});
 table($('#tb-mg'),[{h:'חברה',key:'n'},{h:'הכנסות',key:'r',num:true,fmt:f0},{h:'רווח',key:'t',num:true,fmt:f0},{h:'שולי רווח',key:'m',num:true,fmt:function(v){return v==null?'—':f1(v)+'%';}}],withR.map(function(c){var r=agg(c,'rev'),t=agg(c,'net');return {n:c.n,r:r,t:t,m:t/r*100};}),{n:'סך',r:tr,t:tn,m:tr?tn/tr*100:null});
 var S1=P.co.map(function(c){return {n:c.n,c:c.c,v:c.rev};}),S2=P.co.map(function(c){return {n:c.n,c:c.c,v:c.net};});
 lineChart($('#ch-rev'),{labels:Q,series:S1,sel:selC,stacked:true,trend:true,fmt:f0});lineChart($('#ch-net'),{labels:Q,series:S2,sel:selC,trend:true,fmt:f0,totLabel:'סך'});
 qTable($('#tb-rev'),S1);qTable($('#tb-net'),S2);
 var q=($('#q-co').value||'').trim(),L=Q.length-1,Y=Q.length-5;
 var crow=on.filter(function(c){return !q||c.n.indexOf(q)>=0||c.seg.indexOf(q)>=0;}).map(function(c){return {n:c.n,seg:c.seg,r:agg(c,'rev'),n2:agg(c,'net'),o:c.own?agg(c,'own'):null,g:(Y>=0&&c.rev[Y]&&c.rev[L]!=null)?(c.rev[L]/c.rev[Y]-1)*100:null};});
 var rb=sum(crow.map(function(r){return r.r||0;}));
 table($('#tb-co'),[{h:'חברה',key:'n'},{h:'תחום',key:'seg'},{h:'הכנסות, '+P.unitS,key:'r',num:true,fmt:function(v){return v==null?'<span class="na">חלקי</span>':f0(v)+'<small>'+pc(v,rb)+'</small>';}},{h:'סך רווח נקי',key:'n2',num:true,fmt:function(v){return v==null?'—':f0(v);}},{h:'מיוחס לבעלים',key:'o',num:true,fmt:function(v){return v==null?'—':f0(v);}},{h:Y>=0?Q[L]+' מול '+Q[Y]:'שינוי',key:'g',num:true,fmt:sgn}],crow,{n:'סך '+crow.length+' חברות',seg:per.t,r:rb,n2:sum(crow.map(function(r){return r.n2||0;})),o:sum(crow.map(function(r){return r.o||0;})),g:null});
 MV.rows($('#kpiP'));}
function qTable(host,S){var on=S.filter(function(s,i){return selC.has(i);});var colT=P.Q.map(function(q,j){return sum(on.map(function(s){return s.v[j]||0;}));});
 var cols=[{h:'חברה',key:'n'}].concat(P.Q.map(function(q,j){return {h:q,key:'q'+j,num:true,fmt:function(v,r){if(v==null)return '<span class="na">—</span>';return f1(v)+(r.isT?'':'<small>'+(colT[j]>0&&v>=0?pc(v,colT[j]):'')+'</small>');}};}));
 var rows=on.map(function(s){var r={n:s.n};P.Q.forEach(function(q,j){r['q'+j]=s.v[j];});return r;});var t={n:'סך',isT:true};P.Q.forEach(function(q,j){t['q'+j]=colT[j];});
 var host2=host;host2.innerHTML='';var B=P.Q.length>6?[[0,Math.ceil(P.Q.length/2)],[Math.ceil(P.Q.length/2),P.Q.length]]:[[0,P.Q.length]];
 B.forEach(function(b){var sub=el('div',{style:'margin-top:10px'});host2.appendChild(sub);table(sub,[cols[0]].concat(cols.slice(1+b[0],1+b[1])),rows,t);});}
if(P&&P.extra)P.extra.forEach(function(s){rTable(s);});
if(P){var nh=$('#notes');nh.innerHTML='';nh.appendChild(el('ul',{},P.notes.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')));}

/* ---------- conclusions ---------- */
var X=G.concl;
function drawConcl(){var h=$('#concl');h.innerHTML='';X.con.forEach(function(c,i){h.appendChild(el('div',{cls:'concl'},'<div class="cn">'+(i+1)+'</div><div><h4>'+esc(c.h)+'</h4><div class="cg"><div><b>עובדות</b><ul>'+c.f.map(function(x){return '<li>'+esc(x)+'</li>';}).join('')+'</ul></div><div><b>פרשנות</b><p>'+esc(c.i)+'</p></div><div><b>סיכון</b><p>'+esc(c.r)+'</p></div></div></div>'));});MV.rows(h);}
var fcK=0,selFC=new Sel(4,drawFC);
(function(){var h=$('#seg-fc');X.fc.forEach(function(m,i){var b=el('button',{'aria-pressed':String(!i)},esc(m.short||m.n));b.onclick=function(){fcK=i;h.querySelectorAll('button').forEach(function(x){x.setAttribute('aria-pressed',String(x===b));});drawFC();};h.appendChild(b);});})();
function proj(base,g){var o=[],v=base;g.forEach(function(x){v=v*(1+x/100);o.push(Math.round(v*10)/10);});return o;}
function drawFC(){var m=X.fc[fcK],n=m.labels.length,last=m.v[n-1],fy=m.fy||['2027','2028','2029'];
 var pad=function(arr){var o=[];for(var i=0;i<n-1;i++)o.push(null);o.push(last);return o.concat(arr);};
 var S=[{n:'בפועל',c:'#d9dee6',v:m.v.concat(fy.map(function(){return null;}))},{n:'תרחיש חיובי',c:'#9bd65f',v:pad(proj(last,m.g.bull))},{n:'תרחיש בסיס',c:'#9fd6f0',v:pad(proj(last,m.g.base))},{n:'תרחיש שלילי',c:'#e5566a',v:pad(proj(last,m.g.bear))}];
 legend($('#lg-fc'),S,selFC);lineChart($('#ch-fc'),{labels:m.labels.concat(fy),series:S,sel:selFC,noTot:true,fmt:F(m.axdec||0)});
 var rows=['bull','base','bear'].map(function(k,i){var p=proj(last,m.g[k]);return {n:['חיובי','בסיס','שלילי'][i],a:p[0],b:p[1],c:p[2],g:cagr(last,p[2],3)};});
 var hist=m.histFrom!=null?cagr(m.v[m.histFrom],m.v[m.histTo],m.histTo-m.histFrom):null;
 table($('#tb-fc'),[{h:'תרחיש · '+m.n,key:'n'},{h:fy[0],key:'a',num:true,fmt:F(m.dec==null?0:m.dec)},{h:fy[1],key:'b',num:true,fmt:F(m.dec==null?0:m.dec)},{h:fy[2],key:'c',num:true,fmt:F(m.dec==null?0:m.dec)},{h:'קצב שנתי',key:'g',num:true,fmt:function(v){return v==null?'—':f1(v)+'%';}}],rows,{n:'בסיס: '+m.labels[n-1]+' = '+F(m.dec==null?0:m.dec)(last)+' '+(m.unit||''),a:null,b:null,c:null,g:hist},{sort:false});
 $('#tb-fc').appendChild(el('div',{cls:'note'},(hist!=null?'שורת הסיכום: קצב שנתי בפועל '+m.labels[m.histFrom]+'–'+m.labels[m.histTo]+' ('+f1(hist)+'%), להשוואה. ':'')+(m.note||'')+' 🟠 אומדן.'));}
function drawRest(){
 table($('#tb-fca'),[{h:'תרחיש',key:'s'},{h:'הנחות',key:'a'},{h:'מה זה עושה',key:'m'}],X.fca,{s:'סך: 3 תרחישים',a:X.probs,m:''},{sort:false});
 var rr=X.risk.map(function(r){return {k:r.k,n:r.n,p:r.p,i:r.i,s:r.p*r.i/100,d:r.d,w:r.w};});var nr=rr.filter(function(r){return r.k==='סיכון';}).length;
 table($('#tb-risk'),[{h:'סוג',key:'k'},{h:'אירוע',key:'n'},{h:'הסתברות ל-3 שנים',key:'p',num:true,fmt:function(v){return f0(v)+'%';}},{h:'השפעה 1–5',key:'i',num:true,fmt:function(v){return v%1?f1(v):f0(v);}},{h:'ציון',key:'s',num:true,fmt:f2},{h:'מה זה עושה',key:'d'},{h:'מה לעקוב',key:'w'}],rr,{k:'סך: '+rr.length,n:nr+' סיכונים, '+(rr.length-nr)+' סיכויים',p:sum(rr.map(function(r){return r.p;}))/rr.length,i:sum(rr.map(function(r){return r.i;}))/rr.length,s:sum(rr.map(function(r){return r.s;}))/rr.length,d:'שורת הסיכום: ממוצע (הסתברויות לא מצטברות)',w:''});
 table($('#tb-plan'),[{h:'שנה',key:'y'},{h:'למי',key:'w'},{h:'מה לעשות',key:'a'},{h:'מדד הצלחה',key:'k'}],X.plan,{y:'סך: '+X.plan.length+' צעדים',w:'',a:'פרשנות 🟠',k:''},{sort:false});
 table($('#tb-gaps'),[{h:'מה חסר',key:'g'},{h:'למה זה חשוב',key:'w'},{h:'איפה להשיג',key:'s'}],X.gaps,{g:'סך: '+X.gaps.length+' פערים',w:'',s:''},{sort:false});
 var chk=(X.sumchecks||[]).map(function(c){var mx=0;c.total.forEach(function(t,j){if(t==null)return;var s=0,ok=true;c.parts.forEach(function(p){if(p[j]==null)ok=false;else s+=p[j];});if(ok)mx=Math.max(mx,Math.abs(s-t));});return {w:c.w,t:'חישוב',h:'הפרש מרבי '+f2(mx)+' '+(c.u||''),r:mx<=(c.tol||0.15)?'מאומת 🟢':'פער 🔴'};}).concat(X.audit);
 var ok=chk.filter(function(c){return /מאומת/.test(c.r)&&!/לא אומת/.test(c.r);}).length;
 table($('#tb-audit'),[{h:'מה נבדק',key:'w'},{h:'סוג המידע',key:'t'},{h:'מקור ואיך',key:'h'},{h:'סטטוס',key:'r'}],chk,{w:'סך: '+chk.length+' בדיקות',t:'',h:ok+' מאומתות בתור הזה',r:''},{sort:false});window.__AUDIT=chk;}

/* ---------- tabs ---------- */
var TABS=P?['m','p','c']:['m','c'],drawn={};
function setTab(id,keep){TABS.forEach(function(t){var on=t===id;$('#t-'+t).setAttribute('aria-selected',String(on));$('#p-'+t).hidden=!on;$('#nav-'+t).hidden=!on;});
 if(id==='p'){drawP();}else if(id==='c'){if(!drawn.c){drawn.c=1;drawConcl();drawRest();}drawFC();}else RS.forEach(function(f){f();});
 topH();if(!keep)window.scrollTo(0,0);}
TABS.forEach(function(t){$('#t-'+t).onclick=function(){setTab(t);};});
function topH(){var h=$('#top').offsetHeight;document.documentElement.style.setProperty('--topH',(h+8)+'px');}
topH();addEventListener('resize',topH);
onResize(function(){if(!$('#p-c').hidden)drawFC();if(P&&!$('#p-p').hidden)drawP();});
function goTo(sel){var t=document.querySelector(sel);if(!t)return;var y=t.getBoundingClientRect().top+scrollY-$('#top').offsetHeight-8;window.scrollTo({top:y,behavior:MV.calm()?'auto':'smooth'});}
document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;var h=a.getAttribute('href');if(h.length<2)return;e.preventDefault();
 var tg=document.querySelector(h),pn=tg&&tg.closest('.panel'),tab=pn?pn.id.slice(2):null;if(tab&&pn.hidden){setTab(tab,true);setTimeout(function(){goTo(h);},60);return;}goTo(h);});
var qt=(location.search.match(/[?&]tab=([mpc])\b/)||[])[1];if(qt&&qt!=='m'&&TABS.indexOf(qt)>=0)setTab(qt);
