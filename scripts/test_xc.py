import sys,asyncio
from playwright.async_api import async_playwright
P=sys.argv[1:]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch()
    for pg in P:
      for w in (1440,390):
        page=await b.new_page(viewport={'width':w,'height':900}); errs=[]
        page.on('pageerror',lambda e:errs.append(str(e)))
        await page.goto(f'file:///home/claude/site/{pg}.html'); await page.wait_for_timeout(800)
        tabs=await page.evaluate("[...document.querySelectorAll('[role=tab],.tab')].filter(t=>t.id!='tab-xc'&&t.offsetParent).map(t=>t.id||t.textContent.trim()).slice(0,12)")
        await page.click('#tab-xc'); await page.wait_for_timeout(1500)
        r=await page.evaluate("""()=>{const x=document.getElementById('panel-xc');const vis=x&&x.offsetParent!==null;
          const secs=[...x.querySelectorAll('section')].map(s=>s.id+':'+s.querySelectorAll('table tr,.card,svg,canvas').length);
          const others=[...document.querySelector('main').children].filter(c=>c!==x&&c.offsetParent!==null&&!c.matches('style,script')).length;
          const tot=[...x.querySelectorAll('table')].filter(t=>!t.querySelector('tfoot tr, tr.tot, tr.total')).length;
          const sc=[...x.querySelectorAll('*')].filter(e=>{const s=getComputedStyle(e);return (e.scrollWidth>e.clientWidth+2&&/(auto|scroll)/.test(s.overflowX))||(e.scrollHeight>e.clientHeight+2&&/(auto|scroll)/.test(s.overflowY))}).length;
          return {vis,others,secs:secs.join(' '),noTot:tot,innerScroll:sc,hscroll:document.documentElement.scrollWidth>innerWidth+1}}""")
        # close via first other tab
        ok2=None
        el=await page.query_selector("[role=tab]:not(#tab-xc), .tab:not(#tab-xc)")
        if el:
          await el.click(); await page.wait_for_timeout(600)
          ok2=await page.evaluate("()=>{const x=document.getElementById('panel-xc');return {xcHidden:x.offsetParent===null,mainVis:[...document.querySelector('main').children].filter(c=>c!==x&&c.offsetParent!==null&&!c.matches('style,script')).length}}")
        print(pg,w,'ERR' if errs else 'ok',errs[:2],r,ok2)
        await page.close()
    await b.close()
asyncio.run(main())
