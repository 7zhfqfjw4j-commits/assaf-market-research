"""Inject a conclusions/forecast tab (and hidden angles / links where missing) into an older dashboard.
usage: build_xc.py <page> ; config in /home/claude/xc/<page>.json"""
import re, json, sys, html
page = sys.argv[1]; SITE = '/home/claude/site'
cfg = json.load(open(f'/home/claude/xc/{page}.json', encoding='utf8'))
for _m in cfg.get('fc',[]):
    if _m.get('fy',[''])[0]=='2026':
        _b=_m['g']['base'][0]; _m['v']=_m['v']+[round(_m['v'][-1]*(1+_b/100),3)]; _m['labels']=_m['labels']+['2026']; _m['histTo']=_m.get('histTo',len(_m['v'])-2)+1
        _m['fy']=['2027','2028','2029']; _m['g']={k:[g[1],g[2],g[2]] for k,g in _m['g'].items()}
        _m['note']=(_m.get('note','')+' 2026 אומדן שנתי לפי הנתונים עד כה (🟡); 2027–2029 תחזית (🟠).').strip()
pay = open('/home/claude/7zhfqfjw4j-commits/assaf-market-research/payments.html', encoding='utf8').read()
pay = re.sub(r'<!--(xc|uni)-start-->.*?<!--\1-end-->','',pay,flags=re.S)
E = lambda s: html.escape(str(s), quote=False)
scripts = re.findall(r'(<script[^>]*>)(.*?)</script>', pay, re.S)
big = max((s for t, s in scripts), key=len); lib = big[:big.find('var GEO=')]
css_all = '\n'.join(re.findall(r'<style[^>]*>(.*?)</style>', pay, re.S)) + open('/home/claude/hub/extra.css', encoding='utf8').read()
TOK = re.compile(r'(^|[\s,>+~(])(table|thead|tbody|tfoot|tr|th|td|small|section|h3|h4|h5|p)\b|\.(ch|yl|xl|tip|hit|ctl|chip|lab|seg|box|cap|note|colh|card|cards|read|sub|mv\w*|in|off|ev|tot|cardify|num|sort|na|concl|cg|cn|stag|ft|part|grid2|u|lg|row|col|c|t|v|tv|p|rcard|sg|yr|bar|bad|ok|warn|info)\b')
def rules(css):
    out = []; i = 0; n = len(css)
    while i < n:
        j = css.find('{', i)
        if j < 0: break
        sel = css[i:j].strip()
        if sel.startswith('@media') or sel.startswith('@supports'):
            d = 1; k = j + 1
            while d and k < n:
                d += (css[k] == '{') - (css[k] == '}'); k += 1
            inner = rules(css[j+1:k-1])
            if inner: out.append(sel + '{' + ''.join(inner) + '}')
            i = k; continue
        if sel.startswith('@'):
            d = 1; k = j + 1
            while d and k < n:
                d += (css[k] == '{') - (css[k] == '}'); k += 1
            i = k; continue
        k = css.find('}', j); body = css[j+1:k]; i = k + 1
        sel = re.sub(r'/\*.*?\*/', '', sel, flags=re.S).strip()
        if not sel or re.search(r'(^|,)\s*(html|body|:root|\*)\b', sel): continue
        if not TOK.search(sel): continue
        parts = [s.strip() for s in sel.split(',') if s.strip() and not s.strip().startswith('.top') and 'nav.' not in s and '.sector' not in s and '.tabs' not in s and '.tab' != s.strip()]
        if not parts: continue
        out.append(','.join('#panel-xc ' + p for p in parts) + '{' + body + '}')
    return out
css = '\n'.join(rules(css_all)) + '''
#panel-xc{padding-bottom:24px}#panel-xc .lead{margin:6px 0 14px}
#panel-xc .xcnav{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}#panel-xc .xcnav a{font-size:12px;color:var(--ink2);text-decoration:none;border:1px solid var(--bd-control);border-radius:999px;padding:2px 10px}#panel-xc .xcnav a:hover{border-color:var(--br);color:var(--br2)}
#panel-xc .cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:12px}
#panel-xc .card{background:var(--card3);border:1px solid var(--bd);border-radius:10px;padding:14px}#panel-xc .card h5{margin:0 0 6px;font-size:15px;color:var(--ink)}#panel-xc .card p{margin:4px 0;font-size:13px;color:var(--ink2)}#panel-xc .card b{color:var(--br2);font-weight:600}
#panel-xc section{margin:0 0 22px}#panel-xc section>h3{margin:0 0 4px}
'''
X = cfg
secs = [('x-concl', 'מסקנות'), ('x-hidden', 'זוויות נסתרות') if X.get('hidden') else None, ('x-links', 'קשרים לשווקים אחרים') if X.get('links') else None,
        ('x-fc', 'תחזית 2027–2029'), ('x-risk', 'סיכונים וסיכויים'), ('x-plan', 'תוכנית עבודה ל-3 שנים'), ('x-gaps', 'פערי נתונים'), ('x-audit', 'בדיקת נאותות')]
