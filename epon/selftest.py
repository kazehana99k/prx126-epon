#!/usr/bin/env python3
"""Self-test: IEEE 802.3av Annex 76A vectors, UNH-IOL CRC-8 example, round trips."""
import random, zlib
from epon_tx import *
from epon_rx import decode, find_delimiters, rs_syndromes, codeword_octets, dist, is_ebd
T1='''02-57-78-EE-77-CB-80-37 B5-5A-DC-1F-B6-59-F3-3A 7B-AA-D3-A1-FB-F0-3E-05 67-33-FF-71-41-48-8D-63 6B-DC-63-C3-90-00-60-1C
0E-C7-0D-73-0C-07-92-BE 3B-B1-CF-78-C3-D5-22-89 66-DF-89-9C-13-38-CB-DE AD-2E-EE-2B-0F-7A-6C-40 31-BF-92-0A-48-29-5E-8C
E7-EE-3E-0F-63-0B-46-01 22-4A-39-2F-2D-09-A0-14 A1-73-B8-E4-AE-50-6B-D8 A2-B6-3A-8E-2E-FC-3A-96 83-FD-46-A7-3B-2A-26-AD
3B-06-88-7D-7E-85-B7-2A 38-9F-34-A2-00-42-E5-FA 33-D2-29-70-F5-8C-02-DB EE-DD-86-54-5E-FD-02-F8 43-B4-2C-78-09-2A-BA-19
73-B6-F5-F8-24-D1-BD-B6 BB-44-0B-CD-9F-AA-78-6B EA-62-61-C3-9F-97-1C-19 74-4A-46-F1-52-48-41-73 4F-30-61-EB-98-22-55-8D
AA-C8-3C-C9-CC-01-51-34 58-15-A4-1B-1D-E8-DB-B2'''.split()                                              # table 76A-1
T4='''00;00;00;80;C0;15;9E;FB;DD;32;E0;8D;5A;2D;EE;0F DB;AC;79;1D;7B;AA;D3;A1;FB;F0;3E;05;CE;66;FE;E3
82;90;1A;C7;AC;71;8F;0D;43;02;80;71;70;38;6E;98 63;38;90;F4;B5;13;FB;8C;37;5C;2D;92;C8;EC;3B;91
73;02;67;D9;5B;AB;8B;FB;CA;83;1E;1B;90;98;5F;49 05;A4;14;2F;46;E7;EE;3E;0F;63;0B;46;01;44;94;72
5E;5A;12;40;29;84;CE;E1;92;BB;42;AD;61;13;B5;D5 71;74;E1;D7;B1;34;D8;6F;74;BA;A3;62;D2;6A;C7;00
B1;CF;AF;F0;56;05;CE;27;8D;28;80;50;B9;BE;19;E9 14;B8;7A;46;81;6D;EE;DD;86;54;5E;FD;02;F8;86;68
59;F0;12;54;74;33;CC;D9;D6;E3;93;44;F7;DA;DA;25 5A;68;FE;54;C5;5B;A3;2E;16;36;FC;79;C9;91;81;4E
C9;28;5E;0A;29;68;CE;13;4C;D8;3A;A6;48;55;23;55 64;9E;64;E6;80;28;1A;58;15;A4;1B;1D;E8;DB;B2'''    # table 76A-4
T7=(('00','7E-62-35-FB-DB-9F-5E-8E'),('11','FD-B2-81-3E-F9-1D-9B-1A'),('11','32-1E-70-CF-DD-C2-2C-54'),('00','43-F1-00-78-3C-4F-BD-F4'))  # 76A-7
def ck(n,c): print(('ok   ' if c else 'FAIL '),n); assert c
bl=[[1,0]+bytes_to_bits(bytes.fromhex(x.replace('-',''))) for x in T1]
ck('76A-1 -> 76A-4 (29 zero bits, sync bit <1>, LSB first)', fec_payload(bl)==bytes.fromhex(T4.replace(';','').replace('\n','')))
ck('76A-7 parity octets and parity sync headers', parity_blocks(bl)==[[int(h[0]),int(h[1])]+bytes_to_bits(bytes.fromhex(p.replace('-',''))) for h,p in T7])
s=[x for b in bl for x in b[2:]]; d=[s[i]^s[i-39]^s[i-58] for i in range(58,len(s))]
ck('76A-1 descrambles to 26 IDLE blocks', all(d[64*i-58:64*i+6]==IDLE[2:] for i in range(1,27)))
sc=Scrambler(sum(s[6+i]<<i for i in range(58))); ck('scrambler regenerates 76A-1 from IDLE', [sc.block(IDLE) for _ in range(26)]==bl[1:])
ck('UNH-IOL CRC-8 example', crc8_epon(bytes.fromhex('D55555FFFF'))==0x23)
PK=bytes.fromhex('08002077 05380e8b 00000000 08004500 00281c66 00001b06 9ed70000 594d0000 68d13928 4aeb0000 30770000 7a0c5012 1ed26284 00000000 00000000 93ebf779')
WV='''1e00000080f0ff7b 7815adaaaa163062 08e181c56e7c766a e6302880ccaaf48d 83ee49ae6d93db2c f34670db825a9074 1e51796b1a257ac5 411fbfd40c44ca4a 09281 2d2b52d3f2c 4992dec8b3330e32 2aa33ac8d7ad99b5'''.replace('09281 2','092812').split()
sc=Scrambler((1<<58)-1); v=[sc.block(x) for x in [IDLE]+frame_blocks(b'\x55'*7+b'\xd5',PK)]
ck('802.3ae Walker 64-octet frame: S/D/T blocks, sync headers, scrambled output',[bits_to_bytes(x[2:]).hex() for x in v]==WV and [x[0] for x in v]==[1,1]+[0]*8+[1])
ck('   and its FCS octet order',zlib.crc32(PK[:-4]).to_bytes(4,'little')==PK[-4:])
ck('SP/BD octets', bits_to_bytes(SP[2:]).hex()=='bf4018e5c549bb59' and bits_to_bytes(BD[2:]).hex()=='6bf8d812d858e4ab')
run=(SP*3+BD); ck('SP->BD min distance %d (source says 30), both balanced'%min(dist(run[i:i+66],BD) for i in range(198)), min(dist(run[i:i+66],BD) for i in range(198))==30 and sum(SP)==sum(BD)==33)
for sb in (16,64,187):
    for e in EBD:
        b,i=build_burst(sync_blocks=sb,ebd=e); ck('sync %d ebd %s: %d bits'%(sb,e,len(b)), len(b)==burst_bits(sb)==66*(sb+35)); r=decode(b); ck('   decodes, end '+str(r['end']), r['frames'][0]['fcs_ok'] and r['frames'][0]['crc8_ok'] and r['end']==e and r['end_bit']==len(b)-198)
