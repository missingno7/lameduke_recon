// During controlled attract playback the emulator supplies the real timer IRQ
// only at the end of a rendered frame. Guest IRQ handling and the PIC stay live.
bool exeval_clock_owned=false;
bool exeval_clock_grant=false;
struct ReplayClock {
    unsigned start=0,edge=0,open=0,clock=0,lock=0,handler=0;
    double last_pulse=-1;
    unsigned repeats=0,requests=0,acks=0,frames=0,arrivals=0;
    unsigned last_frame_step=~0u;
    unsigned netview=0,netgm=0,netindex=0,netrec=0;
    bool net=false;
    FILE *out=nullptr;
    ReplayClock(){
        auto dir=getenv("EXEVAL_DIR"); if(!dir)return;
        auto prefix=std::string(dir)+"/";
        FILE *f=fopen((prefix+"clock.cfg").c_str(),"r"); if(!f){
            f=fopen((prefix+"network-clock.cfg").c_str(),"r");if(!f)return;
            net=true;
            if(fscanf(f,"%x%x%x%x",&netview,&netgm,&netindex,&netrec)!=4)abort();
        }
        if(fscanf(f,"%x%x%x%x%x%x",&start,&edge,&open,&clock,&lock,&handler)!=6)abort();
        fclose(f);out=fopen((prefix+"schedule.tsv").c_str(),"w");if(!out)abort();
        fprintf(out,"frame\tcursor\ttotalclock\tlockclock\tirq_requests\tirq_entries\n");
    }
    bool event(unsigned ip){
        if(!out)return false;
        if(net && !exeval_clock_owned && ip==netview && mem_readw(netindex)==0 &&
           mem_readb(netgm)==4 && mem_readd(netrec)==2){
            exeval_clock_owned=true;exeval_clock_grant=true;PIC_DeActivateIRQ(0);exeval_clock_grant=false;
        }
        if(!net && ip==open && ++arrivals==2){exeval_clock_owned=false;return false;}
        if(!net && ip==start && arrivals==1){exeval_clock_owned=true;PIC_DeActivateIRQ(0);}
        if(!exeval_clock_owned)return false;
        if(ip==handler){++acks;return false;}
        if(ip!=edge)return false;
        const unsigned t=mem_readd(clock),l=mem_readd(lock);
        if(net && (mem_readb(netgm)!=5 || mem_readd(netrec)!=0))return false;
        unsigned cursor=net?l:reg_esi;
        if(last_frame_step!=cursor){
            fprintf(out,"%u\t%u\t%u\t%u\t%u\t%u\n",++frames,cursor,t,l,requests,acks);
            last_frame_step=cursor;
        }
        if(net ? t>=l+(l?6:64) : t>l)return false;
        if(requests==acks || PIC_FullIndex()-last_pulse>2.0){
            last_pulse=PIC_FullIndex();
            exeval_clock_grant=true;PIC_DeActivateIRQ(0);PIC_ActivateIRQ(0);
            exeval_clock_grant=false;
            if(requests==acks)++requests;else ++repeats;
        }
        return true;
    }
    void finish(){if(out){fprintf(out,"# final requests=%u entries=%u retries=%u frames=%u\n",requests,acks,repeats,frames);fclose(out);out=nullptr;}}
};
