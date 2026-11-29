"""Extract one original function-entry object, stack and register set from an audit capture."""
import argparse,json,struct
from pathlib import Path

NAMES=("eip","ordinal","eax","edx","ebx","ecx","esi","edi","ebp","esp","eflags","cs","ds","es","ss","fs","gs")
def read_exact(stream,n):
    value=stream.read(n)
    if len(value)!=n:raise ValueError("incomplete entry record")
    return value
def records(path):
    ram=bytearray(0x600000);word=struct.Struct("<I");header=struct.Struct("<17I")
    with path.open("rb") as stream:
        if read_exact(stream,8)!=b"SEM2RAM1":raise ValueError("unknown entry capture")
        while True:
            first=stream.read(4)
            if not first:return
            if first==bytes([255])*4:
                read_exact(stream,252*4)
                if stream.read(1):raise ValueError("unexpected bytes after hit counters")
                return
            regs=header.unpack(first+read_exact(stream,header.size-4))
            while True:
                at,=word.unpack(read_exact(stream,4))
                if at==0xffffffff:break
                if at%256 or at+256>len(ram):raise ValueError("invalid RAM page")
                ram[at:at+256]=read_exact(stream,256)
            yield regs,ram
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("capture",type=Path,help="original trial directory containing audit.bin and observer.cfg")
    p.add_argument("eip",type=lambda s:int(s,16),help="loaded hexadecimal EIP from audit.cfg")
    p.add_argument("ordinal",type=int,help="native per-site hit ordinal, starting at one")
    p.add_argument("destination",type=Path,help="new output directory");a=p.parse_args()
    cfg=[int(k,16) for k in (a.capture/"observer.cfg").read_text().split()]
    for regs,ram in records(a.capture/"audit.bin"):
        if regs[:2]!=(a.eip,a.ordinal):continue
        base,size=cfg[3:5];a.destination.mkdir(parents=True,exist_ok=False)
        (a.destination/"object2.bin").write_bytes(ram[base:base+size])
        (a.destination/"stack64.bin").write_bytes(ram[regs[9]:regs[9]+64])
        (a.destination/"registers.json").write_text(json.dumps(dict(zip(NAMES,regs)),indent=2))
        return
    p.error("the named hit was not retained")
if __name__=="__main__":main()
