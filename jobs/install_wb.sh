# timeout=60
# 装 wb：批量写 PON 核心寄存器，带白名单
base64 -d > /tmp/wb.gz <<'B64'
H4sIAAAAAAAC/51VTWwbVRD+3u5mvbYSZe3aUIVI7Eq7VZy2IQl2GyqrsUNSjKgorQT0BCSN01RN
bcs/SuHCgnrwoVQgiMQhEomaHkDyEVSJiykc2kvFiVOFwoE7FzhVmHk/65jI4sBKb/ebmW/emzcz
+96HS+fPMY2h92iw6M3AhC7DX1XYjJADAxOKxXpvgcyGHBgCbGUxA2hqgA0D8ROcyO1VQCd8n1hy
AEfVMGhYq43fL2LwYx5Ah0et99kY/sej79x3PQO2NwTdM+mr2W+Teji5zyYFIR+4uSFomXtmQHZv
GIUIV5MPbarwLMd2nj3Pv19cAnIWtKxl7t1LwFD4Ccd3/gKO/dLtzj4CSzlsnPMTHTbGv8f+hEXz
xTxt9Hu+dqKDJtff2SMBhYyM40uXZONA3nE9az5IrGNWxGPNf0T4lMIPCF9U+EfCr0vs/ED4NeF/
ZOFBLgpk03glHsU5rpLxejZxFpRvh/CY8uXYlxhLhCcVLhCeUf4sayFGcrFPhrZePJ5y8PKBLip0
cQdnuc5C/qHIRwBPcgI808LpfhuSBY3i1bLpZjwVxXS/bbaF0TiQEvFEodN+Esr+68GaDhItSmdP
dh2SrX6eZzGu0w/5ihq2jyDTTmJO9cIT6oVc2AuSE9neisLwYtDik/hO1PVbWFTzv2mukupZl2q8
y2usvee45H9B9VKM8FW5buED0Zf7f7jY6bhhP/G9M7/ot2nvbQMZhgmXYpjT0XJ17Lv/Ecvnag3j
oF9RF+GM5wPfoiVlfQLBW4Cld2ReNBnvnvwfsBbqZA4i255pg+x3lf0d2ZcUz770p95IUpK07O3I
tk/xaOk3jqfySIqftXXZ3boBbJWhzTye7578BgbZRrgt9RM/RwB/BYZ/t/s0nM9vU21G1j+mEbCR
vEu5GpN5tXtrcvxpS/TBNPWJOC9IZiTfJFkTcd2Cxjl+tPvzyUnEaF3BI/krks14HiKXfho8g8Cr
tk8+jNY7K2sj11J7u50boW87cpT2O86CqsuMojmTxij7uuh+lgZ2H9Fcj8Hi8nyDb3Wf0lxvhucI
C0QtrTDXh+ffvfUvHjvM4zZVkwmyPxfauT7stz7OInFO9HG0AZyqPAt7HH0Ah5+HsZAT9t0ndJYO
6mvef+Ech45gj64EfnaLnOscUT6rlfK7N1YqNxVnTp3vgiOupiF1Q5lU09+ELO+CYcqx1rsLcoP8
MMjPFrXp3SHTM7MvZrKnTs+9tLxyZbW0trl5ximXGhvXytdfqFeuXC81nLXlaxvNWikGbquV1pr1
0qpTqTnN+vLV0hlnc9MpLl0uLC5e4t+3CuedqampGOfW1yu1BnlUN94XcnmjVKs5wD/CtlMDjAcA
AA==
B64
gzip -dc /tmp/wb.gz > /tmp/wb; chmod +x /tmp/wb; rm -f /tmp/wb.gz
[ "$(md5sum /tmp/wb | cut -d' ' -f1)" = "f368bd1811ec213722db23895a5defdc" ] || { echo "CF STOP wb md5"; rm -f /tmp/wb; exit 1; }
echo "wb ok"
