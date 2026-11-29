"""Find projectile-to-target damage stores by two independent sprite.extra fixups."""
from capstone import Cs,CS_ARCH_X86,CS_MODE_32
from capstone.x86 import X86_OP_MEM,X86_OP_REG
from functools import lru_cache
from guest import image
from le import LE
@lru_cache(None)
def sites(codebase,database,sprite):
    le=LE(image("original"));code=le.obj(1).data
    disp=sprite-database+36
    refs={f.obj_off for f in le.fixups if f.obj==1 and f.target_obj==2 and f.target_off==disp}
    md=Cs(CS_ARCH_X86,CS_MODE_32);md.detail=True
    pairs={}
    for r in sorted(refs):
        for pos in range(r-5,r):
            ins=list(md.disasm(code[pos:pos+22],pos,2))
            if len(ins)!=2:continue
            first,second=ins
            if first.mnemonic!="mov" or second.mnemonic!="sub":continue
            dst,source=first.operands
            target,value=second.operands
            if dst.type!=X86_OP_REG or source.type!=X86_OP_MEM or target.type!=X86_OP_MEM or value.type!=X86_OP_REG:continue
            if dst.size!=2 or value.size!=2 or dst.reg!=value.reg:continue
            if source.mem.disp!=disp or target.mem.disp!=disp or source.mem.index or target.mem.index:continue
            if not(pos<=r<second.address and any(second.address<=v<second.address+second.size for v in refs)):continue
            pairs[codebase+second.address]=dict(victim=md.reg_name(target.mem.base),projectile=md.reg_name(source.mem.base),damage=md.reg_name(value.reg))
    return pairs
