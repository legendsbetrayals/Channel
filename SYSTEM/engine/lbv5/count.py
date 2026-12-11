import re,sys
s=open(sys.argv[1]).read()
lines=[l for l in s.split('\n') if re.match(r'^L\d{3}',l)]
txt=lambda l: re.sub(r'\[S\d+\]|\[BEAT\]|DOT \d.*|PAYOFF.*| LENS.*| AWAY.*|\(.*?\)','',l.split('|',1)[1]).strip()
vo=[l for l in lines if 'VOICE:' not in l]; face=[l for l in vo if 'FACE' in l.split('|')[0]]
w=sum(len(txt(l).split()) for l in vo); fw=sum(len(txt(l).split()) for l in face)
print(sys.argv[1].split('/')[-2],'words',w,'face',fw,f'{100*fw/w:.1f}%','face lines',len(face),'voice lines',len(lines)-len(vo),'runtime %.2f min'%(((w+35)/2.4+12+0.35*len(lines)+0.85*s.count('[BEAT]'))/60),'max sent',max(len(x.split()) for l in vo for x in re.split(r'(?<=[.?!])\s',txt(l))))
