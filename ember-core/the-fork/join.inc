void launch(){
    d.member=0;d.probe_slot=0;d.reset_n=0;d.start=0;d.clk=0;
    d.upper=side;d.eval();step();tick=0;
    d.reset_n=1;d.start=1;step();d.start=0;
    // The route is sampled once. Opposite values later must have no effect.
    d.upper=!side;d.eval();
}
int main(){
    launch();
    if(slim)corpus_blocks(compare);
    else blocks([](const Spec& s,int n,int span){compare(s,n,span,{});});
    next();check(d.finished && d.drained && weight==0 && side==1,"extra block");
    check(cursor-1==(slim?4201456087ULL:7433170327ULL),"total range");
    check(last_low+1==splice_point && first_valid_high>=splice_point,"seam");
    check(scans[0]==scans[1],"unequal public schedule");
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"walk_done\":"<<tick<<",\"blocks\":"<<emitted<<",\"positions\":"<<cursor-1
             <<",\"split\":"<<splice_point<<",\"first_high\":"<<first_valid_high<<",\"last_low\":"<<last_low
             <<",\"first_hole\":"<<first_hole<<",\"pad\":["<<pad[0]<<","<<pad[1]<<"]";
