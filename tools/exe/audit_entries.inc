// Original guest RAM at selected public entries. See capture.py for the ABI.
struct AuditEntries {
    FILE *output=nullptr,*index=nullptr;
    std::vector<unsigned char> targets, previous;
    std::vector<unsigned> hits, saved;
    unsigned lo=0, length=0, start=0, cap=0, ms_limit=0;
    bool active=false;
    AuditEntries() {
        const char *dir=getenv("EXEVAL_DIR");
        if (!dir) return;
        std::string prefix=std::string(dir)+"/";
        FILE *f=fopen((prefix+"audit.cfg").c_str(),"r");
        if (!f) return;
        if (fscanf(f,"%x%x%x%x",&lo,&length,&start,&cap)!=4 || length>0x100000 || !cap) abort();
        targets.resize(length); previous.resize(0x600000);
        if (MemSize<previous.size()) abort();
        unsigned ip,id;
        while (fscanf(f,"%x%x",&ip,&id)==2) {
            if (ip-lo>=length || id>250) abort();
            targets[ip-lo]=(unsigned char)(id+1);
        }
        fclose(f);
        hits.resize(252); saved.resize(252);
        output=fopen((prefix+"audit.bin").c_str(),"wb");
        index=fopen((prefix+"audit-cursors.tsv").c_str(),"w");
        if (!index || !output) abort();
        fwrite("SEM2RAM1",1,8,output);
    }
    void observe(unsigned ip) {
        if (!output || ip-lo>=length) return;
        if (ip==start) active=true;
        unsigned t=targets[ip-lo];
        if (!t || !active) return;
        unsigned h=++hits[t];
        if (saved[t]>=cap || (h>8 && h%((h<100)?3:((h<1500)?13:67)))) return;
        if (CPU_GET_CRX(0)&0x80000000u || SegPhys(ss)!=0 || SegPhys(ds)!=0) abort();
        ++saved[t];
        fprintf(index,"%u\t%u\t%u\t%u\t%u\n",ip,h,exeval->ticks,exeval->pending,exeval->openings);
        FillFlags(); // DOSBox-X keeps arithmetic flags lazy between guest instructions.
        unsigned regs[]={ip,h,reg_eax,reg_edx,reg_ebx,reg_ecx,reg_esi,reg_edi,reg_ebp,reg_esp,
            (unsigned)reg_flags,SegValue(cs),SegValue(ds),SegValue(es),SegValue(ss),SegValue(fs),SegValue(gs)};
        fwrite(regs,sizeof(regs),1,output);
        for (unsigned offset=0;offset<previous.size();offset+=256) {
            if (offset>=0xa0000 && offset<0x100000) continue; // devices and ROM
            if (memcmp(previous.data()+offset,MemBase+offset,256)==0) continue;
            fwrite(&offset,4,1,output);
            fwrite(MemBase+offset,1,256,output);
            memcpy(previous.data()+offset,MemBase+offset,256);
        }
        unsigned end=0xffffffff;
        fwrite(&end,4,1,output);
        if (ferror(output)) abort();
    }
    void finish() {
        if (!output) return;
        unsigned end=0xffffffff; fwrite(&end,4,1,output);
        fwrite(hits.data(),4,hits.size(),output);
        if (fclose(output) || fclose(index)) abort();
        output=nullptr;
    }
};
static AuditEntries *audit_entries=nullptr;
