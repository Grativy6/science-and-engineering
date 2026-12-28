// The reference cursor runs continuously through all 48 expanded segments.
// Each test starts at the original entry of its door.
void launch(){
    d.member=d.probe_slot=d.reset_n=d.start=d.clk=0;
    d.route=side;d.extent_in=at[side][3];d.offset=at[side][piece];
    d.eval();step();tick=0;
    d.reset_n=1;d.start=1;step();d.start=0;
    d.route=15-side;d.offset=~U(0)>>31;d.extent_in=1;d.eval();
    fences=0;skips=0;
}
int main(){
    for(auto& line:at)for(int i=1;i<=3;++i)std::cin>>line[i];
    check(bool(std::cin),"missing limits");
    launch();
    if(slim)corpus_blocks(compare);
    else blocks([](const Spec& s,int n,int span){compare(s,n,span,{});});
    next();check(d.finished&&d.drained&&weight==0&&side==15&&piece==2,"incomplete");
    check(cursor-1==(slim?4201456087ULL:7433170327ULL),"final range");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"walk_done\":"<<tick<<",\"blocks\":"<<emitted
             <<",\"positions\":"<<cursor-1<<",\"paths\":[";
    for(int j=0;j<16;j++){
        if(j)std::cout<<",";
        auto pad=std::min(rest[j][0],std::min(rest[j][1],rest[j][2]));
        std::cout<<"{\"path\":"<<j<<",\"pad\":"<<pad<<",\"active\":"<<tick-1-pad
                 <<",\"first\":"<<initial[j]<<",\"last\":"<<end_id[j]<<",\"live\":"<<valid_start[j]
                 <<",\"runs\":[";
        for(int v=0;v<3;v++){
            check(scans[j][v]==tick,"unequal public timing");
            if(v)std::cout<<",";
            std::cout<<tick-4-rest[j][v];
        }
        std::cout<<"],\"peaks\":["<<peaks[j][0]<<","<<peaks[j][1]<<","<<peaks[j][2]
          <<"],\"keys\":["<<keys[j][0]<<","<<keys[j][1]<<","<<keys[j][2]
          <<"],\"types\":["<<types[j][0]<<","<<types[j][1]<<","<<types[j][2]<<"]}";
    }
    std::cout<<"]";
