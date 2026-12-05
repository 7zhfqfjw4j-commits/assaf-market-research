import json
CL=[str(y) for y in range(2019,2026)]; YL=[str(y) for y in range(2015,2026)]
def reb(a): return [round(x/a[0]*100,1) for x in a]
def save(n,c): json.dump(c,open(f'/home/claude/xc/{n}.json','w',encoding='utf8'),ensure_ascii=False); print('saved',n)
AUD=lambda extra: extra+[{'w':'מסקנות ותוכנית','t':'פרשנות / אומדן','h':'מבוססות על נתוני הדשבורד ועל סדרות בנק ישראל','r':'🟠'}]
