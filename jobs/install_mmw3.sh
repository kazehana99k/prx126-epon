# timeout=60
# 装 mmw3：同 mmw，允许写 0x162000c4/cc、0x18c40000、0x18c0c020、0x18c040a0
base64 -d > /tmp/mmw3.gz <<'B64'
H4sIAAAAAAACA5VVTWwbRRT+Zv23sVJl05riCBC7ZBw7EBzbCZCiqnWquA3CSJSqF1Qh1rHjRsQ/
sp2q4oKjUMQhwonEHQeIWqRKLqSVuFQYqYcicciRG+GAyrFH/qTlze4ksd1ELSM9z+x73/vePM+b
eR+l0meZwrA3FKj0y8AGmzRPAt77ZWiMVjp8iOAI+knvtW1MCrAjxS3FIWS7K/a5I8KmSQtr2jHs
OG7uCDz7ds82WMgRYACOwSumbO338zh4iH2h7ASPgUkBglLs/ZHdRfYg2RzptqsOlS7+FVcHt53J
rdMu65GobLN9XMe9YLut0/xz8B6RtZPNUjlXHC8UzLI+by4s+vFO6uzFC6kZ3cxmK36MZ3NXxgu5
AmLxxMTkK6++NnXCzMxlc/Nd1K6mHuLM+tO18QcP37V2VMwUhZ7W7dYPONm6g6nWbUy2thBrfYex
1reItG6Bry4DXIFbewHHUf80xOnf426w8LV6kHvh5crA19xn8+wQXiMJEG1/+C50wimcToJwxDGw
cRjuMwNqawN6eAt6P1JvKu/rISTXQqTvF/p9XV3otG4d7UkBTlKl8WE2K/ZGMQMiJjKqsWrQnFBH
+Bm4AynrHyzH/IE2nha52z4htsiPOTmRz5GufLYo1lZXPq4D8+nB2bycfWjzenBU4jcPw0O5MYxz
N/ycPYQy3eQUh/w0EcdFfn+TH7P97pDf7U6/5rC3SbV2rumPLj9kAZ3OaD+vSzKngcfkxJ4kp8T0
gKUsB43VrJ2TL/wlFDvOCFvhPstCSjUSs3S/7ieNdar8ZoRwm5YVuG79haPrCmfQv9qAn3y1fT+6
I/VkSPjG+8j3p1ljfZR8Rzt81Wnhe4p8jykxlY46EsY1nWNZDd00gdU5++yGZM4rlMcgZlQjlie+
61PG2gPiCxPmY+L7hPhcQ4LPT3zPhjepPrW9s3/mMbWMJ6nlBt2ZBt2dBt2hBt2lBt2pBt2tBt0x
1w5UwiRXV4A10+bzE18sMII+UcOkE/u4St8+cY58zr4/morUJVEDcoYtXnimHoDVLwMhZm3HDFhj
BvxUAz7eZ22T7guhw4/qS/hNDZHeS/pvyilVYRHNwLRmEN97FIOJfd1cefQRrJMsVc18zi/epsHv
66cBy7L+7YAkSZ4jeR7sqbFD3lLHfjGzVKwt6XOLZjGvX8lVqguloh6fisajE3okvmRb46NILxQ/
yFVe1yU8nZ6RICD61htvX4iamYX5RTNfRbSSyy8U50u0KGXNmoloLXe1hqizzpdoWXXWmSqhC9lc
Zikv3CcSiJazFUTnSoVCrihwl6u1Ss3M4H8NRu//i3ans9/+vfd/d6jyWys7/URxesheH9kdbvk9
JHtDgnCztCRBugcnhiFxXqfnMdn39oYm57DEuZze59nu2f8u7mWB07px6gG4RAfuF8KROHXa2ddo
nJD+Ake93PPrIXFPdfjgANyuLd2D25F11/u/nJe4mGzhOv2c6eET8i66+rFXHHu2N+5/LphHfdAI
AAA=
B64
gzip -dc /tmp/mmw3.gz > /tmp/mmw3; chmod +x /tmp/mmw3; rm -f /tmp/mmw3.gz
[ "$(md5sum /tmp/mmw3 | cut -d' ' -f1)" = "2e3c1fad788f40f3da2c850827197f0b" ] || { echo "MD5 MISMATCH"; rm -f /tmp/mmw3; exit 1; }
echo "mmw3 ok"
