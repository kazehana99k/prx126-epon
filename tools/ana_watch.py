# result of a watcher run at tap 0x2000: decode the kept frames; addresses only as short hashes, payload never printed
import re,hashlib,sys,collections
t=open(sys.argv[1],errors='replace').read(); h=lambda b:hashlib.md5(b).hexdigest()[:6]
m=re.search(r'^WL 8808.*nostart ([0-9a-f]+) (.*)$',t,re.M); c=[int(x,16) for x in m[2].split()]; print('8808 %d  8809 %d  other %d  kept %d  nostart %d'%tuple(c[:5]))
for l in t.split('\n'):
    m=re.match(r'^WF (\d+) (.*)$',l)
    if not m or int(m[1])>=c[3]: continue
    w=[int(v,16) for v in m[2].split()]; ty=w[1]&0x3ff; best=None
    for hi in (1,-1):
        bl=[(w[1+2*k],w[1+2*k+hi]) for k in range(0,15) if 1+2*k+hi<32]; o=b''; end=None; syn=[a&3 for a,_ in bl]
        for k,(a,b) in enumerate(bl):
            v=(a|b<<32)>>2; d=(v&(1<<62)-1).to_bytes(8,'little')
            if k==0: o+=d[1:] if ty==0x1e1 else d[5:]
            elif a&3==2: o+=d
            else: end=(k,d[0]); j={0x87:0,0x99:1,0xaa:2,0xb4:3,0xcc:4,0xd2:5,0xe1:6,0xff:7}.get(d[0]); o+=d[1:1+(j or 0)]; break
        f=o[7:] if ty==0x1e1 else o[3+4:]; et=f[12:14].hex(); r=(et in('88e5','888e','8808','8809','0800','86dd','0806','8100','88a8'),hi,et,f,end,o)
        if best is None or r[0]: best=r
    _,hi,et,f,end,o=best
    if len(f)<20: print('WF',m[1],'no frame start in this fragment'); continue
    pre=o[:7] if ty==0x1e1 else o[:7]
    print('WF',m[1],'start %03x hi%+d'%(ty,hi),'preamble',pre.hex(),'DA',('mc ' if f[0]&1 else 'uni ')+h(f[:6]),'SA',h(f[6:12]),'type',et,('tci/an %02x sl %02x pn %s'%(f[14],f[15],f[16:20].hex()) if et=='88e5' else ''),'octets',len(f),'end',end)
