"""Source census for the Assaf Market Research index.

Renders every dashboard linked from index.html in headless Chromium, reads the
source registry of each one (ol.src, #tb-src, #srcl, #srcs, #src2), dedupes it,
classifies every entry, writes gen/sources.json and injects the "מונה המקורות"
section plus a per-card source chip into index.html.

Run on every release, after the dashboards are built:
    python3 gen/sources_census.py [repo_root]

Gate: exits non-zero if a dashboard linked from the index has no sources,
if the sum does not reconcile, or if an entry falls into "other".
"""
import asyncio, json, os, re, sys, html
from datetime import date
from playwright.async_api import async_playwright

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
CHROME = os.environ.get('CHROME', '/usr/bin/google-chrome')
SEL = 'ol.src, #tb-src, #srcl, #srcs, #src2'
JS = r'''(sel)=>{const out=[];const seen=new Set();document.querySelectorAll(sel).forEach(c=>{
 let items=[...c.querySelectorAll('li, tbody tr, p')];
 if(!items.length) items=[...c.querySelectorAll('tr')];
 items.forEach(x=>{if(x.closest('thead')||x.closest('tfoot'))return;
   let t=(x.tagName==='TR'?[...x.cells].map(td=>td.innerText.trim()).join(' | '):x.innerText).replace(/\s+/g,' ').trim();
   if(t&&!seen.has(t)){seen.add(t);out.push(t)}})});return out}'''

# ---------- classification ----------
CATS = [  # id, label, colour (distinct, non-bronze)
    ('gov', 'רשמי: בנק ישראל, ממשלה ורגולטורים', '#5b9cf5'),
    ('co',  'דוחות ותוצאות חברות', '#8fc897'),
    ('res', 'מחקר, דירוגים ונתוני ענף', '#c3b1f2'),
    ('med', 'תקשורת, פורטלים ואתרים', '#f2a65a'),
]
OFFICIAL = r'בנק ישראל|ה?למ["״]ס|data\.gov\.il|משרד |רשות |הכנסת|מרכז המחקר|ביטוח לאומי|החשב הכללי|הממונה|הרלב["״]ד|רשות שדות|נתב["״]ג|אתר הנדל|מנהל התכנון|רמ["״]י|רשם |אגף הכלכלן|^אוצר'
OFFICIAL_ANY = r'פניות הציבור|רפורמה ברישוי|^רת["״]א'
RESEARCH = r'OECD|מרכז טאוב|Franchise Expo|Simply Wall|מרכז הנדל|Duns|Dun.s|D&B|dunsguide|דנסגייד|Coface|KPMG|Euromonitor|Statista|GlobalData|ECDB|Research and Markets|MarketResearch|מכון|אוניברסיט|IBI|סטורנקסט|StoreNext|איגוד|לשכת|Lloyd.s|שב["״]א|Points|BDO|EY |Deloitte|PwC|מידרוג|S&P|מעלות'
RESULTS = r'Q[1-4]\b|FY ?20\d\d|9M 20\d\d|financialreports|רבעון|דוחות|דו["״]?ח (רווח|שנתי|תקופתי|דירקטוריון|כספי)|טבל(ת|אות) (ה)?(רבעונים|דוחות|רווח)|טבלאות הדוחות|9 חודשים|מחצית|הודעת תוצאות|הודעות התוצאות|הודעות תוצאות|מידע כספי|אתר המשקיעים|^מאיה|הודעה לעיתונות|קשרי משקיעים'
PORTALS = r'^(bizportal|ביזפורטל|funder|stockanalysis|sponser|news1|ice|אייס|פואנטה|prnewswire)'
MEDIA = r'JPost|ויקיפדיה|Wikipedia|Gadgety|גלובס|כלכליסט|TheMarker|דה ?מרקר|\bice\b|אייס|ynet|וואלה|mako|מעריב|ישראל היום|N12|News1|כאן|TV10|Sponser|פואנטה|Moneyplan|אוטו|icar|מלכת הכביש|Times of Israel|Bizportal|ביזפורטל|FUNDER|Funder|PRNewswire|Stockanalysis|דפי זהב|savy|שירות פלוס|יד2|calcalist|globes|walla|bizportal|funder|PORT2PORT|הארץ|דבר|גיקטיים|Geektime|כיפה|בחדרי|JDN|i24|ערוץ|חדשות|Reuters|Bloomberg|CTech'
INTERNAL = r'^(עשרת הדשבורדים|\d+ הדשבורדים|דשבורד |התמונה המחוברת)'
PUB_ALIAS = [  # canonical publisher, regex on the first segment
    ('בנק ישראל', r'בנק ישראל'), ('הלמ"ס', r'ה?למ["״]ס'), ('data.gov.il', r'data\.gov\.il'),
    ('הכנסת · מרכז המחקר', r'הכנסת|מרכז המחקר'), ('רשות שוק ההון', r'רשות שוק ההון|הממונה'),
    ('D&B / Duns 100', r'Duns|Dun.s|D&B|dunsguide|דנסגייד'), ('Euromonitor', r'Euromonitor'),
    ('Bizportal', r'bizportal|ביזפורטל'), ('FUNDER', r'funder'), ('ice', r'^(ice|אייס)$'),
    ('כלכליסט', r'כלכליסט'), ('גלובס', r'גלובס'), ('TheMarker', r'themarker|דה ?מרקר'),
    ('משרד האוצר', r'משרד האוצר|החשב הכללי'), ('Statista', r'statista'), ('GlobalData', r'globaldata'),
]

