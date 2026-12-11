import re,sys
def load(p): return open(p).read()
def after(s,key,block):
    i=s.index('\n'+key); j=s.find('\n\n',i+1); return s[:j]+'\n'+block.strip('\n')+s[j:]
def renum(s):
    ids=re.findall(r'^(L\d{3}[a-z]?|LX\d\d)(?=[ |])',s,flags=re.M); m={}
    for n,x in enumerate(ids,1): m[x]=f'L{n:03d}'
    return re.sub(r'^(L\d{3}[a-z]?|LX\d\d)(?=[ |])',lambda g:m[g.group(1)],s,flags=re.M)
def rep(s,a,b):
    assert a in s, a[:60]; return s.replace(a,b)
def setline(s,lid,new):
    m=re.search(r'^'+lid+r'( FACE)? \| .*$',s,flags=re.M); assert m,lid
    return s[:m.start()]+new+s[m.end():]
def drop(s,lid):
    m=re.search(r'^'+lid+r'( FACE)? \| .*?\n(?: \|.*\n)*\n?',s,flags=re.M); assert m,lid
    return s[:m.start()]+s[m.end():]
