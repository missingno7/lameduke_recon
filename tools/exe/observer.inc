// Host-side observer. The game never sees a write. Configuration fields use
// flat guest addresses calibrated from a loaded image and independently checked fixups.
struct Exeval {
    unsigned code=0, length=0, entry=0, data=0, bytes=0, pre=0, post=0, open=0, limit=0;
    unsigned input[5]={}, entries=0, ticks=0, openings=0;
    bool active=false, pending=false;
    unsigned char inputs[8]={};
    std::vector<unsigned char> seen, previous, current;
    FILE *output=nullptr;
    FILE *coverage=nullptr;

    Exeval() {
        const char *dir=getenv("EXEVAL_DIR");
        if (!dir) return;
        std::string base=std::string(dir)+"/";
        FILE *f=fopen((base+"observer.cfg").c_str(),"r");
        if (!f) return;
        int read=fscanf(f,"%x%x%x%x%x%x%x%x%x%x%x%x%x%x",
            &code,&length,&entry,&data,&bytes,&pre,&post,&open,&limit,
            input,input+1,input+2,input+3,input+4);
        fclose(f);
        if (read!=14 || length>0x100000 || bytes>0x400000 || data+bytes>MemSize) abort();
        seen.resize(length);
        previous.resize(bytes);
        current.resize(bytes);
        output=fopen((base+"steps.bin").c_str(),"wb");
        coverage=fopen((base+"executed.bin").c_str(),"wb");
        if (!coverage || !output) abort();
        fwrite("EXEV0001",1,8,output);
        fwrite(&bytes,4,1,output);
    }

    void observe(unsigned ip) {
        if (!active && ip==entry) active=true;
        if (!active || ip-code>=length) return;
        seen[ip-code]=1;
        if (ip==open && open && ++openings>1) return;
        if (!post || openings>1 || ticks>=limit) return;
        if (ip==pre) {
            for (unsigned i=0;i<5;++i)
                MEM_BlockRead(input[i],inputs+i,i==4 ? 4 : 1);
            ++entries;
            pending=true;
        }
        if (ip!=post) return;
        // A capture without its matching entry is an invalid run.
        if (!pending || entries!=ticks+1) abort();
        pending=false;
        MEM_BlockRead(data,current.data(),bytes);
        unsigned regs[]={ticks++,reg_esi,reg_esp,ip};
        fwrite(regs,sizeof(regs),1,output);
        fwrite(inputs,sizeof(inputs),1,output);
        // Lossless change list in 256-byte pages. The first state has a zero baseline.
        for (unsigned i=0;i<bytes;i+=256) {
            unsigned len=(std::min)(256u,bytes-i);
            if (!memcmp(previous.data()+i,current.data()+i,len)) continue;
            fwrite(&i,4,1,output);
            fwrite(current.data()+i,1,len,output);
        }
        unsigned end=0xffffffff;
        fwrite(&end,4,1,output);
        std::swap(previous,current);
        if (ferror(output)) abort();
    }

    void finish() {
        if (!output) return;
        if (fwrite(seen.data(),1,seen.size(),coverage)!=seen.size() ||
            fclose(coverage) || fclose(output)) abort();
        output=nullptr;
    }
};
static Exeval *exeval=nullptr;
