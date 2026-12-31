# timeout=60
# 装 ww2：ww + 跟踪抓取 + 下行 EPON 复位脉冲，硬白名单
base64 -d > /tmp/ww2.gz <<'B64'
H4sIAAAAAAAC/51VTWwbRRT+ZnazXlsJWbt2haCHXWm3qpMmJMGmobKIXZrKSDmEHqAH1DZpHFLV
tY3tKOWEQT34ABUIInEjUdsDqD6CKnHABS69VFzgHA5IHLmAeqjqvvlZ20QWB1aane+9983Mm/fe
vv1geeUc4wz9h8OmNwOTuox41eAwQi5MnNAs1n9LZK2qgTHA0RaSuR5g40D8pCAKew0wCN8nlhrA
83qYNOyN5h9vYvRjDaArvDaGbAz/4zH27nu+Cccfg+FbNHPnbVKPJw+YJwn5lpcbA8/ctVbJ7o8j
/1SoaQ1dqvCcwE6eHRXzF+eBnA2eta3m3QRMje8JfOsf4Phvvd7CQ7CUy44IfqLL4mI+/jds2i/m
88nvxdmJLspCf+sOCShMKz++9Eg2B/Ke59tLrcQW0tIfe+lDwjMa/0i4qPFPhJcVdh8QPqP1XcIv
aL3AgcJYJjylcYHwvMB0F5a1EQv31TL4VnE65eL1gS4qdXEXrwmdjfwP8q4t+IrTwtE2Tg3bkCzw
HC3LprfjqSjmhm0LbUxSkFLSnyiMeBQJbf91cKaLRJtC1Zc9l2R7mOfbTOiMQ2tlfjpHkOkksajz
fI/ynAvzrDiR8m4Uph8Dj0/hO5mzb2FTPp/SXiVdjx7lb1/kj192PcrTOV0nMcIX1bmF92TNHfzl
Ya/rhbUi7s6CYtChu3dMZBhOeOTDooG2Z+DA+w9fPtdnmINaREO6cyzfCmw6UuWnJXlnYBtdFReu
/L2jah2boU7FIFL2LQdkv63tF1XNkT8Haj3VRpKCxLMfR8oB+cPTq9OpPJLyQ2xf8HavA7sV8PlH
S72Zb2CSbULYUj+LHgEE6zCD270n4X5Bh3IzsfURjRabyHsUq7iKq9M/U+BP27IO5qhOZC8gmZF8
g2Qu/boJLjhBtPfLzBRidK7kkfwVyVY8j4iU0xARBN5wAlrD6Lysyo06S9/tndwEzR3rT7rvMdaq
ecwsWvNpTLKvi95n9OXtP6S9HkF8yKbc1+49ob1Wwh7BWjKXdhjrw/vv3/wXjx3mCZuuy8dkfzG0
C31YbwNOJEmck0McPoKTV32uzzFGcESvi4WcsO4+oT45qq5F/YV7CJFavOjFMs6GQBTDWrVy6fp6
9YZuu4u6X0uO/NWM6T+ORXn8Xcqqt49TXHm/t+dGrcOodY7MR/+fMDe/8HIm+8qpxVfX1q9slDZ3
dk67lVKzfLVy7aVG9cq1UtPdXLta3q6XYhC2emlzu1HacKt1d7ux9m7ptLuz4xaXLxTOnj0v5rcK
K+7s7GxMcBtb1XqTVtTK70u5Ui7V6y7wDLcanftcBwAA
B64
gzip -dc /tmp/ww2.gz > /tmp/ww2; chmod +x /tmp/ww2; rm -f /tmp/ww2.gz
[ "$(md5sum /tmp/ww2 | cut -d' ' -f1)" = "f190033c4b4ce09701e66ef3eb398816" ] || { echo "MD5 MISMATCH"; rm -f /tmp/ww2; exit 1; }
echo "ww2 ok"
