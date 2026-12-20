import os

# Precomputed "letter + count" pieces for short runs, indexed [letter][count].
_NUM = [str(n).encode() for n in range(32)]
_PAIR = [None] * 256
for _c in range(97, 123):
    _base = bytes([_c])
    _PAIR[_c] = [_base + num for num in _NUM]
# Byte-translation table mapping 0 -> 0 and any nonzero byte -> 1.
_MASK = bytes([0] + [1] * 255)


def _piece(letter, n):
    if n < 32:
        return _PAIR[letter][n]
    return bytes([letter]) + str(n).encode()


def encode(data):
    """Run-length encode bytes of lowercase letters, one pass over the input."""
    out = []
    ap = out.append
    pair = _PAIR
    it = iter(data)
    prev = next(it)
    n = 1
    for c in it:
        if c == prev:
            n += 1
        else:
            ap(pair[prev][n] if n < 32 else bytes([prev]) + str(n).encode())
            prev = c
            n = 1
    ap(pair[prev][n] if n < 32 else bytes([prev]) + str(n).encode())
    return b"".join(out)


def encode_two_letter(data):
    """Encode via memoised 8-byte chunks; with two letters only 256 chunks exist.

    Each cached chunk stores its first run, the encoding of its middle runs,
    and its last run, so runs crossing chunk boundaries merge correctly.
    """
    cache = {}
    out = []
    ap = out.append
    pend_c = -1
    pend_n = 0
    for i in range(0, len(data), 8):
        chunk = data[i:i + 8]
        ent = cache.get(chunk)
        if ent is None:
            runs = []
            prev = chunk[0]
            n = 1
            for c in chunk[1:]:
                if c == prev:
                    n += 1
                else:
                    runs.append((prev, n))
                    prev = c
                    n = 1
            runs.append((prev, n))
            if len(runs) == 1:
                ent = (runs[0][0], runs[0][1], b"", runs[0][0], runs[0][1], True)
            else:
                mid = b"".join(_piece(c, n) for c, n in runs[1:-1])
                ent = (runs[0][0], runs[0][1], mid, runs[-1][0], runs[-1][1], False)
            cache[chunk] = ent
        fc, fn, mid, lc, ln, single = ent
        if fc == pend_c:
            pend_n += fn
        else:
            if pend_n:
                ap(_piece(pend_c, pend_n))
            pend_c, pend_n = fc, fn
        if not single:
            ap(_piece(pend_c, pend_n))
            if mid:
                ap(mid)
            pend_c, pend_n = lc, ln
    if pend_n:
        ap(_piece(pend_c, pend_n))
    return b"".join(out)


def encode_long_runs(data):
    """Encode by splitting out runs of 48+ letters and encoding the rest.

    Adjacent-byte differences come from one big-integer XOR: byte i of
    x ^ (x >> 8) is zero exactly where data[i] == data[i + 1], so a long
    run shows up as a long stretch of zero bytes that bytes.find locates
    in C. The stretches between long runs go through the plain encoder.
    """
    n = len(data)
    x = int.from_bytes(data, "little")
    mask = (x ^ (x >> 8)).to_bytes(n, "little").translate(_MASK)
    needle = b"\x00" * 47
    out = []
    pos = 0
    start = 0
    while True:
        hit = mask.find(needle, start)
        if hit < 0:
            break
        left = mask.rfind(b"\x01", 0, hit) + 1
        right = mask.find(b"\x01", hit + 47)
        if right < 0:
            right = n - 1
        if left > pos:
            out.append(encode(data[pos:left]))
        out.append(data[left:left + 1] + str(right + 1 - left).encode())
        pos = right + 1
        start = right + 1
    if pos == 0:
        return encode(data)
    if pos < n:
        out.append(encode(data[pos:]))
    return b"".join(out)


def solve(data):
    n = len(data)
    if n > 4096:
        # One single run: sample first, then confirm with a C-level count.
        if data[1:1024] == data[:1] * 1023 and data.count(data[:1]) == n:
            return data[:1] + str(n).encode()
        # Short period (alternating letters, repeating alphabet, ...):
        # sample-check each period, verify the whole input in C, then
        # repeat the encoding of one period. Only used when the period's
        # last and first letters differ, so no run merges across periods.
        mv = memoryview(data)
        first = data[0]
        for p in range(2, 27):
            if data[p] == first and data[p - 1] != first and mv[p:p + 512] == mv[:512]:
                pat = data[:p]
                if data == (pat * (n // p + 1))[:n]:
                    rest = data[n // p * p:]
                    return encode(pat) * (n // p) + (encode(rest) if rest else b"")
        if len(set(data[:4096])) <= 2:
            return encode_two_letter(data)
        # Long runs present? Sample every 1024 bytes for 48 equal letters.
        for i in range(0, n - 48, 1024):
            if data[i:i + 48] == data[i:i + 1] * 48:
                return encode_long_runs(data)
    return encode(data)


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read().rstrip(b"\r\n")
    result = solve(data) if data else b""
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + name.rsplit(".", 1)[0] + ".out", "wb") as f:
        f.write(result + b"\n")


main()
