import struct
from layout import ASSETS,sha

def selection(stem):
    if stem.startswith("WAR"):
        return 1, 1, {"L1.MAP": ASSETS/(stem+".MAP")}
    return ord(stem[0])-ord("L")+1, int(stem[1:]), {}


def demo_info(path):
    data = path.read_bytes()
    v,l,s,n = struct.unpack_from("<BBBI", data)
    if not n or len(data) != 7+8*n:
        raise ValueError("bad recording extent")
    bitset = 0
    for bits, in struct.iter_unpack("<I", data[7+4*n:]):
        bitset |= bits
    return dict(volume=v+1, level=l+1, skill=s+1, count=n, bits=hex(bitset),
                moving=any(data[7:7+n]), turning=any(data[7+2*n:7+3*n]), sha256=sha(path))


