#!/usr/bin/env python3
"""Patch our routines into the stock PON firmware (RAM copy only) and refresh jobs/pair_mk.sh.

usage: python3 firmware/build_image.py prx_xpon_fw_b.bin [-o patched.bin] [--update-job]

The stock file is NOT in this repository: copy /lib/firmware/prx_xpon_fw_b.bin from your own stick
(md5 73f0a56589ec2101514c1c6d37071a13, version xpon 3.21.0.3.16). Any other version is refused,
because every address below belongs to that version.
Layout: hook 0x453c0 -> reg.py -> vm.py -> pair.py -> original function 0x4fb14.
"""
import sys,os,struct,hashlib,gzip,base64,textwrap,re,argparse
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import pair,vm,reg; from arcasm import Asm; from fwimg import words,parse,M
STOCK='73f0a56589ec2101514c1c6d37071a13'; CODE,LIMIT=0x4a880,0x4ba00; ST,RT,VST=0x96010,0x96060,0x96400; HOOKOLD=0x2814ea00; RET=0x380f8000
def code():
    w=list(pair.build(CODE,ST,RT)[0]); VC=CODE+4*len(w); w+=list(vm.build(VC,VST,CODE)[0]); RC=CODE+4*len(w); w+=list(reg.build(RC,VC)[0])
    assert CODE+4*len(w)<=LIMIT; h=Asm(pair.HOOK); h.bl(RC); h.link(); return w,h.w[0],(CODE,VC,RC,CODE+4*len(w))
def patch(path):
    if hashlib.md5(open(path,'rb').read()).hexdigest()!=STOCK: sys.exit('not the supported stock firmware (md5 differs), stop')
    W=words(path); R,_=parse(W); i0,k,n,d,p=R[0]; assert d==0x40000 and k=='lit' and sum(W[:-1])&M==W[-1]
    w,hook,at=code(); N=list(W); ix=lambda a:p+(a-d)//4
    assert W[ix(pair.HOOK)]==HOOKOLD; N[ix(pair.HOOK)]=hook
    N[ix(0x4a860)]=RET                      # the console command "debugpon" reaches this function: return at once
    for i,x in enumerate(w): N[ix(CODE)+i]=x
    N[-1]=sum(N[:-1])&M; return struct.pack('>%dI'%len(N),*N),w,hook,N[-1],at
def update_job(w,hook,csum,md):
    f=os.path.join(HERE,'..','jobs','pair_mk.sh'); s=open(f).read(); o=lambda x:''.join('\\%03o'%c for c in struct.pack('>I',x))
    blob='\n'.join(textwrap.wrap(base64.b64encode(gzip.compress(struct.pack('>%dI'%len(w),*w),9,mtime=0)).decode(),76))
    s,n=re.subn(r"(base64 -d > /tmp/c.gz <<'B64'\n).*?(\nB64\n)",lambda m:m[1]+blob+m[2],s,count=1,flags=re.S); assert n==1
    v=[RET,hook,csum]; s,n=re.subn(r"printf '((?:\\\d{3}){4})' \| dd of=/tmp/scan.bin",lambda m:"printf '%s' | dd of=/tmp/scan.bin"%o(v.pop(0)),s); assert n==3
    old=re.search(r'want (\w{32})',s)[1]; open(f,'w').write(s.replace(old,md))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('stock'); a.add_argument('-o'); a.add_argument('--update-job',action='store_true'); a=a.parse_args()
    img,w,hook,csum,at=patch(a.stock); md=hashlib.md5(img).hexdigest(); print('pair %x  vm %x  reg %x  end %x  words %d  md5 %s'%(at+(len(w),md)))
    if a.o: open(a.o,'wb').write(img)
    if a.update_job: update_job(w,hook,csum,md); print('jobs/pair_mk.sh updated')
