import sys,asyncio,glob,os
from playwright.async_api import async_playwright
PAGES=sys.argv[1:] or sorted(os.path.basename(f)[:-5] for f in glob.glob('/home/claude/site/*.html') if not os.path.basename(f).startswith(('_','index')))
JS_TABS="[...document.querySelectorAll('[role=tab]')].filter(t=>t.offsetParent).map(t=>t.id).filter(Boolean)"
async def check(page):
  out={'stk':0,'stkFail':[],'sort':0,'sortFail':[]}
  n=await page.evaluate("[...document.querySelectorAll('table')].filter(t=>t.tHead&&[...t.tBodies].reduce((a,b)=>a+b.rows.length,0)>10).length")
  for i in range(n):
    r=await page.evaluate("""async(i)=>{const t=[...document.querySelectorAll('table')].filter(t=>t.tHead&&[...t.tBodies].reduce((a,b)=>a+b.rows.length,0)>10)[i];if(!t||!t.offsetParent||t.hidden||(t.checkVisibility&&!t.checkVisibility({visibilityProperty:true})))return null;
      const T=document.querySelector('.top');const ob=T?Math.max(0,T.getBoundingClientRect().bottom):0;const b=t.getBoundingClientRect();if(b.height<260)return null;const lift=Math.min(300,b.height-160);
      scrollTo({top:scrollY+b.top-ob+lift,behavior:'instant'});await new Promise(r=>setTimeout(r,250));const b2=t.getBoundingClientRect();const T2=Math.max(0,T.getBoundingClientRect().bottom);scrollTo({top:scrollY+b2.top-T2+lift,behavior:'instant'});await new Promise(r=>setTimeout(r,120));
      const th=t.tHead.rows[0].cells[0].getBoundingClientRect();if(!th.height)return null;const atEnd=scrollY+innerHeight>=document.documentElement.scrollHeight-2;if(atEnd&&t.getBoundingClientRect().top>Math.max(0,T.getBoundingClientRect().bottom)-20)return null;const o2=Math.max(0,Math.round(document.querySelector('.top').getBoundingClientRect().bottom));return {o:Math.round(T2),top:Math.round(th.top),id:t.id||t.closest('section')?.id||i}}""",i)
    if not r: continue
    out['stk']+=1
    if abs(r['top']-r['o'])>4: out['stkFail'].append(r)
  ths=await page.evaluate("""()=>[...document.querySelectorAll('th,[data-sort],.sort button,.srt button,.sorts button')].filter(h=>h.offsetParent&&(!h.checkVisibility||h.checkVisibility({visibilityProperty:true}))&&!h.closest('[data-split-clone]')&&(getComputedStyle(h).cursor==='pointer'||h.dataset.sort!==undefined||h.tagName==='BUTTON')).length""")
  for i in range(min(ths,6)):
    r=await page.evaluate("""async(i)=>{const h=[...document.querySelectorAll('th,[data-sort],.sort button,.srt button,.sorts button')].filter(h=>h.offsetParent&&(!h.checkVisibility||h.checkVisibility({visibilityProperty:true}))&&!h.closest('[data-split-clone]')&&(getComputedStyle(h).cursor==='pointer'||h.dataset.sort!==undefined||h.tagName==='BUTTON'))[i*3];if(!h)return null;
      h.scrollIntoView({block:'center'});await new Promise(r=>setTimeout(r,200));const sec=h.closest('section')||h.closest('table')||h.parentElement;if(!sec)return null;const t0=sec.getBoundingClientRect().top;const y0=scrollY;
      h.click();await new Promise(r=>setTimeout(r,1700));const t1=sec.isConnected?sec.getBoundingClientRect().top:NaN;return {d:Math.round(t1-t0),dy:Math.round(scrollY-y0),txt:h.textContent.trim().slice(0,20),sec:sec.id}}""",i)
    if not r: continue
    out['sort']+=1
    if not (abs(r['d'])<=4): out['sortFail'].append(r)
  return out
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); bad=0
    for pg in PAGES:
      for w,h in ((1440,900),(390,844)):
        page=await b.new_page(viewport={'width':w,'height':h}); errs=[]
        page.on('pageerror',lambda e:errs.append(str(e)[:80]))
        await page.goto(f'file:///home/claude/site/{pg}.html?motion=off'); await page.wait_for_timeout(1800)
        tabs=await page.evaluate(JS_TABS); tot={'stk':0,'sort':0,'stkFail':[],'sortFail':[]}
        for t in (tabs or [None])[:6]:
          if t:
            await page.evaluate(f"document.getElementById('{t}').click()"); await page.wait_for_timeout(1500)
          r=await check(page)
          for k in tot: tot[k]+=r[k]
        f=len(tot['stkFail'])+len(tot['sortFail'])+len(errs); bad+=f
        print(('FAIL' if f else 'ok  '),pg,w,'stk',tot['stk'],'sort',tot['sort'],tot['stkFail'][:2],tot['sortFail'][:2],errs[:1])
        await page.close()
    await b.close(); print('TOTAL FAIL',bad)
asyncio.run(main())
