# analyse tim2 output. Criteria fixed before the run:
#  timing: |T1-(P1-P0)-M| after calibration <= 32 ticks (0.1 us) for all shots; content: dumped words == reference(TS) + 2 zero words; refusals: words=0
import sys,re; import os; P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'; sys.path[:0]=[P+'epon']; import mkdelta
N=open(P+'tools/state_names.txt').read().split(); t=re.sub(r'[^\n\x20-\x7e]','',open(sys.argv[1],errors='replace').read()); M32=0xffffffff
sg=lambda x:(x&M32)-(1<<32 if (x&M32)>>31 else 0); sh=[]
for m in re.finditer(r'^RG (\w+) words=(-?\d+) err=(\w+) free=(\d+)\| ([0-9a-f ]+)',t,re.M):
    v=[int(x,16) for x in m[5].split()]
    if len(v)!=len(N): print('BAD LINE',m[1],len(v)); continue
    sh.append((m[1],int(m[2]),m[3],int(m[4]),dict(zip(N,v))))
cap={m[1]:[int(x,16) for x in re.findall('[0-9a-f]{8}',''.join(l for l in m[2].split('\n') if re.fullmatch('[0-9a-f]+',l)))   # whole lines only: kernel/daemon log lines can land between dump lines
 ] for m in re.finditer(r'^@@CAP (\w+)\n(.*?)^@@CAPEND',t,re.M|re.S)}
prev=None; good=[]; cont=[]
for n,w,err,fr,s in sh:
    d={k:s[k]-prev[k] for k in N if k[:2]=='C_' and prev and s[k]!=prev[k]}; fired=(d.get('C_FIRED',0)==1 and 'C_TMO' not in d) if prev else s['C_FIRED']==1 and s['C_TMO']==0
    e=sg(s['T1']-((s['P1']-s['P0'])&0xffffff)-s['M']); good.append((n,e,s['TS'],fired and w==462,n in cap)); c=''
    if n in cap: r=mkdelta.words(s['TS'],sync_blocks=188)+[0,0]; g=cap[n]; cont.append((g==r,s['TS'])); c='content==ref(TS) %s (%d words, %d differ)'%(g==r,len(g),sum(a!=b for a,b in zip(g,r)))
    print('%-6s words=%4d err=%s lead=%6d rnd=%5d F=%6d'%(n,w,err[-1],s['SIMLEAD'],(s['M']-s['T_IN']-s['SIMLEAD'])&M32,s['F']),'| start error=%6d ticks (%.3f us) patch=%d ticks grant lead=%d'%(e,e*0.0032,sg(s['T_PATCH']-s['T_IN']),sg(s['M']-s['T_GRANT'])) if fired else '| not fired','|',d or '',c); prev=s
ok=[e for n,e,_,f,_ in good if f and n!='cal0']; un=0
for g,ts in cont: un|=ts
print('fired shots after calibration',len(ok),'error min/max ticks',min(ok,default=None),max(ok,default=None),'| contents exact',sum(g for g,_ in cont),'of',len(cont),'| time stamp bits seen set: %08x'%un)
print('silent shots (words=0):',[n for n,w,*_ in sh if w==0])