def first_seg(t):
    return re.split(r' · | \| |, |,|: | \(', t, maxsplit=1)[0].strip()

def canon_pub(p):
    for name, rx in PUB_ALIAS:
        if re.search(rx, p, re.I):
            return name
    return p

def classify(t):
    p = first_seg(t)
    if re.search(INTERNAL, p):
        return 'int'
    if re.search(OFFICIAL, p) or re.search(OFFICIAL_ANY, t):
        return 'gov'
    if re.search(RESEARCH, p, re.I):
        return 'res'
    head = ' | '.join(t.split(' | ')[:2])  # registry tables: skip the period/date columns
    if re.search(RESULTS, head) or re.search(r'רווח(י)? (של|כולל|נקי|שיא)', head):
        return 'co'
    tail = re.search(r'\(([^()]+)\)\s*(·|$)', t)
    tp = tail.group(1) if tail else ''
    if (re.search(PORTALS, p, re.I) or re.search(PORTALS, tp, re.I)) and re.search(r' 20\d\d( \(| ·|$)', t):
        return 'co'  # "Funder, קסטרו-הודיס 2025 · 03.2026" = company annual results via a portal
    if re.search(MEDIA, p, re.I) or (tp and re.search(MEDIA, tp, re.I)):
        return 'med'
    if re.search(r'^(לאומי|הפועלים|בנק |מזרחי|דיסקונט|הבינלאומי|בזק|פרטנר|סלקום|הוט|HOT|הבורסה|מיטב|מור|אלטשולר|אנליסט|ויקטורי|רמי לוי|שופרסל|וולוו)', p):
        return 'co'
    return 'oth'

def norm(t):
    t = re.sub(r'נמשך \d{1,2}\.\d{1,2}\.\d{4}', '', t)
    return re.sub(r'[\s"״\'׳]+', ' ', t).strip().lower()

# ---------- index parsing ----------
def index_cards(ix):
    """Dashboards = the hub link plus every directory tile (a.tile) on the index. A new tile is counted automatically."""
    cards = [{'file': 'connected.html', 'title': 'התמונה המחוברת', 'color': '#c3b1f2'}]
    assert 'class="hub-main" href="connected.html"' in ix, 'hub link missing'
    for href, acc, body in re.findall(r'<a class="tile" href="([^"#?]+\.html)[^"]*"[^>]*style="--acc:(#[0-9a-fA-F]{6})">(.*?)</a>', ix, re.S):
        if any(c['file'] == href for c in cards):
            continue
        h3 = re.search(r'<h3>(.*?)</h3>', body, re.S).group(1)
        cards.append({'file': href, 'title': html.unescape(re.sub('<[^>]+>', '', h3)), 'color': acc})
    assert len(cards) > 1, 'no tiles found'
    return cards

