#!/usr/bin/env python3
"""epon_rx.py - decode a received 10GBASE-PR upstream burst from bits with unknown offset (and unknown word order).

decode(bits) finds BURST_DELIMITER, checks/corrects RS(255,223), descrambles, decodes 64b/66b, checks CRC-8 and FCS.
CLI: epon_rx.py FILE   (32-bit hex words, any whitespace; '#' starts a comment). All word orders and both
polarities are tried unless --order is given. MAC addresses other than the test MAC are masked unless --show-mac.
Delimiter limit (< 12 wrong bits) and the end-of-burst rule (two blocks together < 11 wrong bits) are from 802.3av D2.0 76.2.3.1.1.
"""
import sys, zlib
from epon_tx import (BD, EBD, PARITY_SH, ORDERS, EXP, LOG, gmul, bytes_to_bits, bits_to_bytes, unpack32, crc8_epon)

BD_MAX_ERR, EBD_MAX_ERR = 11, 10
def dist(a, b): return sum(x != y for x, y in zip(a, b))
def as_int(v): return int(''.join(map(str, v)), 2) if v else 0
def find_delimiters(bits, max_err=BD_MAX_ERR):
    """[(offset, wrong bits)], best first. Offset is the first bit of the 66-bit delimiter."""
    n = len(bits); x = as_int(bits); r = as_int(BD); m = (1 << 66) - 1; o = []
    for i in range(n - 65):
        e = bin(((x >> (n - 66 - i)) & m) ^ r).count('1')
        if e <= max_err: o.append((i, e))
    return sorted(o, key=lambda t: (t[1], t[0]))

def rs_syndromes(cw):
    s = []
    for j in range(32):
        a = 0
        for c in cw: a = gmul(a, EXP[j]) ^ c
        s.append(a)
    return s
def rs_decode(cw):
    """255 octets -> (corrected octets, number of corrected octets) or (cw, None) when uncorrectable."""
    S = rs_syndromes(cw)
    if not any(S): return bytes(cw), 0
    C, B, L, m, b = [1], [1], 0, 1, 1                              # Berlekamp-Massey, lowest power first
    for n in range(32):
        d = S[n]
        for i in range(1, L + 1):
            if i < len(C): d ^= gmul(C[i], S[n - i])
        if d == 0: m += 1; continue
        k = gmul(d, EXP[255 - LOG[b]]); T = C[:]
        C = C + [0] * (len(B) + m - len(C))
        for i, c in enumerate(B): C[i + m] ^= gmul(k, c)
        if 2 * L <= n: L, B, b, m = n + 1 - L, T, d, 1
        else: m += 1
    while len(C) > 1 and C[-1] == 0: C.pop()
    if L > 16 or len(C) - 1 != L: return bytes(cw), None
    W = [0] * 32
    for i in range(32):
        for j in range(min(i + 1, len(C))): W[i] ^= gmul(C[j], S[i - j])
    out = list(cw); cnt = 0
    for p in range(255):                                          # p = power of x of the octet
        xi = EXP[(255 - p) % 255]; v = 0; y = 1
        for c in C: v ^= gmul(c, y); y = gmul(y, xi)
        if v: continue
        num = 0; y = 1
        for c in W: num ^= gmul(c, y); y = gmul(y, xi)
        den = 0; y = 1; x2 = gmul(xi, xi)
        for i in range(1, len(C), 2): den ^= gmul(C[i], y); y = gmul(y, x2)
        if not den: return bytes(cw), None
        out[254 - p] ^= gmul(gmul(num, EXP[255 - LOG[den]]), EXP[p]); cnt += 1    # first root a^0
    if cnt != L or any(rs_syndromes(out)): return bytes(cw), None
    return bytes(out), cnt

def codeword_octets(blocks31):
    v = [0] * 29
    for b in blocks31[:27]: v += b[1:]
    for b in blocks31[27:]: v += b[2:]
    return bits_to_bytes(v)
def is_ebd(b1, b2):
    return next((k for k, e in EBD.items() if dist(b1, e) + dist(b2, e) <= EBD_MAX_ERR), None)

TERM = {0x87: 0, 0x99: 1, 0xaa: 2, 0xb4: 3, 0xcc: 4, 0xd2: 5, 0xe1: 6, 0xff: 7}
def parse_blocks(blocks):
    """(kind string per block, list of (preamble, frame)). Blocks are descrambled; the first one is not decodable."""
    kinds, frames, cur = ['?'], [], None
    for b in blocks[1:]:
        p = bits_to_bytes(b[2:])
        if b[1]: kinds.append('D'); cur = cur + p if cur is not None else None; continue
        t = p[0]
        if t == 0x1e: kinds.append('I' if not any(p[1:]) else 'e')
        elif t == 0x78: kinds.append('S'); cur = b'\x55' + p[1:]
        elif t == 0x33: kinds.append('s'); cur = b'\x55' + p[5:]
        elif t in TERM:
            kinds.append('T')
            if cur is not None: cur += p[1:1 + TERM[t]]; frames.append((cur[:8], cur[8:]))
            cur = None
        else: kinds.append('x')
    return ''.join(kinds), frames

