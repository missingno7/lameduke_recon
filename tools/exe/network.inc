// An input on the native keyboard at the first rendered attract frame following
// the W warp. The original game, keyboard IRQ and menus perform the transition.
struct NetWatch {
    unsigned view=0, gm=0, index=0, rec=0, tick=0, send=0, clock=0, players=0;
    std::vector<unsigned> ends;
    unsigned menu=0,receive=0,rip=0,rsp=0,who=0,payload=0;
    unsigned begin=0, size=0, pending=0, sp=0, count=0, presentations=0;
    bool injected=false, down=false;
    FILE *log=nullptr,*frames=nullptr;
    std::vector<unsigned char> old;
    NetWatch() {
        auto dir=getenv("EXEVAL_DIR");
        if (!dir) return;
        auto prefix=std::string(dir)+"/";
        FILE *f=fopen((prefix+"network.cfg").c_str(),"r");
        if (!f) return;
        if(fscanf(f,"%x%x%x%x%x%x%x%x%x%x",&view,&gm,&index,&rec,&tick,&send,&clock,&players,&begin,&size)!=10) abort();
        unsigned off;
        if(fscanf(f,"%x%x",&menu,&receive)!=2)abort();
        while(fscanf(f,"%x",&off)==1)ends.push_back(off);
        if(ends.empty())abort();
        fclose(f);
        old.resize(size);
        log=fopen((prefix+"packets.tsv").c_str(),"w");
        frames=fopen((prefix+"network.bin").c_str(),"wb");
        if(!frames || !log)abort();
        fprintf(log,"event\tstep\tindex\tgameclock\targument\tpayload\n");
        fwrite("EXNET001",1,8,frames); fwrite(&size,4,1,frames);
    }
    void observe(unsigned ip){
        if(!log)return;
        bool complete=false;
        for(unsigned at:ends)if(ip==at){complete=true;break;}
        if(!complete && ip!=view && ip!=send && ip!=menu && ip!=receive && ip!=rip)return;
        const unsigned me=mem_readw(index);
        if(me>15)return;
        const unsigned mode=mem_readb(gm+176*me);
        if(ip==view){
            ++presentations;
            if(!injected && mode==4 && mem_readd(rec)==2 && mem_readw(players)==2){
                if(!MAPPER_AcceptanceKey("esc",true))abort();
                injected=down=true;fprintf(log,"escape-down\t%u\t%u\t%u\t%u\t\n",count,me,mem_readd(clock),mode);
            }
        }
        if(ip==menu && down){
                if(!MAPPER_AcceptanceKey("esc",false))abort();
                down=false;fprintf(log,"escape-up\t%u\t%u\t%u\t%u\t\n",count,me,mem_readd(clock),mode);
        }
        if(ip==send && reg_ebx>0 && (reg_ebx&0xffff)<=576 && reg_edx+(reg_ebx&0xffff)<MemSize){
            unsigned n=reg_ebx&0xffff;
            fprintf(log,"send\t%u\t%u\t%u\t%u\t",count,me,mem_readd(clock),reg_eax&0xffff);
            for(unsigned i=0;i<n;++i)fprintf(log,"%02x",mem_readb(reg_edx+i));
            fputc('\n',log);
        }
        if(ip==receive){
            rip=mem_readd(reg_esp);rsp=reg_esp+4;who=reg_eax;payload=reg_edx;
        }else if(ip==rip && rsp==reg_esp){
            short n=(short)reg_eax;
            if(n>0 && n<=576 && who+2<MemSize && payload+n<MemSize){
                fprintf(log,"recv\t%u\t%u\t%u\t%u\t",count,me,mem_readd(clock),mem_readw(who));
                for(short i=0;i<n;++i)fprintf(log,"%02x",mem_readb(payload+i));
                fputc('\n',log);
            }
            rip=0;
        }
        if(complete && mem_readd(rec)==0 && (mode&4) && mem_readw(players)==2){
            unsigned h[]={count++,ip,me,mem_readd(clock)};
            fwrite(h,sizeof(h),1,frames);
            for(unsigned i=0;i<size;i+=256){
                unsigned n=(std::min)(256u,size-i);
                if(memcmp(old.data()+i,MemBase+begin+i,n)){
                    fwrite(&i,4,1,frames);fwrite(MemBase+begin+i,1,n,frames);
                    memcpy(old.data()+i,MemBase+begin+i,n);
                }
            }
            unsigned end=0xffffffff;fwrite(&end,4,1,frames);pending=0;
        }
    }
    void finish(){if(log){fprintf(log,"end\t%u\t0\t0\t%u\t\n",count,presentations);fclose(log);fclose(frames);log=nullptr;}}
};
