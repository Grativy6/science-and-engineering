// The stream oracle runs each private path from reset while advancing
// the unmodified C++ enumerator continuously through all sixteen.
void launch(){
    d.member=d.probe_slot=d.reset_n=d.start=d.clk=0;
    d.route=side;d.eval();step();tick=0;
    d.reset_n=1;d.start=1;step();d.start=0;
    d.route=15-side;d.eval();
}
int main(){
    launch();
    if(slim)corpus_blocks(compare);
    else blocks([](const Spec& s,int n,int span){compare(s,n,span,{});});
    next();check(d.finished&&d.drained&&weight==0&&side==15,"incomplete");
    check(cursor-1==(slim?4201456087ULL:7433170327ULL),"final range");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"walk_done\":"<<tick<<",\"blocks\":"<<emitted
             <<",\"positions\":"<<cursor-1<<",\"paths\":[";
    for(int j=0;j<16;j++){
        if(j)std::cout<<",";
        check(scans[j]==tick,"public timing");
        std::cout<<"{\"path\":"<<j<<",\"pad\":"<<pad[j]<<",\"active\":"<<tick-1-pad[j]
                 <<",\"first\":"<<initial[j]<<",\"last\":"<<end_id[j]<<",\"live\":"<<valid_start[j]<<"}";
    }
    std::cout<<"]";
