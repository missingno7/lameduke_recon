"""Bind the original moveeffectors lotag dispatch using its LE sprite.lotag operand."""
from functools import lru_cache
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
from capstone.x86 import X86_OP_IMM,X86_OP_MEM
from guest import image
from le import LE
@lru_cache(None)
def targets(codebase, database, start, sprite):
    le=LE(image("original"));code=le.obj(1).data;md=Cs(CS_ARCH_X86,CS_MODE_32);md.detail=True
    anchors={f.obj_off for f in le.fixups if f.obj==1 and f.target_obj==2 and f.target_off==sprite-database+32}
    pos=start-codebase
    head,=[i.address+i.size for i in md.disasm(code[pos:pos+136],pos) if i.mnemonic=="movsx" and i.op_str.startswith("edi, word ptr [esi +") and any(i.address<=a<i.address+i.size for a in anchors)]
    first=list(md.disasm(code[head:head+16],head))
    assert first[0].mnemonic=="add" and first[0].op_str=="ebp, eax" and first[1].mnemonic=="cmp" and first[1].op_str.startswith("edi, ")
    head=first[1].address
    def body(tag):
        left=tag&0xffffffff;right=None;pc=head
        for _ in range(48):
            i=next(md.disasm(code[pc:pc+15],pc,1));op=i.mnemonic
            if op=="cmp" and i.op_str.startswith("edi, ") and i.operands[1].type==X86_OP_IMM:right=i.operands[1].imm
            elif op=="test" and i.op_str=="edi, edi":right=0
            elif op=="jmp":pc=i.operands[0].imm;continue
            elif op in ("jb","jbe","je","ja") and right is not None:
                if {"jb":left<right,"jbe":left<=right,"je":left==right,"ja":left>right}[op]:
                    pc=i.operands[0].imm;continue
            else:return codebase+pc
            pc+=i.size
        raise ValueError("lotag dispatch loop")
    default=body(32767)
    found={k:body(k) for k in range(130) if body(k)!=default}
    if len(found)<10:raise ValueError("effector dispatch did not resolve")
    return found
def actions(loc,cfg,sym):
    sites=targets(cfg[0],cfg[3],sym["moveeffectors"],sym["sprite"])
    return [f"0 on_exec 150:{pc:x} 1 dump {sym['ps']:x} 1 {loc/f'effect-{pc:x}'}" for pc in sorted(set(sites.values()))]
