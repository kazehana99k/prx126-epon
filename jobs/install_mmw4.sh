# timeout=60
# 装 mmw4：同 mmw，允许写 0x162000c4/cc、0x18c40000、0x18c0c020、0x18c40068（接收极性 bit3）
base64 -d > /tmp/mmw4.gz <<'B64'
H4sIAAAAAAACA5VVTWwbRRT+Zv23sVJl05riCBC7ZBw7EBzbCZCiqk2quA3CSJSqF1Qh1rHjRMQ/
sp2q4oKjUMQhwonEHQeIWqRKLqSVuFQEKYcicciRG+aAyrFH/qTlze4ksd1ELSM9z+x73/vePM+b
eR8lU+eZwrA/FKj0y8D6GzSPA977JWiMVjp8iOAYeknvtW1MCtCS4pbiELK9FfvcEWHTpIU17Bh2
HDd3BJ4Du2cXLOQI0AfH4BVTpvr7RRw+xL5QcoLHwKQAQSn2/sjuInuQbI502lWHShf/iquN287k
9lmX9UhUtrl9UsdOcHtbp/nn4A6R7WC+WMoWRvN5s6TPmQuLfryTPH/5UnJaNzOZsh+jmezV0Xw2
j1g8MTb+yquvTZwy07OZ7FwHtauhhziz/nRt/MHD96yWiumC0NN6u/kDTjfvYqJ5B+PNLcSa32Gk
+S0izdvgq8sAV+DWXsBJ1D4Ncfr3uBssfL0W5F54udL3NffZPC3CayQBou0N34NOOIXTSRCOOPo2
jsJ9ZkBtbkAPb0HvRfJN5X09hMm1EOl7hf5AVxM6rVNHe1KA01RpfJDNiL1RzICIibRqrBo0J9Qh
fg7uQNL6B8sxf2AbT4vcbZ8QW+QnnJzI51hHPlsUa6sjH9eh+XThbF7OPrR5PTgu8ZtH4aHcHMSF
m37OHkKZanCKQ36aiOMiv7/Jj9l+d8nvTrtfY9DboFq70PBHlx+ygE5ndJDXFZlT32NyYk+SU2Kq
z1KWg8Zqxs7JF/4Sih1niK1wn2UhqRqJGbpf9yeNdar8RoRwm5YVuGH9hePrCmfQv9qAn3y1Az+6
I7XJkPCN95DvTzPG+jD5Drf5qlPC9wz5nlBiKh11JIzrOseyGrplAquz9tkNyJxXKI9+TKtGLEd8
NyaMtQfEFybMx8T3CfG5BgSfn/ieDW9SfWr7Z//MY2oZT1LLdbozdbo7dbpDdbpLdbpTdbpbdbpj
rhZUwkyurgBrps3nJ75YYAg9ooZJJ/Zxjb594hz5rH1/NBXJK6IG5AxbvPBMPACrzQMhZu3GDFgj
BvxUAz7eY+2S7guhw4/qS/hNDZHeS/pvSklVYRHNwJRmEN97FIOJfd1aefQRrJEsVcxc1i/epv7v
a2cBy7L+bYNMkjxH8jzYUyNHvKWO/XJ6qVBd0mcXzUJOv5otVxaKBT0+EY1Hx/RIfMm2xoeRWih8
kC2/rkt4KjUtQUD0rTfevhQ10wtzi2augmg5m1sozBVpUcyYVRPRavZaFVFnnSvSsuKs0xVC5zPZ
9FJOuI8lEC1lyojOFvP5bEHg5ivVctVM438NRu//i3ans9/+/fd/b6jyWys5/URxesh+H9kbbvk9
IHtDgnAztCRBqgsnhiFxXqfnMdn39ocm57DEuZze59nt2v8e7mWB0zpx6iG4RBvuF8KROHXa3tdo
nJL+Ake93PPrEXHPtPngENyeLdWFa8m66/5fLkpcTLZwnX7OdfEJeRcd/dgrjj3THfc/Z+GC39AI
AAA=
B64
gzip -dc /tmp/mmw4.gz > /tmp/mmw4; chmod +x /tmp/mmw4; rm -f /tmp/mmw4.gz
[ "$(md5sum /tmp/mmw4 | cut -d' ' -f1)" = "5da5a1dec1c264c8b92bcbee4a14965c" ] || { echo "MD5 MISMATCH"; rm -f /tmp/mmw4; exit 1; }
echo "mmw4 ok"
