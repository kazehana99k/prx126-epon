# timeout=60
# 装 fwm（读 PON 固件内存；只允许改 loop timing 模式字节 0x829bc，仅适用于固件 xpon 3.21.0.3.16）
base64 -d > /tmp/fwm.gz <<'B64'
H4sIAAAAAAACA51VzWsbRxT/zexqtVJksnKsYKgLO7BbLIe4tiK7ati0qzYpKv1OGxooaWsncmUi
y0JSqAuBijYHF9LQ0Bh8q0wacAuCHAPpwYdeCiH0UHrpxYUU2lv/AIP6ZnZXllOdsjC77+P35r15
783bz8+8/grjDP2Hw6Q3A1OyvHzVYTGibOiYDFGs/1aUUQ0WYoAVaow6eLjAxoF0QQKlngQa0fcI
FSxgPFw6LfNS6693MPwx9klbRq0N6Bie4NE694Sjw3Ji0ByDvtx6n8SpsV0WnNVvCy8Gnr9j1Env
pFCMSTHZMKIzkrZ89rT83joLeCb4nGncujMKPaQfSPrG30A2AS1js6ck9sY/MG9O0T6H0Ei/FpyL
6CrROUmbKK4p3COkyE8uiGVTOGNg4V56xkYsxFj7mI4YbTMuyemvUE7b6Ek6tyx9Y0+V+GNb8Pak
SMF/FNhsC+CuGP0NFxR/1G/zik364hvhWU8RXe7rtn3xNVVqQJ+M9M/8DmbC//L/sXcExaNTPH9I
1jsCc76Z/UnGQrlnUSzXzwXxDfPNOwfkL0Ryz+z15swe+HbJYfm7Lt85gEvu44J6dI8g3z2KAuk0
hx++L+sd1vgB1diLakw9Jvp6ZRvf3KC8O0nw9BTuR7l8wvj7cYV+tqQfbfdfgc6OiPrIS4Azt+R2
E5jp6sgzTAqKsaBhXWjYFVGsQ+L7NvSj7/cpmsrdhN92TWqxSukY9URb4V6Cqe2ou08jQMXzfXAP
sBTJghzFNx3DAulvh/oPg/pSPLuBvWNijJLI567HN12Kh2ffPpbxMaYu6fp5sbECbNTAZx++2Dv+
I/WxjxGpy/wc9LO7CN293duL9nO7dM9HKl/QarMRX9DdGA/yZvV9SvqbdfJNecokgvtEPCN+jXh1
H5xr4BLjJnq/Hp9CkvwqHPHfEW+kfcQVn4XMIPCq5ZIN9XPRU7Mi9BWebd0boW83btJ5J1i7Lphe
MmazOMx+KImbWWDrF9rrIVg6mGtwzd4e7fVuND9YW9XSjHL9+P5b1w7g2OM4qQtrMk76iUgv5VE/
DWDyhMkNYPgQTIUw6QGMNgRzlTCHIkzUdzQPrGG9Lfsv2iMcuQ79AuSsVrnWJEV5rK/WPlpZXF0L
MYVwniuM+hXFwj+SQbX8U/HB7E9Rbnl/9nvD7DDMzjpgh5nZ3In83PxzhecXFi9eKi8tfbpy0q6V
W9Xl2uVnm6sXL5db9tLCcvVKo5y80lz4pHzSJojdsEtnzhdPnz5rf0DEy2+de/M979R8/oJ9Vamr
LXtmevpEElD7NSurjZbdKNern5EokNWq5UbDxn8AOIMQiAcAAA==
B64
gzip -dc /tmp/fwm.gz > /tmp/fwm; chmod +x /tmp/fwm; rm -f /tmp/fwm.gz
[ "$(md5sum /tmp/fwm | cut -d' ' -f1)" = "f223e330e2df0a34ea2a7770203dfdbf" ] || { echo "MD5 MISMATCH"; rm -f /tmp/fwm; exit 1; }
[ "$(md5sum /lib/firmware/prx_xpon_fw_b.bin | cut -d' ' -f1)" = "73f0a56589ec2101514c1c6d37071a13" ] || { echo "STOP: PON firmware differs, fwm addresses are not valid"; rm -f /tmp/fwm; exit 1; }
echo "fwm ok: $(/tmp/fwm r 829bc 1)"