SHORT = {'connected.html': 'התמונה המחוברת', 'fashion.html': 'אופנה', 'food.html': 'מזון וקמעונאות',
         'restaurants.html': 'מסעדנות', 'realestate.html': 'נדל״ן', 'cars.html': 'רכב', 'banks.html': 'בנקאות',
         'insurance.html': 'ביטוח ופיננסים', 'telecom.html': 'תקשורת וסלולר', 'tourism.html': 'תיירות ותעופה',
         'payments.html': 'תשלומים', 'capital-markets.html': 'שוק ההון', 'nonbank-credit.html': 'אשראי חוץ-בנקאי',
         'energy.html': 'אנרגיה', 'hitech.html': 'הייטק ויצוא', 'health.html': 'בריאות',
         'government.html': 'ממשלה ורשויות', 'home-electronics.html': 'אלקטרוניקה ובית',
         'logistics-imports.html': 'לוגיסטיקה ויבוא', 'food-producers.html': 'יצרני מזון',
         'defense.html': 'תעשייה ביטחונית', 'education.html': 'חינוך', 'state-revenue.html': 'הכנסות המדינה', 'entertainment.html': 'בידור ותרבות'}

async def harvest(files):
    out = {}
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=CHROME, args=['--no-sandbox'])
        pg = await b.new_page(viewport={'width': 1400, 'height': 900})
        for f in files:
            await pg.goto('file://' + os.path.join(ROOT, f), wait_until='load')
            await pg.wait_for_timeout(1200)
            out[f] = await pg.evaluate(JS, SEL)
        await b.close()
    return out

def main():
    ixp = os.path.join(ROOT, 'index.html')
    ix = open(ixp, encoding='utf8').read()
    cards = index_cards(ix)
    raw = asyncio.run(harvest([c['file'] for c in cards]))
    errors, dash, allnorm, pubs = [], [], {}, set()
    for c in cards:
        items, seen, excluded = [], set(), 0
        for t in raw[c['file']]:
            k = norm(t)
            if k in seen:
                continue
            seen.add(k)
            cat = classify(t)
            if cat == 'int':
                excluded += 1
                continue
            if cat == 'oth':
                errors.append(f'unclassified in {c["file"]}: {t[:90]}')
            items.append([cat, t])
            allnorm.setdefault(k, cat)
            pubs.add(canon_pub(first_seg(t)))
        if not items:
            errors.append(f'no sources found in {c["file"]}')
        cnt = {k: sum(1 for x in items if x[0] == k) for k, _, _ in CATS}
        dash.append({'file': c['file'], 'name': SHORT.get(c['file'], c['title']), 'color': c['color'],
                     'n': len(items), 'cnt': cnt, 'excl': excluded, 'items': items})
    total = sum(d['n'] for d in dash)
    bycat = {k: sum(d['cnt'][k] for d in dash) for k, _, _ in CATS}
    if sum(bycat.values()) != total:
        errors.append('category sum does not reconcile with total')
    uniq = len(allnorm)
    prim = bycat['gov'] + bycat['co']
    data = {'asOf': date.today().strftime('%d.%m.%Y'), 'cats': CATS, 'total': total, 'unique': uniq,
            'publishers': len(pubs), 'primary': prim, 'bycat': bycat,
            'excluded': sum(d['excl'] for d in dash), 'dash': dash}
    json.dump(data, open(os.path.join(ROOT, 'gen', 'sources.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    for d in dash:
        print(f'{d["n"]:4} {d["file"]:24} {d["cnt"]}')
    print('TOTAL', total, 'UNIQUE', uniq, 'PUBLISHERS', len(pubs), 'PRIMARY', prim, bycat)
    if errors:
        print('\n'.join('GATE: ' + e for e in errors))
        sys.exit(1)
    open(ixp, 'w', encoding='utf8').write(inject(ix, data))

# ---------- index injection ----------
def chip_inject(ix, data):
    for d in data['dash']:
        ix = re.sub(r'(<span class="srcchip" data-f="' + re.escape(d['file']) + r'">)[^<]*(</span>)', lambda m: m.group(1) + f'{d["n"]} מקורות' + m.group(2), ix)
    return ix

def inject(ix, data):
    tpl = open(os.path.join(ROOT, 'gen', 'sources_census.tpl.html'), encoding='utf8').read()
    block = tpl.replace('/*@@DATA@@*/null', json.dumps(data, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    block = block.replace('@@TOTAL@@', str(data['total'])).replace('@@ASOF@@', data['asOf'])
    block = '<!--SRC-CENSUS:START-->' + block + '<!--SRC-CENSUS:END-->'
    assert '<!--SRC-CENSUS:START-->' in ix, 'census marker missing in index.html'
    ix = re.sub(r'<!--SRC-CENSUS:START-->.*?<!--SRC-CENSUS:END-->', lambda m: block, ix, flags=re.S)
    return chip_inject(ix, data)

if __name__ == '__main__':
    main()