secs = [s for s in secs if s]
nav = ''.join(f'<a href="#{i}">{E(t)}</a>' for i, t in secs)
body = f'''<div class="panel" id="panel-xc" role="tabpanel" aria-labelledby="tab-xc" hidden>
<div class="lead"><h2>{E(X["lead"]["h"])}</h2><p>{E(X["lead"]["p"])}</p><div class="eyebrow" style="margin-top:8px">מסקנות ותחזית · 05.12.2026</div><div class="conf"><span>🟢 נתון רשמי מדווח</span><span>🟡 משני, מעוגל או מומר</span><span>🟠 אומדן או מודל</span><span>🔴 ניחוש</span></div></div>
<nav class="xcnav" aria-label="ניווט במסקנות">{nav}</nav>
<section id="x-concl"><h3>מסקנות</h3><p class="sub">עובדה עם מקור, פרשנות וסיכון.</p><div id="xc-concl"></div></section>
{'<section id="x-hidden"><h3>זוויות נסתרות</h3><p class="sub">מה שלא רואים במבט ראשון, ומה הסיכון בו.</p><div class="cards" id="xc-hidden"></div></section>' if X.get('hidden') else ''}
{'<section id="x-links"><h3>קשרים לשווקים אחרים</h3><p class="sub">איפה השוק נוגע בדשבורדים האחרים של האתר. סינון לפי שוק בלחיצה.</p><div class="ctl" id="xc-flt"></div><div id="xc-links"></div></section>' if X.get('links') else ''}
<section id="x-fc"><h3>תחזית 2027–2029 · שלושה תרחישים</h3><p class="sub">{E(X["fcsub"])}</p><div class="ctl"><span class="lab">מדד</span><span class="seg" id="xc-segfc"></span></div><div class="box"><div class="ctl" id="xc-lgfc"></div><div class="ch" id="xc-chfc"></div><div id="xc-tbfc"></div><div class="cap">בפועל: {E(X["fccap"])} 🟢. תרחישים: אומדן 🟠, ההנחות בטבלה שמתחת.</div></div><div id="xc-tbfca" style="margin-top:12px"></div></section>
<section id="x-risk"><h3>מרשם סיכונים וסיכויים</h3><p class="sub">הסתברות והשפעה הן אומדן (🟠). מיון בלחיצה על כותרת.</p><div id="xc-risk"></div></section>
<section id="x-plan"><h3>תוכנית עבודה מומלצת ל-3 שנים</h3><p class="sub">למי שפועל, משקיע או נכנס לשוק. פרשנות.</p><div id="xc-plan"></div></section>
<section id="x-gaps"><h3>פערי נתונים</h3><div id="xc-gaps"></div></section>
<section id="x-audit"><h3>בדיקת נאותות</h3><div id="xc-audit"></div></section>
</div>'''
eng = open('/home/claude/xc/xc_engine.js', encoding='utf8').read()
js = '(function(){\n' + lib + '\nvar X=' + json.dumps(X, ensure_ascii=False) + ';\n' + eng + '\n})();'
h = open(f'{SITE}/{page}.html', encoding='utf8').read()
# idempotent: strip previous injection
h = re.sub(r'<!--xc-start-->.*?<!--xc-end-->', '', h, flags=re.S)
h = re.sub(r'<style id="xc-css">.*?</style>', '', h, flags=re.S)
h = re.sub(r'<script id="xc-js">.*?</script>', '', h, flags=re.S)
assert h.count('</main>') == 1, page
h = h.replace('</main>', '<!--xc-start-->' + body + '<!--xc-end--></main>', 1)
h = h.replace('</head>', '<style id="xc-css">' + css + '</style>\n</head>', 1)
h = h.replace('</body>', '<script id="xc-js">' + js + '</script>\n</body>', 1)
open(f'{SITE}/{page}.html', 'w', encoding='utf8').write(h); print(page, len(h), 'css rules', css.count('{'))
