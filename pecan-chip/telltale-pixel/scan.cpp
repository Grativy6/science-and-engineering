// Drive the observer from literal frame bits. Compare all pins after each scan.
#include "Vscan.h"
#include <iostream>
#include <string>
#include <cstdlib>
constexpr int N=192*128;
std::string frame[7];
static void need(bool ok){ if(!ok){std::cerr<<"scan comparison failed\n";std::exit(1);} }
static void clock_edge(Vscan& v){
    v.clk=0;v.eval();v.clk=1;v.eval();v.clk=0;v.eval();
}
int main(){
    for(auto& f:frame){std::cin>>f;need(f.size()==N);}
    Vscan v;
    v.reset_n=0;clock_edge(v);v.reset_n=1;
    int row,t,a,b,c,p,q,miss,cancel,flip,expectedMatch,expectedMismatch;
    int runs=0,checks=0;
    while(std::cin>>row>>t>>a>>b>>c>>p>>q>>miss>>cancel>>flip>>expectedMatch>>expectedMismatch){
        v.stop=0;v.start=1;v.start_row=row;clock_edge(v);v.start=0;
        v.start_row=(row+69)%128; // changes on this input must not retarget the scan
        for(int i=0;i<N;i++){
            int expected=(row*192+i)%N;
            need(v.active && !v.done && !v.agree && v.y==expected/192 && v.x==expected%192);
            ++checks;
            int chosen=i<p?a:(i<q?b:c);
            v.sensed=(frame[chosen][expected]=='1')^(flip==i);
            v.expected=frame[t][expected]=='1';
            v.valid=(i!=miss);v.stop=(i==cancel);
            clock_edge(v);
            if(v.stop)break;
        }
        need(!v.active && v.done && v.agree==expectedMatch && v.mismatch==expectedMismatch);
        need(v.complete==(miss<0 && cancel<0) && v.missing==(miss>=0) && v.cancelled==(cancel>=0));
        ++runs;
    }
    std::cout<<"PASS "<<runs<<" scans, "<<checks<<" addresses checked\n";
}
