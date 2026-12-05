import asyncio,glob,os,re,json
from playwright.async_api import async_playwright
S='/home/claude/site/'
pages=sorted(os.path.basename(f)[:-5] for f in glob.glob(S+'*.html') if not os.path.basename(f).startswith('_'))
dash=[p for p in pages if p!='index']
for _p in dash:
  _s=open(S+_p+'.html',encoding='utf8').read(); _v=re.findall(r'split-wide v([0-9])',_s)
  if _v!=['3']: print('ISS',_p,'split-wide versions',_v,'(must be exactly one v3)')
async def m():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for n in pages:
      pg=await b.new_page(viewport={'width':1440,'height':900}); errs=[]; bad=[]
      pg.on('pageerror',lambda e:errs.append(str(e)[:90])); pg.on('console',lambda c:errs.append('console:'+c.text[:90]) if c.type=='error' else None)
      pg.on('requestfailed',lambda r:bad.append(r.url[-60:]))
      await pg.goto(f'file://{S}{n}.html?motion=off'); await pg.wait_for_timeout(1800)
      r=await pg.evaluate("""(D)=>{const o={};const hrefs=[...document.querySelectorAll('a[href]')].map(a=>a.getAttribute('href'));
        o.badHash=[...new Set(hrefs.filter(h=>h.startsWith('#')&&h.length>1&&!document.getElementById(decodeURIComponent(h.slice(1)))))].slice(0,8);
        o.pagesLinked=[...new Set(hrefs.filter(h=>/^[a-z-]+\\.html/.test(h)).map(h=>h.split(/[#?]/)[0].replace('.html','')))];
        o.missingNav=D.filter(d=>!o.pagesLinked.includes(d));
        o.feat={H:!!document.querySelector('[id*=hidden]'),C:!!document.querySelector('#x-concl,#c-concl,[id*=concl]'),L:!!document.querySelector('[id*=links]'),S:!!document.querySelector('[id*=src]'),A:!!document.querySelector('[id*=audit],#pAudit'),FC:!!document.querySelector('#x-fc,#c-fc,[id$=-fc]'),PLAN:!!document.querySelector('#x-plan,#c-plan,[id$=-plan]'),RISK:!!document.querySelector('#x-risk,#c-risk,[id$=-risk]')};
        o.dupIds=(()=>{const c={};document.querySelectorAll('[id]').forEach(e=>c[e.id]=(c[e.id]||0)+1);return Object.keys(c).filter(k=>c[k]>1).slice(0,6)})();
        o.emptyTables=[...document.querySelectorAll('table')].filter(t=>t.offsetParent&&t.tBodies[0]&&!t.tBodies[0].rows.length).length;
        o.nan=[...document.querySelectorAll('td,.kv,.kpi b')].filter(e=>/NaN|undefined|Infinity|null/.test(e.textContent)).slice(0,4).map(e=>e.textContent.trim().slice(0,30));
        o.title=document.title;return o}""",dash)
      exts=[k for k,v in r['feat'].items() if not v]
      flags=[]
      if errs: flags.append('ERR '+'; '.join(errs[:2]))
      if bad: flags.append('REQFAIL '+', '.join(bad[:3]))
      if r['badHash']: flags.append('badHash '+','.join(r['badHash']))
      if n!='index' and r['missingNav']: flags.append('navMissing '+','.join(r['missingNav']))
      if n=='index' and r['missingNav']: flags.append('indexMissing '+','.join(r['missingNav']))
      if r['dupIds']: flags.append('dup '+','.join(r['dupIds']))
      if r['nan']: flags.append('NaN '+'|'.join(r['nan']))
      if n not in('index',) and exts: flags.append('noFeat '+''.join(exts))
      print(('OK  ' if not flags else 'ISS ')+n,' || '.join(flags))
      await pg.close()
    await b.close()
asyncio.run(m())
