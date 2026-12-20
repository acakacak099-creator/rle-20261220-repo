from os import environ, listdir
from itertools import compress

inp = environ.get("MAKEFUN_INPUT_DIR", "/input")
out = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = listdir(inp)[0]
with open(inp + "/" + name, "rb") as f:
    s = f.read().rstrip(b"\r\n")
n = len(s)


def plain(s):
    out = bytearray()
    ap = out.append
    ex = out.extend
    prev = 0
    c = 0
    for ch in s:
        if ch == prev:
            c += 1
        else:
            if c:
                ap(prev)
                if c < 10:
                    ap(48 + c)
                else:
                    ex(b"%d" % c)
            prev = ch
            c = 1
    ap(prev)
    if c < 10:
        ap(48 + c)
    else:
        ex(b"%d" % c)
    return out


if s[:64] == s[:1] * 64 and s == s[:1] * n:
    result = s[:1] + b"%d" % n
else:
    sample = s[:8192]
    m = len(sample)
    sx = int.from_bytes(sample, "little")
    if (sx ^ (sx >> 8)).to_bytes(m, "little").count(0) > m // 8:
        result = plain(s)
    else:
        x = int.from_bytes(s, "little")
        y = (x ^ (x >> 8)).to_bytes(n, "little")
        z = y.count(0)
        if z > n // 6:
            result = plain(s)
        else:
            letters = bytes(compress(s, b"\x01" + y[:-1]))
            r = len(letters)
            result = bytearray(2 * r)
            result[0::2] = letters
            result[1::2] = b"1" * r
            if z:
                patches = []
                pos = y.find(0)
                zeros_before = 0
                while pos != -1:
                    end = pos
                    while end + 1 < n and y[end + 1] == 0:
                        end += 1
                    patches.append((pos - zeros_before, end - pos + 2))
                    zeros_before += end - pos + 1
                    pos = y.find(0, end + 1)
                for run_index, length in reversed(patches):
                    if length < 10:
                        result[2 * run_index + 1] = 48 + length
                    else:
                        result[2 * run_index + 1:2 * run_index + 2] = b"%d" % length

with open(out + "/" + name[:-3] + ".out", "wb") as f:
    f.write(result)
