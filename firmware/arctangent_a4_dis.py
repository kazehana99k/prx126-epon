import struct,re
# ARCtangent-A4 disassembler written for this project. load(PATH) takes your own copy of the PON firmware image.
def load(path):
    r=open(path,'rb').read(); W=struct.unpack('>%dI'%(len(r)//4),r); i=0; S=[]; rest=None
    while i+4<=len(W)-1:
        a,b,c,d=W[i:i+4]
        if a^b!=0xffffffff or c^d!=0xffffffff: rest=(i,W[i:]); break
        S.append((d,list(W[i+4:i+4+b]))); i+=4+b
    return S,rest,W
R=lambda r:{26:'gp',27:'fp',28:'sp',29:'ilink1',30:'ilink2',31:'blink',60:'lp_count'}.get(r,'r%d'%r)
CC=['','eq','ne','pl','mi','c','nc','v','nv','gt','ge','lt','le','hi','ls','pnz']+['cc%d'%i for i in range(16,32)]
SO={0:'flag',1:'asr',2:'lsr',3:'ror',4:'rrc',5:'sexb',6:'sexw',7:'extb',8:'extw',9:'swap',10:'norm'}
AL={8:'add',9:'adc',10:'sub',11:'sbc',12:'and',13:'or',14:'bic',15:'xor',16:'asl',17:'lsr',18:'asr',19:'ror',20:'mul64',21:'mulu64',30:'max',31:'min'}
Z=['','b','w','?']
sx=lambda v,b:v-(1<<b) if v>>(b-1)&1 else v
def dis(w,nx,pc):
    """-> (text, size, target, info)"""
    o=w>>27;a=w>>21&63;b=w>>15&63;c=w>>9&63;sh=sx(w&511,9)
    lim=False
    def f(r):
        nonlocal lim
        if r in(61,63): return ('i',sh)
        if r==62: lim=True; return ('l',nx)
        return ('r',r)
    s=lambda x:R(x[1]) if x[0]=='r' else ('0x%x'%x[1] if x[0]=='l' else str(x[1]))
    imm=lambda *r:any(x in(61,63) for x in r)
    if o in(4,5,6):
        t=(pc+4+sx(w>>7&0xfffff,20)*4)&0xffffffff
        return ({4:'b',5:'bl',6:'lp'}[o]+CC[w&31]+['','.d','.jd','.?'][w>>5&3]+' 0x%x'%t,4,t,(o,w&31,w>>5&3))
    if o==7:
        x=f(b); return (('jl' if w>>9&1 else 'j')+CC[w&31]+['','.d','.jd','.?'][w>>5&3]+(' [%s]'%s(x) if x[0]=='r' else ' '+s(x)),8 if lim else 4,x[1] if lim else None,('j',w>>9&1,x))
    if o==0:
        x,y=f(b),f(c); return ('ld%s%s%s %s,[%s,%s]'%(Z[w>>1&3],'.x' if w&1 else '','.a' if w>>3&1 else '',R(a),s(x),s(y)),8 if lim else 4,None,('ld',a,x,y))
    if o==1:
        x=f(b)
        if w>>13&1: return ('lr %s,[%s]'%(R(a),s(x) if b!=63 and b!=61 else hex(w&511)),8 if lim else 4,None,('lr',a))
        y=('i',sh) if b not in(61,63) else ('i',0)
        return ('ld%s%s%s %s,[%s,%d]'%(Z[w>>10&3],'.x' if w>>9&1 else '','.a' if w>>12&1 else '',R(a),s(x),y[1]),8 if lim else 4,None,('ld',a,x,y))
    if o==2:
        x,y=f(b),f(c)
        if w>>25&1: return ('sr %s,[%s]'%(s(y),s(x)),8 if lim else 4,None,('sr',))
        off=sh if b not in(61,63) else 0
        return ('st%s%s %s,[%s,%d]'%(Z[w>>22&3],'.a' if w>>24&1 else '',s(y),s(x),off),8 if lim else 4,None,('st',y,x,off))
    if o==3:
        if c==63: return ('brk/sleep/swi %x'%(w&511),4,None,('x',))
        x=f(b); d=R(a) if a<61 else '0'
        return (SO.get(c,'so%d'%c)+' %s,%s'%(d,s(x)),8 if lim else 4,None,('so',c,a,x))
    if w==0x7fffffff: return('nop',4,None,('nop',))
    x,y=f(b),f(c); fl=(b==61 or c==61 or a==61) if imm(b,c) else w>>8&1; cc='' if imm(b,c) else CC[w&31]
    d=R(a) if a<61 else '0'; m=AL.get(o,'op%x'%o)
    t='%s%s%s %s,%s,%s'%(m,'.'+cc if cc else '','.f' if fl else '',d,s(x),s(y))
    if o==12 and b==c: t='mov%s%s %s,%s'%('.'+cc if cc else '','.f' if fl else '',d,s(x))
    if o==10 and a==63 and fl: t='cmp %s,%s'%(s(x),s(y))
    return (t,8 if lim else 4,None,('al',o,a,x,y,cc))
