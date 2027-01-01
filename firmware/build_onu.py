#!/usr/bin/env python3
"""Patch the registration responder (onu.py) into the stock PON firmware (RAM copy only) and refresh jobs/onu_mk.sh and jobs/onu_load.sh.

usage: python3 firmware/build_onu.py prx_xpon_fw_b.bin [-o patched.bin] [--update-job]

Same stock file and the same rules as build_image.py. Layout: hook 0x453c0 -> onu.py -> original function 0x4fb14.
Two functions of the stock firmware are turned into plain returns: 0x4a860 (console command that reaches the patched area)
and 0x5c714 (the main loop used it to empty the allocation queue 0x10c03 in every pass).
"""
import sys,os,struct,hashlib,gzip,base64,textwrap,re,argparse
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import onu; from arcasm import Asm; from fwimg import words,parse,M
STOCK='73f0a56589ec2101514c1c6d37071a13'; CODE,NXT,HOOK,LIMIT=0x4a880,0x4fb14,0x453c0,0x4ba00; RET=0x380f8000
def patch(path):
    if hashlib.md5(open(path,'rb').read()).hexdigest()!=STOCK: sys.exit('not the supported stock firmware (md5 differs), stop')
    W=words(path); R,_=parse(W); i0,k,n,d,p=R[0]; assert d==0x40000 and k=='lit' and sum(W[:-1])&M==W[-1]; ix=lambda a:p+(a-d)//4
    w=list(onu.build(CODE,NXT)[0]); assert CODE+4*len(w)<=LIMIT; h=Asm(HOOK); h.bl(CODE); h.link(); N=list(W)
    assert W[ix(HOOK)]==0x2814ea00 and W[ix(0x5c714)]==0x100e3e04; N[ix(HOOK)]=h.w[0]; N[ix(0x4a860)]=RET; N[ix(0x5c714)]=RET
    for i,x in enumerate(w): N[ix(CODE)+i]=x
    N[-1]=sum(N[:-1])&M; return struct.pack('>%dI'%len(N),*N),w,[RET,RET,h.w[0],N[-1]]
def update_jobs(w,v,md):
    f=os.path.join(HERE,'..','jobs','onu_mk.sh'); s=open(f,encoding='utf-8').read(); o=lambda x:''.join('\\%03o'%c for c in struct.pack('>I',x)); v=list(v)
    blob='\n'.join(textwrap.wrap(base64.b64encode(gzip.compress(struct.pack('>%dI'%len(w),*w),9,mtime=0)).decode(),76))
    s,n=re.subn(r"(base64 -d > /tmp/z.gz <<'B64'\n).*?(\nB64\ngzip -dc /tmp/z.gz > /tmp/c.bin)",lambda m:m[1]+blob+m[2],s,count=1,flags=re.S); assert n==1
    s,n=re.subn(r"printf '((?:\\\d{3}){4})' \| dd of=/tmp/scan.bin",lambda m:"printf '%s' | dd of=/tmp/scan.bin"%o(v.pop(0)),s); assert n==4
    old=re.search(r'"\$m" = (\w{32})',s)[1]; open(f,'w',encoding='utf-8').write(s.replace(old,md))
    f=os.path.join(HERE,'..','jobs','onu_load.sh'); s=open(f,encoding='utf-8').read(); assert s.count(old)==1; open(f,'w',encoding='utf-8').write(s.replace(old,md))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('stock'); a.add_argument('-o'); a.add_argument('--update-job',action='store_true'); a=a.parse_args()
    img,w,v=patch(a.stock); md=hashlib.md5(img).hexdigest(); print('code words',len(w),'end %x'%(CODE+4*len(w)),'md5',md)
    if a.o: open(a.o,'wb').write(img)
    if a.update_job: update_jobs(w,v,md); print('jobs/onu_mk.sh and jobs/onu_load.sh updated')
