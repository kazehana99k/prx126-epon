#!/usr/bin/env python3
# 棒子串口中转：代替 screen。你能正常看和打字；cmd/ 里出现的 .sh 会自动发给棒子执行，结果写进 out/。
# 只跟串口说话，不会在这台电脑上执行任何命令。退出：Ctrl+]
import os, sys, re, time, glob, tty, termios, select, fcntl
BASE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work')   # work/ 不进 git
os.makedirs(BASE, exist_ok=True)
CMD, OUT = os.path.join(BASE, 'cmd'), os.path.join(BASE, 'out')
# 写闪存、改设置、碰发射侧的命令默认拒绝；ALWAYS 里的带 --allow-write 也拒绝
ALWAYS = [r'/dev/(mtd|ubi)', r'\bmtd\b', r'nandwrite|flash_erase|flashcp|\bubi(format|mkvol|rmvol|updatevol|detach|attach|rename)',
          r'fw_setenv|fwenv_set|\bset_8311|\buci\s+(set|commit|delete|add)', r'sysupgrade|firstboot|jffs2reset|firmware-upgrade', r'\bpasswd\b|/etc/shadow',
          r'\bpon\s+(rs|register_set)\s+(0x)?(48|1000a|3f8[89ab]|3fe[0-6])\s']   # 写闪存、改系统设置、红线寄存器：带 --allow-write 也拒绝。只是粗略防呆
DENY = [r'/dev/(mtd|ubi)', r'\bmtd\b', r'nandwrite|flash_erase|flashcp|\bubi(format|mkvol|rmvol|updatevol|detach|attach|rename)',
        r'fw_setenv|fwenv_set|\bset_8311|\buci\s+(set|commit|delete|add)', r'sysupgrade|firstboot|jffs2reset|firmware-upgrade',
        r'\bdd\b.*\bof=', r'(dd|cat|hexdump|od|strings)\b[^\n]*/dev/k?mem',   # read() 内核代码区会让内核崩溃重启，只能用 mmr 的 mmap 方式
         r'\brm\s+-\w*r', r'\bpasswd\b|/etc/shadow', r'>\s*/(etc|lib|usr|ptconf|overlay|sys)\b',
        r'\bpon\s+(rs|register_set)\s+(?!0x[01]?[0-9a-f]{1,4}\s)',      # 只许写接收侧的明文地址，0x2xxxx 是发射侧
        r'\bpon\s+(bs|bit_set)\b', r'tx_enable|tx_disable|test_pattern_enable|loop_cfg_set|optic_cfg_set']
ALLOW = '--allow-write' in sys.argv

def port():
    if len(sys.argv) > 1 and not sys.argv[1].startswith('--'): return sys.argv[1]
    p = sorted(glob.glob('/dev/cu.usbserial*') + glob.glob('/dev/cu.wchusbserial*') + glob.glob('/dev/ttyUSB*'))
    if not p: sys.exit('没找到串口板，检查 USB。')
    return p[0]

def openport(p):
    try: fd = os.open(p, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
    except OSError as e: sys.exit('打不开 %s：%s（旧的 screen 还占着？）' % (p, e.strerror))
    try: fcntl.ioctl(fd, termios.TIOCEXCL)
    except OSError: pass
    tty.setraw(fd); a = termios.tcgetattr(fd)
    a[2] |= termios.CLOCAL | termios.CREAD; a[4] = a[5] = termios.B115200
    termios.tcsetattr(fd, termios.TCSANOW, a); return fd

def put(path, text):
    with open(path + '.tmp', 'w', encoding='utf-8') as f: f.write(text)
    os.replace(path + '.tmp', path)

def main():
    p = port(); fd = openport(p); log = open(os.path.join(BASE, 'serial.log'), 'ab', buffering=0)
    si = sys.stdin.fileno(); so = sys.stdout.fileno(); old = termios.tcgetattr(si) if os.isatty(si) else None
    os.makedirs(CMD, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    print('已连接 %s。放着别关就行，按 Ctrl+] 退出。' % p, flush=True)
    if old: tty.setraw(si)
    tail = b''; job = None; beat = 0; nudge = time.time(); t_rx = 0; t_tx = 0; txq = b'\r'
    def say(s): os.write(so, ('\r\n[中转] ' + s + '\r\n').encode())
    try:
        while True:
            r, _, _ = select.select([fd, si], [], [], 0.02)
            if fd in r:
                try: d = os.read(fd, 4096)
                except BlockingIOError: d = b''
                except OSError: say('串口断了（USB 拔了？）'); break
                if d:
                    t_rx = time.time(); os.write(so, d); log.write(d); tail = (tail + d)[-4000:]
                    if job: job['buf'] += d
            if si in r:
                k = os.read(si, 256)
                if not k or b'\x1d' in k: break
                txq += k
            now = time.time()
            if txq and now - t_tx > 0.012:            # 慢慢发，避免对方丢字
                try: n = os.write(fd, txq[:16]); txq = txq[n:]
                except BlockingIOError: pass
                t_tx = now
            # 去掉固件自己打印的日志行，再看最后停在哪
            t = re.sub(rb'\[8311\][^\n]*\n?', b'', tail.replace(b'\r', b'')).rstrip()
            last = t.rsplit(b'\n', 1)[-1]
            ready = last.startswith(b'root@') and last.endswith(b'#')
            if job:
                m = re.search(('@@END %s (\\d+)@@' % job['id']).encode(), job['buf'])
                if m or now > job['dl']:
                    put(os.path.join(OUT, job['id'] + '.txt'), job['buf'].decode('latin1').replace('\r', '') + ('' if m else '\n@@TIMEOUT@@\n'))
                    say('%s %s' % (job['id'], '完成' if m else '超时')); txq = b'' if m else b'\x03'; job = None
            elif ready and not txq:
                fs = sorted(glob.glob(os.path.join(CMD, '*.sh')))
                if fs:
                    f = fs[0]; i = re.sub(r'\W', '_', os.path.basename(f)[:-3]); s = open(f, encoding='utf-8').read().replace('\r', '')
                    os.replace(f, f[:-3] + '.sent')
                    bad = next((x for x in ALWAYS + ([] if ALLOW else DENY) if re.search(x, s, re.I)), None)
                    if bad:
                        put(os.path.join(OUT, i + '.txt'), '@@REFUSED %s@@\n' % bad); say('拒绝执行 %s（命中保护规则）' % i)
                    else:
                        m = re.match(r'#\s*timeout=(\d+)', s); say('执行 %s' % i)
                        job = {'id': i, 'buf': b'', 'dl': now + (int(m.group(1)) if m else 120)}
                        txq += ("cat > /tmp/j.sh <<'EOJ'\n%s\nEOJ\nsh /tmp/j.sh </dev/null; echo \"@@END %s $?@@\"\n" % (s.rstrip('\n'), i)).replace('\n', '\r').encode(); tail = b''
            if not ready and not job and not txq and now - nudge > 10 and now - t_rx < 15 and re.search(rb'\[8311\][^\n]*\n?$', tail) and not re.search(rb'(login:|Password:)\s*$|U-Boot|autoboot', t):
                nudge = now; txq = b'\r'                    # 提示符被日志顶掉了，按一下回车找回来
            if now - beat > 3:
                beat = now; put(os.path.join(BASE, 'status.txt'), '%d ready=%d job=%s login=%d\n' % (now, ready, job and job['id'], last.endswith(b'login:')))
    finally:
        if old: termios.tcsetattr(si, termios.TCSADRAIN, old)
        os.close(fd); put(os.path.join(BASE, 'status.txt'), 'stopped\n'); print('\n已退出。')
main()
