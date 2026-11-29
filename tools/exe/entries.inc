// Optional companion to the post-call observer. Both samples use the same
// emulated CPU, device clock, call and DMO cursor in a single session.
struct EntryFrames {
    std::vector<unsigned char> current, previous;
    FILE* file=nullptr;
    unsigned count=0;
    void sample(unsigned ip) {
        if (!exeval->pending || ip!=exeval->pre || !exeval->output ||
            exeval->openings>1 || exeval->ticks>=exeval->limit) return;
        if (!file) {
            const auto path=std::string(getenv("EXEVAL_DIR"))+"/entries.bin";
            file=fopen(path.c_str(),"wb");
            if (!file) abort();
            previous.resize(exeval->bytes);
            current.resize(exeval->bytes);
            fwrite("EXEV0001",1,8,file);
            fwrite(&exeval->bytes,4,1,file);
        }
        if (count!=exeval->ticks) abort();
        unsigned regs[]={count++,reg_esi,reg_esp,ip};
        fwrite(regs,sizeof(regs),1,file);
        fwrite(exeval->inputs,1,8,file);
        MEM_BlockRead(exeval->data,current.data(),exeval->bytes);
        for (unsigned i=0;i<exeval->bytes;i+=256) {
            const auto len=(std::min)(256u,exeval->bytes-i);
            if (memcmp(previous.data()+i,current.data()+i,len)) {
                fwrite(&i,4,1,file);
                fwrite(current.data()+i,1,len,file);
            }
        }
        const unsigned end=0xffffffff;
        fwrite(&end,4,1,file);
        previous.swap(current);
        if (ferror(file)) abort();
    }
    void finish() {
        if (file && (count!=exeval->ticks || fclose(file))) abort();
        file=nullptr;
    }
};
static EntryFrames entry_frames;