def decode_at(bits, off, bd_err=0):
    pos = off + 66; pay, cws, end = [], [], None
    while True:
        if len(bits) - pos >= 132:
            end = is_ebd(bits[pos:pos + 66], bits[pos + 66:pos + 132])
            if end: break
        if len(bits) - pos < 2046: break
        bl = [bits[pos + 66 * i:pos + 66 * i + 66] for i in range(31)]
        sh = sum(b[0] == b[1] for b in bl[:27]) + sum(tuple(b[:2]) != h for b, h in zip(bl[27:], PARITY_SH))
        cw, fixed = rs_decode(codeword_octets(bl)); cws.append(dict(bad_sync_headers=sh, corrected=fixed))
        if fixed is None and len(cws) > 1: cws.pop(); break          # ran off the end of the burst
        v = bytes_to_bits(cw)[29:29 + 27 * 65]
        pay += [[1 - v[65 * i], v[65 * i]] + v[65 * i + 1:65 * i + 65] for i in range(27)]; pos += 2046
    r = dict(offset=off, bd_errors=bd_err, codewords=cws, end=end, end_bit=pos, frames=[], kinds='')
    if pay:
        s = [x for b in pay for x in b[2:]]
        d = [0] * 58 + [s[i] ^ s[i - 39] ^ s[i - 58] for i in range(58, len(s))]
        r['kinds'], fr = parse_blocks([b[:2] + d[64 * i:64 * i + 64] for i, b in enumerate(pay)])
        for pre, f in fr:
            r['frames'].append(dict(preamble=pre, frame=f, sld_ok=pre[2:3] == b'\xd5', crc8_ok=len(pre) == 8 and crc8_epon(pre[2:7]) == pre[7],
                                    fcs_ok=len(f) >= 64 and zlib.crc32(f[:-4]).to_bytes(4, 'little') == f[-4:]))
    return r
def score(r): return (sum(f['fcs_ok'] for f in r['frames']), sum(c['corrected'] is not None for c in r['codewords']), -r['bd_errors'])
def decode(bits, max_candidates=8):
    c = [decode_at(bits, o, e) for o, e in find_delimiters(bits)[:max_candidates]]
    return max(c, key=score) if c else None

def describe(r, show_mac=False):
    if r is None: return 'no burst delimiter found'
    m = lambda b: b.hex(':') if show_mac or b == bytes.fromhex('020000000001') or b[0] & 1 else 'xx:xx:xx:xx:xx:xx (masked)'
    o = ['delimiter at bit %d, wrong bits %d, end of burst: %s at bit %d' % (r['offset'], r['bd_errors'], r['end'], r['end_bit'])]
    for i, c in enumerate(r['codewords']):
        o.append('codeword %d: parity %s, corrected octets %s, bad sync headers %d' % (i, 'FAIL' if c['corrected'] is None else 'ok', c['corrected'], c['bad_sync_headers']))
    o.append('blocks: ' + r['kinds'] + '   (? = first block, only used to synchronise the descrambler)')
    for x in r['frames']:
        f, p = x['frame'], x['preamble']
        o.append('preamble %s  SLD %s  LLID 0x%04x (mode %d)  CRC-8 %s' % (p.hex(), 'ok' if x['sld_ok'] else 'BAD', int.from_bytes(p[5:7], 'big') & 0x7fff, p[5] >> 7, 'ok' if x['crc8_ok'] else 'ok only without SLD' if crc8_epon(p[3:7]) == p[7] else 'BAD'))
        o.append('frame %d octets, FCS %s, DA %s, SA %s, type %s' % (len(f), 'ok' if x['fcs_ok'] else 'BAD', m(f[:6]), m(f[6:12]), f[12:14].hex()))
        if f[12:14] == b'\x88\x08':
            op = int.from_bytes(f[14:16], 'big'); o.append('MPCP opcode %d%s, timestamp 0x%08x' % (op, ' REGISTER_REQ' if op == 4 else '', int.from_bytes(f[16:20], 'big')))
            if op == 4: o.append('flags %d, pending grants %d, discovery information 0x%04x, laser on %d TQ, laser off %d TQ' % (f[20], f[21], int.from_bytes(f[22:24], 'big'), f[24], f[25]))
    return '\n'.join(o)

if __name__ == '__main__':
    a = sys.argv[1:]; show = '--show-mac' in a; od = a[a.index('--order') + 1] if '--order' in a else None
    fn = next(x for i, x in enumerate(a) if not x.startswith('--') and (i == 0 or a[i - 1] != '--order'))
    w = [int(x, 16) for l in open(fn) for x in l.split('#')[0].split()]; best = None
    for order in ([od] if od else ORDERS):
        for inv in (False, True):
            r = decode(unpack32(w, order, inv))
            if r and (best is None or score(r) > score(best[0])): best = (r, order, inv)
    print('words', len(w)); print('order %s inverted %s' % best[1:] if best else 'no order fits'); print(describe(best[0] if best else None, show))
