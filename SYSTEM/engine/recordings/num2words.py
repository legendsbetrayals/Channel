O='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split()
T='x x twenty thirty forty fifty sixty seventy eighty ninety'.split()
def c(n):
    if n<20:return O[n]
    if n<100:return T[n//10]+(' '+O[n%10] if n%10 else '')
    if n<1000:return O[n//100]+' hundred'+(' '+c(n%100) if n%100 else '')
    if n<10**6:return c(n//1000)+' thousand'+(' '+c(n%1000) if n%1000 else '')
    return c(n//10**6)+' million'+(' '+c(n%10**6) if n%10**6 else '')
def num2words(n,to=None):
    if to=='year' and n%100: return c(n//100)+(' o ' if n%100<10 else ' ')+c(n%100)
    if to=='year': return c(n//100)+' hundred'
    s=c(n)
    if to=='ordinal':
        a=s.split();ir={'one':'first','two':'second','three':'third','five':'fifth','eight':'eighth','nine':'ninth','twelve':'twelfth'};w=a[-1];a[-1]=ir.get(w) or (w[:-1]+'ieth' if w.endswith('y') else w+'th');s=' '.join(a)
    return s
