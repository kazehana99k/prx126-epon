#!/usr/bin/env python3
"""epon_tx.py - build one complete 10GBASE-PR (10G-EPON, 10.3125 GBd) ONU upstream burst
carrying one MPCP REGISTER_REQ, as a list of bits in line order (index 0 is sent first).

Burst (in 66-bit blocks):  [laser_on x SP] [sync x SP] [BD] N x (27 data + 4 parity) [3 x EBD]
Codeword 0 data blocks:    IDLE IDLE S D*8 T0 IDLE...   (always whole codewords, filled with IDLE)

Sources (P = checked by selftest against an official vector or against recorded line data, S = read in
a named public document, U = not confirmed in the published standard text):
 SP, BD bit sequence  S  3av_0807_effenberger_1 p2/p4; 3av_0809_remein_1 (default values of cl. 76)
 EBD = '10' x 99      S  802.3av D2.0 comments 1672/2123/2320; US 8102851 ('10' repeated 99 times)
                      U  hajduczenia_3ca_4_0718 says "all zeros (similar to 10G-EPON)": ebd='zeros' selects that.
                         D2.0 comments 1671/2320/2321: zeros was the older text, replaced by 1010... in July 2008. D2.0 fig. 76-19:
                         the OLT looks at EBD only while locked, after the whole codeword, so a wrong choice should not lose the frame
 3 EBD blocks         S  3av_0807_kramer_1 (TERMINATOR_LENGTH = 3), comments 1671/2320
 BD, then 2 IDLE inside FEC codeword 0   S  802.3av D2.0 76.2.2.5
 SP/BD/EBD unscrambled, not in FEC       S  3av_0807_kramer_1 (output process), US 8571069 table
 RS(255,223), 29 zero bits, sync bit <1> only, LSB-first octets, parity headers 00 11 11 00
                      P  802.3av Annex 76A tables 76A-1..76A-8 (www.ieee802.org/3/av/online_resources)
 scrambler x^58+x^39+1 (cl. 49.2.6), runs over data blocks only, skips parity
                      P  table 76A-1 descrambles to IDLE blocks; continuity over parity: recorded downstream
 preamble 55 55 D5 55 55 LLIDhi LLIDlo CRC8, CRC-8 x^8+x^2+x+1 init 0 over octets 3..7
                      P  UNH-IOL "Preamble modifications for 1000BASE-PX networks" worked example (0x23)
                      S  coverage "SLD (offset 3) through LLID (offset 7)", init 0, /S/ in lane 0: IEEE 802.3bn draft D0.10 101.2.4.2,
                         stated there to be modelled on 76.2 (10G-EPON); Wireshark packet-epon.c checks the same 5 octets
 LLID 0x7FFE, mode bit 0 for an unregistered 10G ONU   S  802.3av D1.3 PICS FS2/FS3, D2.1 table 77-9
 REGISTER_REQ layout, discovery information bits       S  802.3cs 20190717-PCS p13 (fig. 77-34, table 77-6)
 S0 / data / T0 / IDLE block formats, scrambler        P  802.3ae walker_1_0700 p9 (64-octet frame test vector)
 T1..T7 type octets (not used by REGISTER_REQ)         S  802.3ae walker_1_0700 p5
 scrambler state at burst start                        S/inferred: the scrambler keeps running on blocks that SP/BD replace
                                                       (US 8571069), so its state is arbitrary; IDLE 0 re-synchronises the OLT
 register store: 66*(sync+35) bits. 512 words: up to 213 sync blocks. 1023 words: 461 sync blocks fill it exactly.
 rounding of syncTime (e.g. 75 TQ = 187.5 blocks)      U  rounded up here
"""
import zlib

# ---- constants, written in transmission order (leftmost bit first) -------------------------------------
def _b(s): return [int(c) for c in s if c in '01']
SP  = _b('10 1111 1101 0000 0010 0001 1000 1010 0111 1010 0011 1001 0010 1101 1101 1001 1010')
BD  = _b('01 1101 0110 0001 1111 0001 1011 0100 1000 0001 1011 0001 1010 0010 0111 1101 0101')
EBD = {'1010': [1, 0] * 33, 'zeros': [0] * 66}
PARITY_SH = ((0, 0), (1, 1), (1, 1), (0, 0))
SH_DATA, SH_CTRL = (0, 1), (1, 0)
FEC_D, FEC_P, EBD_BLOCKS, TQ_BITS = 27, 4, 3, 165        # 16 ns * 10.3125 GBd = 165 bits = 2.5 blocks
BROADCAST_LLID_10G = 0x7FFE
MPCP_DA = bytes.fromhex('0180c2000001')
TEST_MAC = '02:00:00:00:00:01'

# ---- bit helpers ---------------------------------------------------------------------------------------
def bytes_to_bits(b): return [(x >> i) & 1 for x in b for i in range(8)]            # LSB of each octet first
def bits_to_bytes(v): return bytes(sum(v[i + j] << j for j in range(8)) for i in range(0, len(v), 8))

