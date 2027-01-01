# timeout=40
# 生成走硬件上行通路的注册应答程序固件（只在内存盘，不写闪存），装 fwp 和函数库
mkdir -p /tmp/fw; cp /lib/firmware/prx_xpon_fw_b.bin /tmp/scan.bin; [ "$(md5sum /tmp/scan.bin | cut -c1-32)" = 73f0a56589ec2101514c1c6d37071a13 ] || { echo "MK orig md5"; exit 1; }
base64 -d > /tmp/z.gz <<'B64'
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
nP8C0AqLwFgRAAA=
B64
gzip -dc /tmp/z.gz > /tmp/c.bin; rm -f /tmp/z.gz
dd if=/tmp/c.bin of=/tmp/scan.bin bs=4 seek=10788 conv=notrunc 2>/dev/null
printf '\070\017\200\000' | dd of=/tmp/scan.bin bs=4 seek=10780 conv=notrunc 2>/dev/null
printf '\070\017\200\000' | dd of=/tmp/scan.bin bs=4 seek=29129 conv=notrunc 2>/dev/null
printf '\050\012\227\200' | dd of=/tmp/scan.bin bs=4 seek=5364 conv=notrunc 2>/dev/null
printf '\117\315\043\341' | dd of=/tmp/scan.bin bs=4 seek=50537 conv=notrunc 2>/dev/null
m=$(md5sum /tmp/scan.bin | cut -c1-32); echo "MK md5 $m"; [ "$m" = 09f5012ce46de2609ad2d602f7e5645a ] || { echo "MK BAD image"; rm -f /tmp/scan.bin; exit 1; }
base64 -d > /tmp/z.gz <<'B64'
H4sIAAAAAAAC/51UTWgTWxT+7p3JOIkpTmpaXHQxIzM1rYhWE63vBYyiUuEt3tOFLkRtbWKrNQlJ
ixUEB3GRRRVFi+5ssS4UshSFt+niLZ4bcSWCFSLoRjdudFWM5947E6MEFw7cuefnO/ece8655/KB
vw4yztD6OEz6MzApS4tfGRYjyoaOVIBirb+kIrNqIQJYgSbigwcLWAUSfbQbQl8GNKKfEkotYEOw
dFrm+PT7f9D5M76Ttohaa9Mx/ManLTx1XB2WG4HmGrRz6yiJ48kGPkpAzneyEfD0g4hPejeO3P9C
TDaM6FeCtnJoiP32YSBrgmfMyNKDbugBvSLo61+A/pfNr4PPwHpsvBH46+9g0hmflZ+7Tv9nxLdP
QiP97sBHzOXr/hXxdC9jSNosEdOyWXDIh54xjyx3T6BLiIiPZsxTFp8Y2UznbPoum4WQJWxsFDIT
uZrSpZIZ8wO6a6J2ko9lzDt+b03WI7zPSn090vUkhoNcrFAusmEuFMaYm49Cd2PgiUE8EfL+x9D7
q7ReNpvk72xQN4futCjuxE/ZThx7rfCuRKdUbHv/lLVpfHKwsOyEOc1GwZk34tWj2FbXkWZIORTH
sIaao6Hh/CKeW4EPva1mVRlOX873THKp8uVL3D6Y2rJ8B/QcZLxLQU8UQpnKgzHnGhZIfz/Qn1B1
oXgayt41kaRE8cycMedRPHzg7809OSRlw9aOOfPngfki+NDzPc0tj6CTTtax5z9VD28Mune/uRqe
59Wp57smrtDyWVfOoby+Vnm1Wj4FfYOq61KeeqLqzRDPiJ8lnsu4roILjBdtvtgyiBj5lTji7xFv
JHJYI/kBiAwChyyPbBj5a6raKF/B3S5lu2ivGxvovn3MLztMHzGGBrCOPRxxbg4Ai8/orOdgCfXG
4ZnNVapzb/iWmC9raYa5/vn8xas/4NjPOKELapIifV+oF/Kw39ow+wnT24bhHTDHCZNow2gdMGXC
rA0xYd9do3nSqa9F/4VntI0gl0aimF0y35qgKJflUvHk+bHSbIAZDuabxMjRHAkmtEH1fCt5NQvj
lF/emoXZTnboZGf9YIdtQ9t3pDM7dw3vHh07PZ4vFC6U/7CL+empyeK5rdXS6XP5abswOjk1U8nH
pK6SL8xU8+N2qWLPVEfP5GOAlFcnSpVp0panLpJIyYpT+UrFxjcD2pNMfAYAAA==
B64
gzip -dc /tmp/z.gz > /tmp/fwp; rm -f /tmp/z.gz; chmod +x /tmp/fwp
[ "$(md5sum /tmp/fwp | cut -c1-32)" = 66ca6eef38ec27173571aef5b7fb618c ] && echo "MK fwp ok" || { echo "MK BAD fwp"; rm -f /tmp/fwp; exit 1; }
cat > /tmp/as.lib <<'EOL'
ONU=2
sa() { printf '%x' $((0x97550+$1*4)); }
rw() { timeout 3 /tmp/fwm r $(sa $1) 1 | cut -d= -f2; }
sw() { timeout 3 /tmp/fwp $(sa $1) $2; }
hw() { timeout 5 /tmp/rr -a 0x52,1 2>/dev/null | cut -d= -f2; }
osg() { D=/sys/class/pon_mbox/pon_mbox0/device; timeout 6 pon osg $D/eeprom50 $D/eeprom51 </dev/null 2>&1 | tr ' ' '\n' | grep -E '^(bias|rx_los)=' | tr '\n' ' '; }
lockok() { [ "$(cat /sys/class/gpio/gpio504/value)" = 1 ] && [ "$(cat /sys/class/gpio/gpio504/direction)" = out ] && kill -0 $(cat /tmp/wd.pid) 2>/dev/null; }
sig() { timeout 3 /tmp/rr -a 0x44,1 0x45,1 | cut -d= -f2 | tr '\n' ' '; }
boots() { dmesg | grep -c "FW version"; }
EOL
echo "MK fwpath $(cat /sys/module/firmware_class/parameters/path) files: $(ls /tmp/fw | tr '\n' ' ')"
