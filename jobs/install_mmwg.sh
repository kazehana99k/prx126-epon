# timeout=60
# 装 mmwg：同 mmw4，允许写 0x162000c4/cc、0x18c0c020、0x18c40000、0x18c40064（SerDes 发送设置，bit6 = 反相）
base64 -d > /tmp/mmwg.gz <<'B64'
H4sIAAAAAAAC/5VVTWwbRRT+Zv23sVJl05riCBC7ZBw7EBzbCZCiqk2quA3CSJSqF1Qh1lnHjYh/
ZDtVxQVHoYhDhFOJOw4QtUiVXEgrcakIUg5F4pAjN8IBlWOP/EnLm91JYruJWkZ6ntn3vve9eZ43
8z5KZ84yhWFvKFDpl4H1N2keB/z3y9AYrXQEEMMR9JLe79iYFGBHileKS8h2V+xzV4RNkxbWdGI4
cbzcFfj27b5tsIgrQB9cg19MVu338zh4iH2h7AZPgEkBwlKc/ZHdQ/Yw2VzptKsulS7+FU8bt5PJ
7dMe+5GobH3zuI6t8OamTvPP4S0i24JVKueKo4WCWdbnzPmFIN5Jn714IT2tm5ZVCWLUyl0ZLeQK
SCRTY+OvvPraxAkzO2vl5jqoPU09wpn9p2ftDx69Z++omC4KPa03Wz/gZOsuJlp3MN7aQKL1HUZa
3yLWug2+sgRwBV7tBRxH/dMIp3+Pe8Gi1+ph7oefK31f84DDs0N4jSREtL3Re9AJp3A6CcIRR9/a
YbjPDKitNejRDei9SL+pvK9HMLkaIX2v0O/r6kKndepoTwpwkiqND7IZsTeKGRIxkVWNFYPmlDrE
z8AbStv/YCkRDG3iaZG74xNhC/yYmxP5HOnIZ4NibXTk4zkwny6cw8vZhw6vD0clfv0wPJSbgzh3
M8jZQyhTTU5xyE8TcTzk9zf5McfvLvndafdrDvqbVGvnmsH40kMW0umM9vO6JHPqe0xO7ElySk31
2cpS2FixnJwC0S+hOHGG2DIP2DbSqpGaoft1f9K4TpXfjBFu3bZDN+y/cPS6whn0r9YQJF9t34/u
SH0yInyTPeT704xxfZh8h9t81Snhe4p8jykJlY46FsU1nWNJjdwygZVZ5+wGZM7LlEc/plUjkSe+
GxPG6gPiixLmY+L7hPg8A4IvSHzPRtepPrW9s3/mMbWMJ6nlBt2ZBt2dBt2hBt2lBt2pBt2tBt0x
zw5UwkyuLAOrpsMXJL5EaAg9ooZJJ/Zxlb4D4hz5rHN/NBXpS6IG5AxH/PBNPACrXwYizN5OGLBH
DASpBgK8x94m3RdChx/Vl/CbGiG9n/TflNOqwmKagSnNIL73KAYT+7q1/OgjWCdZrJr5XFC8Tf3f
108Dtm3/2waZJHmO5Hmwp0YOeUtd+8XsYrG2qM8umMW8fiVXqc6XinpyIp6Mj+mx5KJjTQ4jM1/8
IFd5XZfwTGZagoD4W2+8fSFuZufnFsx8FfFKLj9fnCvRomSZNRPxWu5qDXF3nS/Rsuqus1VCF6xc
djEv3MdSiJetCuKzpUIhVxS4y9VapWZm8b8Go/f/RafTOW//3vu/O1T5rZXdfqK4PWSvj+wOr/we
kL0hRbgZWpIg04UTw5A4v9vzmOx7e0OTc1TiPG7v82137X8X97LAaZ049QBcqg33C+FI3Dpt72s0
Tkh/gaNe7vv1kLin2nxwAG7XlunC7ci66/5fzktcQrZwnX7OdPEJeRcd/dgvjt3qjvsfkZPfUdAI
AAA=
B64
gunzip -c /tmp/mmwg.gz > /tmp/mmwg && chmod +x /tmp/mmwg; rm -f /tmp/mmwg.gz
[ "$(md5sum /tmp/mmwg | cut -d' ' -f1)" = "6be44d70e645d0961ba7e276f91feb83" ] && echo "CF mmwg OK" || { echo "CF mmwg BAD"; rm -f /tmp/mmwg; exit 1; }
