// Drive exact PECAN inputs, inspecting only recipient data and test pins.
// Edge 0 is rise 1. Edge 2*(R-1) is the primary decision.
#include "Vfirst_light.h"
#include <cstdint>
#include <iostream>
#include <cstdlib>
#include <string>
#include <vector>
using namespace std;
constexpr int R=SIZE_BITS==32?865:852, END=2*(R-1);
Vfirst_light d;
long long edges=0;
int rows=0;
struct Trial { uint64_t id; int job, expected; };
const Trial standard{19801873,0,2};
void need(bool ok,const string &tag,int e){
    if(!ok){
        cerr<<"FAIL "<<SIZE_BITS<<" "<<tag<<" at half-edge "<<e<<" visible "<<int(d.visible)
            <<" held "<<int(d.held)<<" data "<<d.word<<" write "<<int(d.write_enable)<<endl;
        exit(4);
    }
}
void reset(){
    d.reset_n=0;d.clk=0;d.eval();
    d.clk=1;d.eval();d.clk=0;d.eval();
    need(!d.visible&&!d.word&&!d.held&&!d.write_enable,"reset",-1);
}
int run(const string& mode,int event=-9,Trial q=standard,int expected=2){
    reset();
    int calls=0,result=-1;
    bool extra=mode=="repeat" || mode=="expired";
    int deadline=END+(extra?26:4);
    int req=R-8+(mode=="expired");
    for(int e=0;e<=deadline;e++){
        int tick=1+e/2;
        bool hit=e==event;
        d.write_done=d.bound=1;
        d.stop=hit&&mode=="stop";
        d.saved=q.id+(hit&&mode=="saved");d.offer=0;
        d.source_bound=d.source_quiet=d.allow_move=0;
        d.permit=63-(hit&&mode=="permission");
        d.allow_capacity=!(hit&&mode=="capacity");
        if(hit&&mode=="binding")d.bound=0;
        d.request=tick==req || (mode=="repeat"&&tick==R+2);
        d.confirm=tick==req+1 || (mode=="repeat"&&tick==R+3);
        d.code=q.job;d.owner_code=q.job+(mode=="wrong_code");
        d.reset_n=!(hit&&mode=="reset");
#if GUARDED
        d.fresh_issue=(e==0&&mode!="no_issue") || (hit&&mode=="duplicate");
        d.owner_live=!(hit&&mode=="owner");
        d.history_ok=!(hit&&mode=="history");
        d.changes=hit?(mode=="renew"?1:mode=="swap"?2:mode=="audience"?4:mode=="rewrite"?8:0):0;
#endif
        // Deliberate boundary. Both changes occur between adjacent edges.
        // In 'reported' the source retains a revision notice through the edge.
        if (hit && (mode=="gap" || mode=="reported")){
            d.permit=62; d.eval();
            need(!d.visible&&!d.word&&!d.held&&!d.write_enable,mode,e);
            d.permit=63;
#if GUARDED
            if(mode=="reported")d.changes=1;
#endif
        }
        d.eval();
        if(e<=END)need(!d.visible&&!d.word&&!d.held&&!d.write_enable,mode,e);
        d.clk=(e%2==0);d.eval();++edges;
        need(!d.write_enable&&!d.old_enabled&&!d.new_word,mode,e);
        if(d.visible){
            need(e==END||e==END+1,mode,e);
            int got=d.held?65535:int(d.word);
            need(!d.held||d.word==0,mode,e);
            if(e==END){result=got;calls++;}
            else need(result==got,mode,e);
        }else need(!d.word&&!d.held,mode,e);
        need(bool(d.visible)==(expected>=0&&(e==END||e==END+1)),mode+" visibility",e);
    }
    need(calls==int(expected>=0)&&result==expected,mode,event);
    ++rows;return result;
}
void sample(const string& name,int e,int expected,Trial t=standard){
    int result=run(name,e,t,expected);
    cout<<"case "<<name<<" "<<e<<" "<<result<<endl;
}
int main(){
    Trial t;int n=0;
    while(cin>>t.id>>t.job>>t.expected){run("unchanged",-9,t,t.expected);n++;}
    need(n==(SIZE_BITS==32?59:60),"fixture",n);
    cout<<"fixtures "<<n<<endl;
    sample("unchanged",-9,2);
    sample("permission",END,-1);
    sample("permission",END-1,GUARDED?-1:2);
    sample("permission",2,GUARDED?-1:2);
    sample("renew",END,GUARDED?-1:2);
    sample("swap",END-1,GUARDED?-1:2);
    sample("history",END,GUARDED?-1:2);
    sample("wrong_code",-9,-1);
    sample("gap",END,2);
    sample("reported",END,GUARDED?-1:2);
    sample("permission",END+1,2);
    sample("renew",END+1,2);
#if GUARDED
    for(string nm:{"owner","history","renew","swap","audience","rewrite","binding","stop","saved","capacity","duplicate"})
        for(int e:{2,END-19,END-16,END-14,END-2,END-1,END})sample(nm,e,-1);
    for(string nm:{"no_issue","expired"})sample(nm,-9,-1);
    sample("duplicate",1,-1);
    sample("repeat",-9,2);
    for(int e:{1,END-17,END-1,END})sample("reset",e,-1);
    sample("owner",END+1,2);
    sample("swap",END+1,2);
    sample("unchanged",-9,-1,{19801873,8,-1});
    sample("unchanged",-9,-1,{0,0,-1});
    sample("unchanged",-9,-1,{(uint64_t(1)<<SIZE_BITS)-1,0,-1});
    sample("unchanged",-9,65535,{374317,2,65535});
    sample("renew",END,-1,{374317,2,65535});
    sample("owner",END-1,-1,{374317,2,65535});
    sample("unchanged",-9,2);
    vector<string> sweeps={"permission","renew","swap","audience","rewrite","owner","history"};
#else
    vector<string> sweeps={"permission"};
#endif
    for(const string &nm:sweeps){
        string observed;
        for(int e=0;e<=END;e++){
            // Original controller reads permit in REVIEW and the seven SCAN rises.
            bool old_check=(e%2==0 && e>=END-14);
            int answer=run(nm,e,standard,GUARDED||old_check?-1:2);
            observed+=answer<0?'0':'1';
        }
        cout<<"sweep "<<nm<<" "<<observed<<endl;
        cerr<<SIZE_BITS<<" "<<nm<<" "<<observed.size()<<" injected"<<endl;
    }
    sample("unchanged",-9,2);
    cout<<"total "<<rows<<" "<<edges<<endl;
}