# ---- RS(255,223), GF(256) polynomial 0x11D, roots a^0..a^31 --------------------------------------------
EXP = [0] * 512; LOG = [0] * 256; _x = 1
for _i in range(255):
    EXP[_i] = _x; LOG[_x] = _i; _x = (_x << 1) ^ (0x11D if _x & 0x80 else 0)
for _i in range(255, 512): EXP[_i] = EXP[_i - 255]
def gmul(a, b): return EXP[LOG[a] + LOG[b]] if a and b else 0
_G = [1]
for _i in range(32):                                       # highest power first
    _n = _G + [0]
    for _j, _c in enumerate(_G): _n[_j + 1] ^= gmul(_c, EXP[_i])
    _G = _n
def rs_parity(data):
    assert len(data) == 223
    r = [0] * 32
    for d in data:
        f = d ^ r[0]; r = r[1:] + [0]
        if f:
            for i in range(32): r[i] ^= gmul(f, _G[i + 1])
    return bytes(r)

def fec_payload(blocks27):
    """27 blocks of 66 bits -> 223 octets: 29 zero bits, then per block sync bit <1> and the 64 payload bits."""
    v = [0] * 29
    for b in blocks27: v += b[1:]
    return bits_to_bytes(v)
def parity_blocks(blocks27):
    p = bytes_to_bits(rs_parity(fec_payload(blocks27)))
    return [list(PARITY_SH[i]) + p[64 * i:64 * i + 64] for i in range(4)]

# ---- MAC / RS layer ------------------------------------------------------------------------------------
def crc8_epon(octets):
    """x^8+x^2+x+1, init 0, octets LSB first; X7 is sent first, so the register is bit-reversed into the octet."""
    r = 0
    for bit in bytes_to_bits(octets):
        f = bit ^ (r >> 7); r = ((r << 1) & 0xff) ^ (0x07 if f else 0)
    return int('{:08b}'.format(r)[::-1], 2)
def epon_preamble(llid=BROADCAST_LLID_10G, mode=0, crc8_from=3):
    """crc8_from: first octet (counted from 1) covered by CRC-8. 3 = SLD, as published. 4 is only an experiment:
    it is the one natural variant that gives the 0x80 seen in octet 8 of the stick's receive FIFO (may be a status byte)."""
    p = bytes([0x55, 0x55, 0xD5, 0x55, 0x55, (mode << 7) | (llid >> 8) & 0x7f, llid & 0xff])
    return p + bytes([crc8_epon(p[crc8_from - 1:])])
def register_req(mac=TEST_MAC, timestamp=0, pending_grants=1, discovery_info=0x0022,
                 laser_on=0x20, laser_off=0x20, flags=1):
    """64-octet MAC frame with FCS. flags 1 = register, 3 = deregister. discovery_info 0x0022 = 10G capable + 10G attempt."""
    m = bytes.fromhex(mac.replace(':', '')); assert len(m) == 6
    f = (MPCP_DA + m + b'\x88\x08' + b'\x00\x04' + (timestamp & 0xffffffff).to_bytes(4, 'big')
         + bytes([flags, pending_grants]) + discovery_info.to_bytes(2, 'big') + bytes([laser_on, laser_off]) + bytes(34))
    assert len(f) == 60
    return f + zlib.crc32(f).to_bytes(4, 'little')

# ---- 64b/66b (unscrambled) -----------------------------------------------------------------------------
def ctrl(payload8): return list(SH_CTRL) + bytes_to_bits(payload8)
IDLE = ctrl(b'\x1e' + bytes(7))
def frame_blocks(preamble, frame):
    """/S/ in lane 0 of the block (type 0x78). /T/ position follows from the length."""
    out = [ctrl(b'\x78' + preamble[1:])]
    n = len(frame) // 8
    out += [list(SH_DATA) + bytes_to_bits(frame[8 * i:8 * i + 8]) for i in range(n)]
    k = len(frame) - 8 * n
    out.append(ctrl(bytes([(0x87, 0x99, 0xaa, 0xb4, 0xcc, 0xd2, 0xe1, 0xff)[k]]) + frame[8 * n:] + bytes(7 - k)))
    return out

class Scrambler:
    """1 + x^39 + x^58, self-synchronising. state: last 58 line bits, oldest first (any value is legal at burst start,
    the receiver re-synchronises in the first IDLE block)."""
    def __init__(self, seed=0x2AAF0F3355A5C31 & ((1 << 58) - 1)): self.s = [(seed >> i) & 1 for i in range(58)]
    def bits(self, v):
        o = []
        for d in v:
            x = d ^ self.s[58 - 39] ^ self.s[0]; self.s = self.s[1:] + [x]; o.append(x)
        return o
    def block(self, b): return b[:2] + self.bits(b[2:])

