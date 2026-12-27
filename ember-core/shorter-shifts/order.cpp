// A deliberately wrong permutation in the oracle only. No hardware is changed.
#include "corpus.hpp"
#include <iostream>
using namespace peach;
struct Group { Spec spec{}; Profile allowed{}; U start=0; };

void test(bool compact){
    U cursor=1;
    Group g[2];
    int found=0;
    auto note=[&](const Spec& s,int n,int stride,const Profile& owner){
        if(s.kind==Spare && s.p==2 && s.w==2 && s.x==4){
            need(found<2 && s.y==2*found && n==3 && stride==254,"mirror definition");
            g[found++]={s,owner,cursor};
        }
        cursor+=U(n)*stride;
    };
    if(compact) corpus_blocks(note);
    else blocks([&](const Spec& s,int n,int stride){note(s,n,stride,{});});
    need(found==2 && g[0].start+762==g[1].start,"adjacent");
    int changed=0, stock=0, opened=0, hidden=0;
    int final[2]{};
    for(int side=0;side<2;side++){
        for(int offset=0;offset<762;offset++){
            U id=g[side].start+offset;
            auto retrieve=[&](const Group& h){
                if(compact)return unpack32(h.spec,h.allowed,offset/254,offset%254,id);
                return restore(h.spec,offset/254,offset%254,id);
            };
            Reader original=retrieve(g[side]), exchanged=retrieve(g[1-side]);
            int a=original.ask(3), b=exchanged.ask(3);
            need((a==HOLD)!=(b==HOLD),"permission did not alternate");
            need(original.k==exchanged.k,"capacity");
            for(int job=0;job<7;job++)if(job!=3)
                need(original.ask(job)==HOLD && exchanged.ask(job)==HOLD,"unrelated answer");
            changed+=a!=b;stock+=original.stock()!=exchanged.stock();
            opened+=a==HOLD && b!=HOLD;hidden+=a!=HOLD && b==HOLD;
            if(offset==761)final[side]=a;
        }
    }
    need(changed==1524 && stock==508 && opened==762 && hidden==762,"permutation");
    std::cout<<"{\"bits\":"<<(compact?32:33)<<",\"first\":"<<g[0].start
             <<",\"past\":"<<g[1].start+762<<",\"changed\":"<<changed
             <<",\"stock_changed\":"<<stock<<",\"hold_to_value\":"<<opened
             <<",\"value_to_hold\":"<<hidden<<",\"last_replies\":["<<final[0]<<","<<final[1]<<"]}";
}
int main(){std::cout<<"[";test(true);std::cout<<",";test(false);std::cout<<"]\n";}