R=random.Random(1); n=0
for t in range(150):
    kw=dict(mac='02:00:00:00:00:%02x'%R.randrange(256),timestamp=R.getrandbits(32),pending_grants=R.randrange(256),discovery_info=R.getrandbits(16),laser_on=R.randrange(256),laser_off=R.randrange(256),sync_blocks=R.choice((1,16,40)),seed=R.getrandbits(58),ebd=R.choice(list(EBD)),codewords=R.choice((1,2,3)))
    b,i=build_burst(**kw); od=R.choice(ORDERS); inv=R.random()<.5; bs=R.random()<.5; b2=unpack32(pack32(b,od,0,inv,bs),od,inv,bs); assert b2[:len(b)]==b
    x=[R.randrange(2) for _ in range(R.randrange(300))]+b2+[R.randrange(2) for _ in range(200)]; off=len(x)-200-len(b2)+66*kw['sync_blocks']
    for c in range(kw['codewords']):                            # up to 16 wrong octets per codeword
        base=off+66+2046*c
        for j in R.sample(range(27),R.randrange(0,16)): x[base+66*j+2+R.randrange(64)]^=1
    for k in R.sample(range(66),R.randrange(0,8)): x[off+k]^=1  # damaged delimiter
    r=decode(x); f=r['frames'][0]; assert r['offset']==off and f['frame']==i['frame'] and f['fcs_ok'] and f['crc8_ok'] and r['end']==kw['ebd'] and len(r['codewords'])==kw['codewords'],(t,kw,r['offset'],off); n+=1
ck('%d random bursts: random offset, word order, polarity, bit errors'%n,True)
b,_=build_burst(sync_blocks=16); bad=b[:]; q=17*66
for j in range(20): bad[q+66*j+30]^=1
r=decode(bad); ck('20 wrong octets in one codeword is reported as uncorrectable', r['codewords'][0]['corrected'] is None)
