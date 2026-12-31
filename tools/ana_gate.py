# analyse gate_dry / gate_real output. Criteria fixed before the run (after the calibration shot):
#  dry (step 1 word): start error within +-10 word clocks; real (step 5.16 words, cal shot has the same rounding): spread around the mean within +-21 words (4 MPCP ticks, 64 ns); no drift.
#  P1-P0 must be 1..462, else the self-check reading (not the timing) is bad. A constant offset up to the smallest ts->read is not excluded by this test; start inside the granted window; TS = start + TSOFF; dumped 462 words exact; controls silent
import sys,re,hashlib; import os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path[:0]=[P+'epon']; import mkdelta
N=open(P+'tools/state_names.txt').read().split(); t=re.sub(r'[^\n\x20-\x7e]','',open(sys.argv[1],errors='replace').read()); M32=0xffffffff
sg=lambda x:(x&M32)-(1<<32 if (x&M32)>>31 else 0); sh=[]
gt={m[1]:(float(m[2]),[int(x,16) for x in m[3].split()]) for m in re.finditer(r'^GT (\w+) ([\d.]+) ((?:[0-9a-f]{8} ){4})',t,re.M)}
for m in re.finditer(r'^RG (\w+) words=(-?\d+) err=(\w+) free=(\d+)\| ([0-9a-f ]+)',t,re.M):
    v=[int(x,16) for x in m[5].split()]
    if len(v)!=len(N): print('BAD LINE',m[1],len(v)); continue
    sh.append((m[1],int(m[2]),dict(zip(N,v))))
cap={m[1]:[int(x,16) for x in re.findall('[0-9a-f]{8}',''.join(l for l in m[2].split('\n') if re.fullmatch('[0-9a-f]+',l)))] for m in re.finditer(r'^@@CAP (\w+)\n(.*?)^@@CAPEND',t,re.M|re.S)}
md=dict(re.findall(r'^MD (\w+) (\w{32})',t,re.M)); mdn=0; prev=None; bad=0; E=[]; ok=tot=un=0; win=[]; age=[]
for n,w,s in sh:
    d={k:s[k]-(prev[k] if prev else 0) for k in N if k[:2]=='C_' and s[k]!=(prev[k] if prev else 0)}; prev=s; fired=d.get('C_FIRED')==1 and 'C_TMO' not in d; line='%-6s words=%4d'%(n,w)
    if fired:
        g=gt[n][1]; st=((g[1]&0xffffff)<<8)|g[2]>>24; ln=(g[2]>>8)&0xffff; e=sg(s['T1']-s['M'])*s['MUL']/32-((s['P1']-s['P0'])&0xffffff); off=sg(s['M']-st); inw=0<=off<=ln-s['BLEN'] and s['TS']==(s['M']+s['TSOFF'])&M32
        line+=' | error %8.1f words (%.0f ns) | ts->read %d start-ts %d window %d offset %d in window %s | patch %d grant lead %d (clock ticks)'%(e,e*3.103,s['AGE'],sg(st-g[0]),ln,off,inw,sg(s['T_PATCH']-s['T_IN']),sg(s['M']-s['T_GRANT']))
        pd=(s['P1']-s['P0'])&0xffffff
        if not 1<=pd<=462: line+=' BAD SELF-CHECK READING'; bad+=1
        elif n!='cal0': E.append((gt[n][0],e,w)); win.append(inw); age.append(s['AGE'])
    if n in cap: r=mkdelta.words(s['TS'],sync_blocks=188)+[0,0]; c=cap[n]==r or md.get(n)==hashlib.md5(''.join('%08x\n'%x for x in r).encode()).hexdigest(); mdn+=n in md and md[n]==hashlib.md5(''.join('%08x\n'%x for x in r).encode()).hexdigest(); tot+=1; ok+=c; un|=s['TS']; line+=' | content %s'%(c or '%d differ of %d'%(sum(a!=b for a,b in zip(cap[n],r)),len(cap[n])))
    print(line,'|',d)
if E:
    t0=E[0][0]; k=len(E); mx=sum(a-t0 for a,_,_ in E)/k; my=sum(b for _,b,_ in E)/k; vx=sum((a-t0-mx)**2 for a,_,_ in E) or 1; sl=sum((a-t0-mx)*(b-my) for a,b,_ in E)/vx
    print('SUMMARY shots',k,'over %.1f s'%(E[-1][0]-t0),'error words min %.1f max %.1f mean %.1f'%(min(b for _,b,_ in E),max(b for _,b,_ in E),my),'drift %.2f words/s (%.4f ppm)'%(sl,sl/322.265625),'| all 462 words',all(w==462 for *_,w in E),'| in window',sum(win),'of',k,'| spread around mean +-%.1f words'%max(abs(b-my) for _,b,_ in E),'| ts->read ticks sorted',sorted(age),'| bad readings',bad,'| content exact',ok,'of',tot,'(by md5 computed on the stick:',mdn,')')
print('silent:',[n for n,w,_ in sh if w==0])
