#include "Vscalar.h"
#include <stdexcept>
#include <iostream>
#include <numeric>
#include <vector>
#include <algorithm>
#include <cstdint>
static void check(bool ok,const char* what){if(!ok)throw std::runtime_error(what);}
int main(){
    Vscalar d;
    int heads=0,codes=0,widths=0,positions=0,groups=0;
    uint64_t stock=0;
    for(unsigned s=1;s<=256;s++)for(unsigned v=0;v<8;v++){
        d.span=s;d.quot=uint64_t(v)<<30;d.eval();
        check(d.digit3==v/s&&d.remain3==v%s,"head");
        heads++;
    }
    for(int mask=0;mask<64;mask++){
        std::vector<int> list;
        for(int k=0;k<729;k++){
            bool ok=true;
            int r=k;
            for(int j=5;j>=0;j--,r/=3)if(!(mask&(1<<j))&&r%3)ok=false;
            if(ok)list.push_back(k);
        }
        d.active_digits=mask;
        for(int rev=0;rev<2;rev++)for(int k=0;k<int(list.size());k++){
            d.reverse_side=rev;d.phase_index=k;d.eval();
            check(d.count==list.size()&&d.member==list[rev?list.size()-1-k:k],"ternary order");
            codes++;
        }
    }
    for(int m=1;m<=6;m++){
        int full=1;
        for(int k=m;k<=7;k++)full=std::lcm(full,k);
        for(int L=2*m;L<=full;L+=m){
            int mask=0,lcm=1;
            for(int k=m;k<=7;k++)if(L%k==0){
                lcm=std::lcm(lcm,k);mask|=1<<k;
            }
            if(L!=lcm)continue;
            int top=254+m-(L==full?0:L);
            bool trim=SIZE_BITS==32&&m==1&&L%7==0&&L!=420;
            auto hit=[&](int x){for(int k=m;k<=7;k++)if((mask&(1<<k))&&x%k==0)return true;return false;};
            for(int w=1;w<=std::min(255,top);w++){
                int h=std::min(L,top-w+1);
                d.trim_arg=trim;d.ks=mask;d.width_arg=w;d.h=h;
                int correct[12]{};
                for(int i=0;i<h;i++){
                    positions++;
                    if(!hit(i)||!hit(i+w)||(trim&&w>6&&i>0&&(i+w)%7))continue;
                    for(int k=m;k<=7;k++)if(mask&(1<<k))
                        for(int j=i;j<=i+w;j++)if(j%k==0)correct[i%12]+=256-w;
                }
                for(int r=0;r<12;r++){
                    d.residue=r;d.eval();
                    check(d.contribution==correct[r],"residue total");
                    stock+=d.contribution;groups++;
                }
                widths++;
            }
        }
    }
    std::cout<<"{\"bits\":"<<SIZE_BITS<<",\"heads\":"<<heads<<",\"codes\":"<<codes
             <<",\"widths\":"<<widths<<",\"phases\":"<<positions<<",\"groups\":"<<groups
             <<",\"addresses\":"<<stock<<"}\n";
}
