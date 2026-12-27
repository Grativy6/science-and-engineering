// Standalone cold/warm client. No catalog files, test vectors or fixtures.
#include "corpus.hpp"
#include <chrono>
#include <iostream>
#include <sstream>
#include <string>
using namespace peach;
void describe(const Reader& r){
    std::cout<<"{\"id\":"<<r.id<<",\"base\":"<<r.base<<",\"width\":"<<r.width
             <<",\"stock\":"<<r.stock()<<",\"capacity\":"<<r.k<<",\"mode\":"<<r.s.kind<<",\"answers\":[";
    for(int j=0;j<7;j++)std::cout<<(j?",":"")<<r.ask(j);
    std::cout<<"]}"<<std::endl;
}
int main(int argc,char**argv){
    try{
        need(argc>=3,"owner 32|33 code [signed changes ...] OR owner 32|33 --log < trusted.txt");
        int bits=std::stoi(argv[1]);
        need(bits==32||bits==33,"width");
        U code=0;
        if(std::string(argv[2])=="--log"){
            // First line is count and capacity, then one count and capacity
            // per possible member of the listener's trusted set.
            int n,k;need(bool(std::cin>>n>>k),"missing owner");
            Profile v;bool member=false;
            for(int x,c;std::cin>>x;){
                need(bool(std::cin>>c)&&x>=0&&x<=255&&c>=1&&c<=7,"inventory");
                member|=x==n&&c==k;
                if(!has(v.mask,c))v.set(c,x,x);
                else{
                    if((x-v.low[c])%c)v.same=false;
                    v.low[c]=std::min(int(v.low[c]),x);v.high[c]=std::max(int(v.high[c]),x);
                }
            }
            need(std::cin.eof()&&member,"invalid history");
            code=bits==32?enroll32(v,n,k):enroll(v,n,k);
        }else{
            size_t end=0;code=std::stoull(argv[2],&end,10);
            need(end==std::string(argv[2]).size() && code>0 && code<(1ULL<<bits),"invalid ID");
        }
        auto r=bits==32?decode32(code):decode(code);
        describe(r);
        for(int i=3;i<argc;i++){
            std::string z=argv[i];
            if(z=="power")r=bits==32?decode32(r.id):decode(r.id);
            else r.move(std::stoi(z));
            describe(r);
        }
    }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
