import re
for n in ['education','state-revenue']:
  p=f'/home/claude/site/{n}.html';s=open(p,encoding='utf8').read()
  m=re.search(r'<section id="x-concl" data-lead=.*?</section>',s,re.S)
  if m:
    assert '<section' not in m.group(0)[10:], n
    s=s[:m.start()]+s[m.end():]; open(p,'w',encoding='utf8').write(s); print('stripped',n)
