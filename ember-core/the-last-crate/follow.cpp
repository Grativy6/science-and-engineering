// Appended in a temporary file after the original First Light Rig class.
// Input comes from the observed late-veto profiles, never as a device port.
int main(){
    Rig rig;
    int size;
    bool first=true;
    std::cout<<"[";
    while(std::cin>>size){
        Profile rows;
        for(int i=0;i<size;i++){
            int k,lo,hi;std::cin>>k>>lo>>hi;
            rows.set(k,lo+1,hi+1);
        }
        int k=rows.first();
        need(rows.low[k]==1,"owner choice");
        U key=enroll32(rows,1,k);
        need(rows.normalize()==1,"base");
        Reader r=decode32(key);
        rig.reset(key);
        while(!rig.d.armed){
            rig.empty();rig.chk(!rig.d.failed && !rig.writes && rig.time<500000,"cold");
        }
        rig.chk(rig.d.private_count==1 && rig.d.private_capacity==k,"initial owner");
        if(!first)std::cout<<",";
        first=false;
        std::cout<<"{\"key\":"<<key<<",\"mode\":"<<r.s.kind
                 <<",\"ready\":"<<rig.time<<",\"questions\":[";
        for(int b=1;b<=8;b++){
            if(b>1){
                need(r.move(1) && rig.act(8,11)==1 && rig.d.saved==r.id,"move");
                rig.neutral();std::cout<<",";
            }
            rig.chk(rig.d.saved==key+b-1 && rig.d.private_count==b && rig.d.private_capacity==k,"owner");
            std::cout<<"[";
            for(int q=0;q<7;q++){
                int want=rows.release(b,q),got=rig.act(q,9);
                rig.chk(want==r.ask(q) && want==got,"reply changed");
                rig.neutral();
                if(q)std::cout<<",";
                if(got==HOLD)std::cout<<"null";else std::cout<<got;
            }
            std::cout<<"]";
        }
        rig.chk(rig.writes==7 && rig.d.saved==key+7,"write count");
        std::cout<<"]}";
    }
    std::cout<<"]\n";
}
