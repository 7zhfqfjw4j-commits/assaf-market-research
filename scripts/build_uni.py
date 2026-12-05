import re,sys,glob,os
J=open('/home/claude/uni/uni.js').read();C=open('/home/claude/uni/uni.css').read();H=open('/home/claude/uni/head.css').read()
SW='<script>'+open('/home/claude/uni/split.js').read()+'</script>'
OLD={'banks','cars','fashion','food','insurance','realestate','restaurants','telecom'}
for f in sorted(glob.glob('/home/claude/site/*.html')):
  n=os.path.basename(f)[:-5]
  if n=='index' or n.startswith('_'): continue
  s=open(f,encoding='utf8').read()
  s=re.sub(r'<!--uni-start-->.*?<!--uni-end-->','',s,flags=re.S)
  sw=0
  for m in reversed(list(re.finditer(r'<script>/\* split-wide v[0-9].*?</script>',s,re.S))):
    if sw==0: s=s[:m.start()]+SW+s[m.end():]
    else: s=s[:m.start()]+s[m.end():]
    sw+=1
  css=C+(H if n in OLD else '')
  extra=SW if sw==0 else ''
  blk=f'<!--uni-start-->{extra}<style id="uni-css">{css}</style><script id="uni-js">{J}</script><!--uni-end-->'
  i=s.rfind('</body>'); s=s[:i]+blk+s[i:]
  open(f,'w',encoding='utf8').write(s); print(n,'split-fixed' if sw else '', 'head' if n in OLD else '')
