// A keyboard driver for unchanged v5 boards. Coordinates are in Build map units.
struct Course {
    struct Point {int x,y,sector;};
    std::vector<Point> points;
    unsigned at=0,player=0,rec=0,sprites=0,steps=0,way=0,stuck=0;
    int lastx=0,lasty=0;
    bool held[5]={};
    FILE *out=nullptr;
    Course(){
        auto dir=getenv("EXEVAL_DIR");if(!dir)return;
        auto prefix=std::string(dir)+"/";FILE *f=fopen((prefix+"course.cfg").c_str(),"r");if(!f)return;
        if(fscanf(f,"%x%x%x%x",&at,&player,&rec,&sprites)!=4)abort();
        Point p;while(fscanf(f,"%d%d%d",&p.x,&p.y,&p.sector)==3)points.push_back(p);
        if(points.empty())abort();fclose(f);
        out=fopen((prefix+"course.tsv").c_str(),"w");if(!out)abort();
        fprintf(out,"step\tway\tx\ty\tangle\tsector\tcrane\tcrane_owner\tslime\n");
    }
    void press(unsigned i,bool on){
        static const char *keys[]={"left","right","up","a","space"};
        if(held[i]==on)return;
        if(!MAPPER_AcceptanceKey(keys[i],on))abort();held[i]=on;
    }
    void observe(unsigned ip){
        if(!out || ip!=at || mem_readd(rec)!=1)return;
        int x=(int)mem_readd(player+10),y=(int)mem_readd(player+14);
        int a=mem_readw(player+62)&2047,sector=(short)mem_readw(player+68);
        int crane=(short)mem_readw(player+130),face=(short)mem_readw(player+128);
        int owner=crane>=0 && crane<4096?(short)mem_readw(sprites+38*crane+26):0;
        fprintf(out,"%u\t%u\t%d\t%d\t%d\t%d\t%d\t%d\t%d\n",steps++,way,x,y,a,sector,crane,owner,face);
        for(unsigned j=way;j+1<points.size();++j)if(sector==points[j].sector)way=j+1;
        Point p=points[way];int dx=p.x-x,dy=p.y-y;
        double distance=hypot((double)dx,(double)dy);
        if(way+1<points.size() && distance<350){
            const auto &next=points[way+1];
            double norm=hypot((double)next.x-p.x,(double)next.y-p.y);
            if(norm>1){dx+=(int)(250*(next.x-p.x)/norm);dy+=(int)(250*(next.y-p.y)/norm);}
        }
        int angle=(int)round(atan2((double)dy,(double)dx)*1024/3.141592653589793);
        int turn=((angle-a+3072)&2047)-1024;
        bool end=way+1==points.size(),arrived=end && distance<540;
        press(0,turn<-24 && (!arrived || distance>200));
        press(1,turn>24 && (!arrived || distance>200));
        bool forward=!arrived && abs(turn)<185 && crane<0;
        press(2,forward);
        if(forward && abs(lastx-x)+abs(lasty-y)<24)++stuck;else if(!forward || abs(lastx-x)+abs(lasty-y)>96)stuck=0;
        press(3,stuck>10 && stuck%24<5);
        press(4,(stuck>10 && stuck%30<3) || (arrived && steps%34<3));
        lastx=x;lasty=y;
    }
    void finish(){if(out){fclose(out);out=nullptr;}}
};
