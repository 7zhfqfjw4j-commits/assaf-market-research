import json
PAL={'blue':'#4e8fe0','green':'#9bd65f','coral':'#e5566a','violet':'#a070e0','teal':'#2fb59a','sand':'#ecd572','steel':'#6b7689','rose':'#e8a0d8','sky':'#9fd6f0','orange':'#f29a4a'}
ORDER=['blue','orange','teal','violet','green','coral','sand','sky','rose','steel']
def cols(n): return [PAL[ORDER[i]] for i in range(n)]
YL=[str(y) for y in range(2015,2026)]
def save(sid,cfg):
    json.dump(cfg,open(f'/home/claude/gen/{sid}.json','w',encoding='utf8'),ensure_ascii=False); print('saved',sid)
def r1(x): return None if x is None else round(x,1)
def cagr(a,b,n): return ((b/a)**(1/n)-1)*100
