# timeout=60
# 装 crw：PHY 内部寄存器读改写，只允许 0x18c04000-0x18c047ff（lane）和 0x18c0c000-0x18c0c3ff（raw PCS）
base64 -d > /tmp/crw.gz <<'B64'
H4sIAAAAAAACA51Tz2sTURD+3u4m3YaUJNJCDx7ewoY2xdJNmrS1BNlCU1atUFsUlR5c88MKSQ2t
Wm/m0EMPUvQiIoItWLAHrQeFghZ6rAelf4CHHhQUPHgUKcR5b5MmLT35YN6bme+b2Tczbx9kxseY
wnCwFOi0MzDpS4qtjDAjjUNDd43FDnapqTuewAeEa4i6C6UmwHOSjyR+gZcJJH2TWJ4AnTXRSPTc
ne8XcfzyN1Qubq02YQz/sdSVTWP5B2C2QutolffE8jfoQdjPJMF+apAdbNgrwg437FdGYgZqB/BE
mGm9Wk3pf6DMOGY60LmdOmcj0oNAA9tvwrYFJmvQYf+UHA1KclHdNX04AViGqYTWyB1s30PR+17F
6Nqq7m28RdjL91vm21hHO/XEMH1hmH6oZgsYxf4VsV1b4BQ/LcITM6EqnCVjeYBGXbG7lB3HVN5N
mKzHib6JUe0J8l/nBtX3XvBNDZz0z/JpbB/ynznw24f8gbpf3kcJrYo70NyNR0uyzxb1Wc6RbEb2
fbIVGbsIRXCirdXdXupZh+3xyH5Btj9io0XaMeqnEgHOhqMUw6h3L+Us9+TbRToIJfVQK6bb6Hyt
fjV1nGSVssE0xx+PIcTWHeMx1br6iXJ9AYt47w5RvbpPuT7U6mCs0m1QL3WqQeQPHs2/uniIx47y
BJb20TzX1F+Et9dx4a/3pcHRxNyuNXGUYzjTxGlr4qiN/nqrL5e/11fKl4RuxRP9ydTA4NBp90Y2
ly9k5xaG+e1yfravVHLLvODeKgbuzrs388OcIO5kroyMjk6K88LI1HlxXh4Z590TzlVedGfzPD6U
tZKWZfVKZbBQOMXn3AVezs5LKFuHsv2FQoxe/GRm7NJUZpS7udyc+AH+AWKKlr1sBAAA
B64
gzip -dc /tmp/crw.gz > /tmp/crw; chmod +x /tmp/crw; rm -f /tmp/crw.gz
[ "$(md5sum /tmp/crw | cut -d' ' -f1)" = "c58d86eae1dc452a4907d648ffb0eb64" ] || { echo "MD5 MISMATCH"; rm -f /tmp/crw; exit 1; }
echo "crw ok"
