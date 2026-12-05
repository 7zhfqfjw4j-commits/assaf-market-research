#!/bin/bash
set -e
R=/home/claude/7zhfqfjw4j-commits/assaf-market-research; S=/home/claude/site
cd $R; git fetch -q origin; git reset -q --hard origin/main
cp *.html CHANGELOG.md README.md sw.js manifest.webmanifest $S/
cd /home/claude
mkdir -p /home/claude/hub; cp $R/hub/extra.css /home/claude/hub/extra.css  # build_gen.py and build_xc.py read it
for p in fashion food restaurants realestate cars banks insurance telecom tourism payments education state-revenue; do python3 scripts/build_xc.py $p >/dev/null; done
python3 scripts/fix_connected.py
python3 scripts/fix_dupconcl.py
python3 scripts/build_uni.py >/dev/null
python3 - <<'PY'
import re,subprocess
S='/home/claude/site/'
s=open(S+'CHANGELOG.md',encoding='utf8').read()
last=re.search(r'^## 2026\.12\.05([a-z])',s,re.M).group(1); nv='2026.12.05'+chr(ord(last)+1)
entry=open('/home/claude/uni/changelog_entry.md',encoding='utf8').read().replace('## VER','## '+nv)
k=s.index('\n## ')+1; s=s[:k]+entry+s[k:]; open(S+'CHANGELOG.md','w',encoding='utf8').write(s)
w=open(S+'sw.js').read(); w=re.sub(r"amr-2026\.12\.05[a-z]","amr-"+nv,w); open(S+'sw.js','w').write(w)
i=open(S+'index.html',encoding='utf8').read(); i=re.sub(r'(גרסה <b><bdi dir="ltr">)2026\.12\.05[a-z]',r'\g<1>'+nv,i); open(S+'index.html','w',encoding='utf8').write(i)
open('/tmp/nv','w').write(nv); print(nv)
PY
cd $S; rm -f assaf-market-research-pwa.zip; zip -q assaf-market-research-pwa.zip *.html CHANGELOG.md README.md manifest.webmanifest sw.js apple-touch-icon.png favicon-32.png icon-192.png icon-512.png maskable-512.png
cp *.html CHANGELOG.md sw.js assaf-market-research-pwa.zip $R/; mkdir -p $R/xc $R/uni $R/scripts
cp /home/claude/xc/*.py /home/claude/xc/*.json /home/claude/xc/xc_engine.js $R/xc/; cp /home/claude/uni/*.js /home/claude/uni/*.css $R/uni/; mkdir -p $R/hub; cp /home/claude/hub/extra.css $R/hub/
cp /home/claude/scripts/{build_xc.py,build_uni.py,gate_all.py,gate_stk.py,test_xc.py,reapply.sh,audit_site.py,fix_connected.py,fix_dupconcl.py} $R/scripts/
