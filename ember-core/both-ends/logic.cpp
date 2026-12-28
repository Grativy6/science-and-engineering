// Independent bit-parallel, two-state check of the final mapped netlist.
// All clocks are ideal. No propagation delay or analog behavior is modeled.
#include <fstream>
#include <vector>
#include <cstdint>
#include <iostream>
#include <cstdlib>
#include <string>
#include <functional>
using U=uint64_t;
using namespace std;
struct Gate {unsigned op,y,a[6];};
struct FF {unsigned q,qn,d,ck,rn,sn; U prev,next;};
struct Bus {
    vector<unsigned> bits;
    void read(){unsigned n;cin>>n;bits.resize(n);for(auto& x:bits)cin>>x;}
};
struct Case {U key,stock,k,job,result;};
static void need(bool b,string reason){
    if(!b){cerr<<reason<<"\n";exit(1);}
}
int main(){
    int nets,cells,rate,n,ready,reply;
    cin>>nets>>cells>>rate>>n>>ready>>reply;
    need(n>0&&n<=64&&reply==ready+9,"arguments");
    vector<Bus> in(19),out(9);
    vector<int> producer(nets,-2);
    vector<U> v(nets,0);
    producer[0]=producer[1]=-1; v[1]=~U(0);
    for(auto& bus:in){
        bus.read();for(auto x:bus.bits)producer[x]=-1;
    }
    for(auto& bus:out)bus.read();
    vector<Case> cases(n);
    for(auto& c:cases)cin>>c.key>>c.stock>>c.k>>c.job>>c.result;
    need(bool(cin),"missing cases");
    ifstream file("model",ios::binary);
    vector<Gate> model,seq;
    vector<FF> flops;
    for(int i=0;i<cells;i++){
        Gate g;file.read((char*)&g,sizeof(g));need(bool(file),"truncated");
        need(producer[g.y]==-2,"duplicate driver");
        if(!g.op){
            flops.push_back({g.y,g.a[0],g.a[1],g.a[2],g.a[3],g.a[4],0,0});
            producer[g.y]=producer[g.a[0]]=-1;v[g.a[0]]=~U(0);
        }else{producer[g.y]=model.size();model.push_back(g);}
    }
    vector<int> state(nets,0);
    function<void(int)> visit=[&](int i){
        if(state[i]==2||producer[i]==-1)return;
        need(producer[i]!=-2,"net "+to_string(i)+" has no driver");
        need(state[i]==0,"cycle");state[i]=1;
        auto g=model[producer[i]];
        for(auto a:g.a)visit(a);
        state[i]=2;seq.push_back(g);
    };
    for(auto& g:model)visit(g.y);
    for(auto& f:flops)for(auto a:{f.ck,f.d,f.rn,f.sn})visit(a);
    for(auto& o:out)for(auto a:o.bits)visit(a);
    need(seq.size()==model.size(),"missing logic");
    auto eval=[&](){
        for(auto& g:seq){
            switch(g.op){
#include "functions.inc"
            default:abort();
            }
        }
    };
    auto constant=[&](int port,bool level){for(auto x:in[port].bits)v[x]=level?~U(0):0;};
    auto load=[&](int port,auto what){
        for(unsigned i=0;i<in[port].bits.size();i++){
            U z=0;
            for(int j=0;j<n;j++)z|=((what(cases[j])>>i)&1)<<j;
            v[in[port].bits[i]]=z;
        }
    };
    auto answer=[&](int port,int j){
        U x=0;
        for(unsigned i=0;i<out[port].bits.size();i++)x|=((v[out[port].bits[i]]>>j)&1)<<i;
        return x;
    };
    auto step=[&](int j){
        constant(0,j<4);constant(1,j>=2&&j<6);
        constant(17,j>=1&&j<5);constant(18,j>=3&&j<7);
        eval();
        for(auto& f:flops){
            U ck=v[f.ck];
            if(ck!=0&&ck!=~U(0))abort();
            f.next=(ck&&!f.prev?v[f.d]:v[f.q]);
            f.next=(f.next|~v[f.sn])&v[f.rn];
            f.prev=ck;
        }
        for(auto& f:flops){v[f.q]=f.next;v[f.qn]=~f.next;}
    };
    for(auto a:{3,7,8,9,10,11,16})constant(a,true);
    load(14,[](Case c){return c.key;});
    for(int k=0;k<2;k++)for(int j=0;j<rate;j++)step(j);
    constant(2,true);
    for(int t=1;t<=reply+1;t++){
        if(t==ready+1){
            load(7,[](Case c){return c.job;});
            load(8,[](Case c){return c.job;});
        }
        constant(5,t==ready+1);constant(6,t==ready+2);
        for(int j=0;j<rate;j++)step(j);
        eval();
        for(int i=0;i<n;i++){
            auto c=cases[i];
            if(answer(0,i)!=(t>=ready)||answer(1,i)!=(t>=ready-1)||answer(2,i)||
              answer(3,i)!=(t==reply&&c.result==65535)||answer(4,i)!=(t==reply)||
              answer(5,i)||answer(6,i)!=(t==reply&&c.result!=65535?c.result:0)||
              (t>=ready&&(answer(7,i)!=c.k||answer(8,i)!=c.stock))){
                cerr<<"clock "<<t<<" key "<<c.key<<" signals";
                for(int k=0;k<9;k++)cerr<<" "<<answer(k,i);
                cerr<<" expected "<<c.k<<" "<<c.stock<<" "<<c.result<<"\n";
                exit(2);
            }
        }
    }
    cout<<"{\"loads\":"<<n<<",\"ready\":"<<ready<<",\"reply\":"<<reply<<",\"mismatches\":0}\n";
}