# Time-stamp patch table: burst(ts) = burst(0) XOR sum of D[i] over set bits i of ts (scrambler, CRC-32 and RS are linear over GF(2)).
import os,sys,random; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from epon_tx import build_burst,pack32
def words(ts,**k): return pack32(build_burst(timestamp=ts,**k)[0],'Hm')
def table(**k):
    b=words(0,**k); d=[[x^y for x,y in zip(b,words(1<<i,**k))] for i in range(32)]
    idx=[j for j in range(len(b)) if any(r[j] for r in d)]; lo,hi=min(idx),max(idx); return b,lo,hi-lo+1,[r[lo:hi+1] for r in d]
def apply(b,lo,n,d,ts):
    o=list(b)
    for i in range(32):
        if ts>>i&1:
            for j in range(n): o[lo+j]^=d[i][j]
    return o
if __name__=='__main__':
    k=dict(sync_blocks=188); b,lo,n,d=table(**k); print('words',len(b),'patch from',lo,'count',n,'table words',32*n)
    bad=0; R=random.Random(1)
    for ts in [0,1,0xffffffff,0x12345678]+[R.getrandbits(32) for _ in range(400)]: bad+=apply(b,lo,n,d,ts)!=words(ts,**k)
    print('time stamps tried 404, wrong',bad); d2=[r[:] for r in d]; d2[3][20]^=1; print('control with one flipped table bit, wrong of 32:',sum(apply(b,lo,n,d2,1<<i)!=words(1<<i,**k) for i in range(32)))
    print('info',build_burst(**k)[1])
