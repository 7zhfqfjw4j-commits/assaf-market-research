import re,sys,glob,os
J=open('/home/claude/uni/uni.js').read()+'\n'+open('/home/claude/uni/srclink.js').read();C=open('/home/claude/uni/uni.css').read();H=open('/home/claude/uni/head.css').read()
E=open('/home/claude/site/energy.html',encoding='utf8').read()
SW=re.search(r'<script>/\* split-wide v1.*?</script>',E,re.S).group(0)
assert 'const sy=scrollY' in SW
OLD={'banks','cars','fashion','food','insurance','realestate','restaurants','telecom'}
for f in sorted(glob.glob('/home/claude/site/*.html')):
  n=os.path.basename(f)[:-5]
  if n=='index' or n.startswith('_'): continue
  s=open(f,encoding='utf8').read()
  s=re.sub(r'<!--uni-start-->.*?<!--uni-end-->','',s,flags=re.S)
  m=re.search(r'<script>/\* split-wide v1.*?</script>',s,re.S)
  sw=0
  if m and 'const sy=scrollY' not in m.group(0): s=s[:m.start()]+SW+s[m.end():]; sw=1
  css=C+(H if n in OLD else '')
  blk=f'<!--uni-start--><style id="uni-css">{css}</style><script id="uni-js">{J}</script><!--uni-end-->'
  i=s.rfind('</body>'); s=s[:i]+blk+s[i:]
  open(f,'w',encoding='utf8').write(s); print(n,'split-fixed' if sw else '', 'head' if n in OLD else '')
