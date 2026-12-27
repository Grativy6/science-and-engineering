// Attach to the original First Light fixture in the temporary test build.
// Collect exact compact intervals with the original, independent generator.
int main(){
    U cursor=1, first[42]{}, length[42]{}, after=0;
    corpus_blocks([&](const Spec& s,int n,int stride,const Profile&){
        if(s.kind==Aligned && s.x==70 && s.t==1){
            need(s.y>=0 && s.y<42 && !first[s.y] && n==3,"aligned coverage");
            first[s.y]=cursor;length[s.y]=U(n)*stride;
        }
        if(s.kind==Aligned && s.x==70 && s.t==2 && s.y==0)after=cursor;
        cursor+=U(n)*stride;
    });
    need(first[0]&&first[39]&&after==first[39]+length[39],"adjacent groups");
    Rig r;
    auto load=[&](U id){
        r.reset(id);
        U match=0;
        while(!r.d.armed){
            if(r.edge())match=r.time;
            r.chk(r.time<65536&&!r.d.failed&&r.msg()==NONE&&!r.writes,"clock");
        }
        need(match>0&&r.time==62294,"startup");
        return match;
    };
    std::cout<<"{\"rows\":[";
    U common=0;
    int count=0;
    for(int f=0;f<42;f++){
        int x=2-f%2,y=3-f%3,z=7-f%7;
        int low=std::min({x,y,z}),high=std::max({x,y,z});
        if(f)std::cout<<",";
        std::cout<<"{\"phase\":"<<f<<",\"stock\":["<<x<<","<<y<<","<<z<<"],\"span\":"<<length[f];
        if(high==low){
            need(!first[f]&&!length[f],"equal rows assigned");
            std::cout<<"}";continue;
        }
        need(length[f]==3u*(256-high+low),"wrong footprint");
        U key=first[f]+2*(length[f]/3)+low;
        U match=load(key);
        if(!common)common=match;
        need(match==common&&r.d.private_capacity==7&&r.d.private_count==z,"wrong owner");
        need(r.act(2,9)==1&&r.time==62303,"tray response");
        count++;
        std::cout<<",\"first\":"<<first[f]<<",\"key\":"<<key<<",\"tray\":1,\"match\":"<<match<<"}";
    }
    need(count==40,"live phase count");
    auto boundary=[&](U id){
        Reader v=decode32(id);
        U match=load(id);
        need(v.stock()==r.d.private_count&&v.k==r.d.private_capacity,"seam owner");
        r.all(v);
        std::cout<<"{\"key\":"<<id<<",\"match\":"<<match<<",\"capacity\":"<<v.k<<",\"stock\":"<<v.stock()<<"}";
        return match;
    };
    std::cout<<"],\"seam\":[";
    U a=boundary(after-1);std::cout<<",";U b=boundary(after);
    need(a==common&&b>a,"seam matches");
    std::cout<<"]}\n";
}
