// Track byte ownership on the flat LE application stack, including stores
// through aliases from descendant functions. Interrupt/private DOS stacks
// are outside the registered interval.
struct StackWatch {
    unsigned low=0,high=0,base=0,size=0,prevsp=0,previp=0,ip=0,sp=0;
    unsigned long long reads=0,writes=0;
    std::vector<unsigned char> defined;
    std::map<std::tuple<unsigned,int,unsigned,unsigned>,unsigned> hits;
    FILE *out=nullptr;
    StackWatch(){
        auto dir=getenv("EXEVAL_DIR");if(!dir)return;
        auto prefix=std::string(dir)+"/";
        FILE *f=fopen((prefix+"stack.cfg").c_str(),"r");if(!f)return;
        if(fscanf(f,"%x%x%x%x",&low,&high,&base,&size)!=4 || high<=low || high>MemSize)abort();
        fclose(f);defined.resize(high-low);
        out=fopen((prefix+"stack.tsv").c_str(),"w");if(!out)abort();
        fprintf(out,"ip\tesp\taddress\tbytes\tundefined_mask\tvalue\tcursor\n");
    }
    void access(unsigned addr,unsigned bytes,char mode,uint64_t value){
        if(!out || !prevsp || addr<low || addr>=high || bytes>high-addr || bytes>8)return;
        unsigned off=addr-low;
        if(mode=='w'){++writes;memset(defined.data()+off,1,bytes);return;}
        ++reads;
        unsigned mask=0;
        for(unsigned j=0;j<bytes;++j)if(!defined[off+j] || addr+j<sp)mask|=1u<<j;
        if(mask && ip-base<size){
            auto key=std::make_tuple(ip,(int)(addr-sp),bytes,mask);
            if(++hits[key]==1)fprintf(out,"%x\t%x\t%x\t%u\t%x\t%llx\t%u\n",ip,sp,addr,bytes,mask,(unsigned long long)value,exeval->ticks);
        }
    }
    void instruction(unsigned here){
        if(!out)return;
        if(SegValue(ss)!=0x158 || SegPhys(ss)!=0 || reg_esp<low || reg_esp>high){ip=0;return;}
        unsigned now=reg_esp;
        if(!prevsp){
            if(here!=exeval->entry)return;
            memset(defined.data()+now-low,1,high-now);
        }else if(now>prevsp)memset(defined.data()+prevsp-low,0,now-prevsp);
        else if(now<prevsp){
            unsigned p=previp;
            if(p+8>=MemSize)return;
            while(p-previp<7 && (MemBase[p]==0x66 || MemBase[p]==0x67 || MemBase[p]==0x36 || MemBase[p]==0x2e))++p;
            unsigned op=MemBase[p],mod=(MemBase[p+1]>>3)&7;
            bool push=(op>=0x50 && op<=0x57) || op==0xe8 || op==0x68 || op==0x6a || op==0x60 || op==0x9c ||
                 op==0x1e || op==0x16 || op==0x0e || op==0x06 || (op==0xff && (mod==2 || mod==3 || mod==6));
            memset(defined.data()+now-low,push?1:0,prevsp-now);
        }
        prevsp=sp=now;previp=ip=here;
    }
    void finish(){
        if(!out)return;
        fprintf(out,"# reads %llu writes %llu signatures %zu\n",reads,writes,hits.size());fclose(out);out=nullptr;
    }
};
static StackWatch *app_stack=nullptr;
void exeval_memory(unsigned addr,unsigned width,char access,uint64_t value){
    if(app_stack && app_stack->ip)app_stack->access(addr,width,access,value);
}