# ---- burst ---------------------------------------------------------------------------------------------
def tq_to_blocks(tq): return -(-tq * TQ_BITS // 66)         # rounded up
def build_burst(mac=TEST_MAC, timestamp=0, pending_grants=1, discovery_info=0x0022, laser_on=0x20, laser_off=0x20,
                flags=1, sync_blocks=64, laser_on_blocks=0, lead_idle=2, llid=BROADCAST_LLID_10G, seed=None,
                ebd='1010', ebd_blocks=EBD_BLOCKS, codewords=None, frame=None, crc8_from=3):
    """Returns (bits, info). laser_on/laser_off are the values reported in the frame (time quanta);
    laser_on_blocks is how many extra SP blocks to send in front while the laser is still rising."""
    assert lead_idle >= 2 and sync_blocks >= 0 and laser_on_blocks >= 0 and len(frame or bytes(60)) >= 60
    frame = frame or register_req(mac, timestamp, pending_grants, discovery_info, laser_on, laser_off, flags)
    data = [IDLE] * lead_idle + frame_blocks(epon_preamble(llid, 0, crc8_from), frame)
    n = max(codewords or 1, -(-len(data) // FEC_D)); data += [IDLE] * (n * FEC_D - len(data))
    sc = Scrambler() if seed is None else Scrambler(seed); fec = []
    for c in range(n):
        cw = [sc.block(b) for b in data[FEC_D * c:FEC_D * (c + 1)]]
        fec += cw + parity_blocks(cw)
    blocks = [SP] * (laser_on_blocks + sync_blocks) + [BD] + fec + [EBD[ebd]] * ebd_blocks
    bits = [x for b in blocks for x in b]
    first = laser_on_blocks + sync_blocks + 1
    return bits, dict(blocks=len(blocks), bits=len(bits), codewords=n, ns=len(bits) / 10.3125, tq=len(bits) / TQ_BITS,
                      fec_start_bit=first * 66, da_first_bit=(first + lead_idle + 1) * 66 + 2, frame=frame)
def burst_bits(sync_blocks, laser_on_blocks=0, codewords=1): return 66 * (laser_on_blocks + sync_blocks + 1 + 31 * codewords + 3)

# ---- packing. Same names as the project: H/L = which 16-bit half goes first, m/l = MSB or LSB first in it ------
ORDERS = ('Hm', 'Hl', 'Lm', 'Ll')     # 'Hm' = plain MSB-first word, 'Ll' = plain LSB-first word
def _pos(order):
    half = (16, 0) if order[0] == 'H' else (0, 16)
    return [h + (15 - i if order[1] == 'm' else i) for h in half for i in range(16)]
def pack32(bits, order='Hm', pad=0, invert=False, byteswap=False):
    p = _pos(order); out = []
    v = [b ^ int(invert) for b in bits]; v += [pad ^ int(invert)] * (-len(v) % 32)
    for i in range(0, len(v), 32):
        w = sum(v[i + k] << p[k] for k in range(32))
        out.append(int.from_bytes(w.to_bytes(4, 'big'), 'little') if byteswap else w)
    return out
def unpack32(words, order='Hm', invert=False, byteswap=False):
    p = _pos(order); o = []
    for w in words:
        if byteswap: w = int.from_bytes(w.to_bytes(4, 'big'), 'little')
        o += [((w >> k) & 1) ^ int(invert) for k in p]
    return o

if __name__ == '__main__':
    import argparse
    a = argparse.ArgumentParser(description='print a REGISTER_REQ burst as 32-bit hex words, 8 per line')
    I = lambda s: int(s, 0)
    for n, d in (('timestamp', 0), ('pending-grants', 1), ('discovery-info', 0x22), ('laser-on', 0x20), ('laser-off', 0x20),
                 ('sync-blocks', 64), ('laser-on-blocks', 0), ('crc8-from', 3), ('seed', None)): a.add_argument('--' + n, type=I, default=d)
    a.add_argument('--mac', default=TEST_MAC); a.add_argument('--ebd', choices=list(EBD), default='1010')
    a.add_argument('--order', choices=ORDERS, default='Hm'); a.add_argument('--invert', action='store_true')
    a.add_argument('--plain', action='store_true', help='one word per line, no header'); a.add_argument('--byteswap', action='store_true'); a.add_argument('--pad', type=int, choices=(0, 1), default=0)
    v = vars(a.parse_args()); order, inv, bs, pad = (v.pop(k) for k in ('order', 'invert', 'byteswap', 'pad')); plain = v.pop('plain')
    bits, info = build_burst(**v); w = pack32(bits, order, pad, inv, bs)
    if plain: print('\n'.join('%08x' % x for x in w)); raise SystemExit
    print('# blocks %(blocks)d bits %(bits)d = %(ns).1f ns = %(tq).2f TQ, FEC from bit %(fec_start_bit)d, DA from bit %(da_first_bit)d' % info, 'words', len(w), 'order', order)
    for i in range(0, len(w), 8): print(' '.join('%08x' % x for x in w[i:i + 8]))
