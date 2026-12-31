# PON FW image parser. Records: [~n,n,~addr,addr] + n literal words, or [n,~n,~addr,addr] + 1 word used to fill n words. Big-endian words.
# Last record is a 0-length fill at 0x48 whose value is the image checksum = 32-bit sum of all previous words.
import struct
M=0xffffffff
def words(p):
    r=open(p,'rb').read(); assert len(r)%4==0; return list(struct.unpack('>%dI'%(len(r)//4),r))
def parse(W):
    i=0; R=[]
    while i+4<=len(W):
        a,b,c,d=W[i:i+4]
        if a^b!=M or c^d!=M: break
        if b<a: R.append((i,'lit',b,d,i+4)); i+=4+b
        else: R.append((i,'fill',a,d,i+4)); i+=5
    return R,i
def memory(W):
    R,_=parse(W); m={}
    for _,k,n,d,p in R:
        for j in range(n): m[d+4*j]=W[p+j] if k=='lit' else W[p]
    return m
