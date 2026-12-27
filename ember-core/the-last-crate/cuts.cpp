// Keep the saved trace in the test process. The device has no trace input.
#include "Vprobe.h"
#include <array>
#include <iostream>
#include <stdexcept>
#include <vector>
using namespace std;
static Vprobe d;
void require(bool x,const char *why){ if(!x)throw runtime_error(why); }
void edge(){d.clk=1;d.eval();d.clk=0;d.eval();}
void reset(){
    d.reset_n=0;d.run=1;d.clk=0;d.eval();edge();
    require(!d.remembered&&!d.finished&&!d.emit&&!d.testing,"reset");
    d.reset_n=1;d.eval();
}
// Compare the entire observed schedule and row payload, including idle edges.
using Sample=array<unsigned,16>;
Sample snapshot(){
    return {d.emit,d.testing,d.checking,d.quick,d.width,d.caps,d.phase_number,
            d.rows[0],d.rows[1],d.rows[2],d.rows[3],d.slots,d.remembered,d.veto,
            d.boxes,unsigned(d.testing_bill+2*d.testing_count)};
}
int main(){
    reset();
    vector<Sample> trace;
    vector<unsigned> cuts;
    int late=0,accepted=0;
    cout<<"{\"late\":[";
    while(!d.finished){
        require(trace.size()<200000,"hung");
        if(d.remembered){
            cuts.push_back(trace.size());
            if(d.veto){
                if(late++)cout<<",";
                require(!d.emit,"veto did not win");
                cout<<"{\"edge\":"<<trace.size()+1<<",\"width\":"<<unsigned(d.width)
                    <<",\"phase\":"<<unsigned(d.phase_number)<<",\"count\":"<<unsigned(d.boxes)
                    <<",\"rows\":[";
                bool first=true;
                for(unsigned k=1;k<=7;k++)if(d.caps&(1u<<(k-1))){
                    unsigned pair=d.rows[(k-1)/2]>>(16*((k-1)%2));
                    if(!first)cout<<",";
                    cout<<"["<<k<<","<<(pair&255)<<","<<((pair>>8)&255)<<"]";
                    first=false;
                }
                cout<<"]}";
            }
        }
        trace.push_back(snapshot());accepted+=d.emit;edge();
    }
    require(trace.size()==132292&&late==4&&accepted==49392&&cuts.size()==398,"control");
    size_t replay=0;
    for(auto cut:cuts){
        reset();
        for(unsigned i=0;i<cut;i++)edge();
        require(d.remembered && snapshot()==trace[cut],"wrong interrupted state");
        // Replace this edge with a sampled reset, then check a complete restart.
        reset();
        for(auto const& want:trace){
            require(!d.finished && snapshot()==want,"different restart");
            ++replay;edge();
        }
        require(d.finished&&!d.emit&&!d.remembered,"end");
    }
    cout<<"],\"pending\":"<<cuts.size()<<",\"first\":"<<cuts.front()+1
        <<",\"last\":"<<cuts.back()+1<<",\"compared_edges\":"<<replay
        <<",\"stage_ticks\":"<<trace.size()<<",\"accepted\":"<<accepted<<"}\n";
}
