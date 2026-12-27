// All reachable guard states, all binary input valuations, independent rule.
#include "Vport_probe.h"
#include <stdexcept>
#include <iostream>
Vport_probe d;
int edges=0,allows=0;
bool tick(unsigned pins){
    d.pins=pins;d.clk=0;d.eval();bool output=d.request;
    d.clk=1;d.eval();return output;
}
void prepare(int stage){
    tick(0);
    if(stage>0)tick(11);
    if(stage>1)tick(15);
    if(stage>2)tick(15+32+64+256+5*1024+2*8192);
    if(d.step!=stage)throw std::runtime_error("unreachable");
}
int main(){
    for(int state=0;state<4;state++)for(unsigned v=0;v<(1u<<17);++v){
        prepare(state);
        const bool ready=(v&27)==11, open=v&4, fresh=v&32;
        const int port=(v>>6)&3, who=(v>>8)&3, dest=(v>>10)&7, job=v>>13;
        int next=0;bool forward=false;
        if(ready && !open)next=fresh?0:1;
        if(ready && open && !fresh && state)next=state==1?2:state;
        if(ready && open && fresh && who==port && dest==5 && job==2){
            if(state==2 && who==1)next=3;
            forward=(state==3 && who==2);
        }
        bool answer=tick(v);
        if(answer!=forward||d.step!=next)throw std::runtime_error("transition");
        edges++;allows+=answer;
    }
    std::cout<<"{\"transitions\":"<<edges<<",\"request_edges\":"<<allows<<"}\n";
}
