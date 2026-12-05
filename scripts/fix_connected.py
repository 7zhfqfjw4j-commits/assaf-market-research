p='/home/claude/site/connected.html';s=open(p,encoding='utf8').read()
M={'cm':'capital-markets','nb':'nonbank-credit','en':'energy','hi':'hitech','he':'health','el':'home-electronics','gv':'government','df':'defense','ag':'food-producers','lg':'logistics-imports'}
import re
for k,v in M.items():
  if f'id="g-{k}"' in s or f"'g-'+" in s and False: pass
  s=s.replace(f'<a href="#g-{k}">',f'<a href="{v}.html" title="דשבורד מלא">')
open(p,'w',encoding='utf8').write(s)
