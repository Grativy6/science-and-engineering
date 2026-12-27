// Independent differential check against No Catalog's unmodified all-slope test.
#include "corpus.hpp"
#include <iostream>
#include <stdexcept>
#include <algorithm>
using namespace peach;
using namespace std;

int start_at(int amount,int slope){
    if(!amount)return 0;
    return slope?divup(amount,slope):1000;
}
struct RowCheck{
    int candidates=0,kept=0,blocks=0,empty=0,complete=0;
    int old_geometry=0,old_range_skip=0,first_slope=0,second_slope=0;
    void print()const{
        cout<<"{\"candidates\":"<<candidates<<",\"kept\":"<<kept<<",\"families\":"<<blocks
            <<",\"empty\":"<<empty<<",\"whole\":"<<complete<<",\"original_geometry\":"<<old_geometry
            <<",\"original_range_skip\":"<<old_range_skip<<",\"lower_reject\":"<<first_slope
            <<",\"upper_reject_after_lower\":"<<second_slope<<"}";
    }
};
int main(){
    RowCheck wide,narrow;
    int count=0,slots=0,coincident=0;
    bool currentWide=false;
    auto close=[&](){
        if(!count)return;
        auto& h=currentWide?wide:narrow;
        h.blocks++;h.empty+=slots==0;h.complete+=slots==count;
        count=slots=0;
    };
    blocks([&](const Spec& s,int n,int span){
        if(s.kind!=Wide&&s.kind!=Narrow)return;
        bool large=s.kind==Wide;
        int p=s.p,q=s.q,d=q-p,len=large?s.r:s.w;
        int a1=len?s.a[1]:0,b1=len?s.b[1]:s.b[0];
        if((large&&s.t==1)||(!large&&s.x==a1&&s.y==b1))close();
        currentWide=large;
        bool valid=false;
        int start=0,end=s.w;
        auto& h=large?wide:narrow;
        h.candidates++;count++;
        if(large){
            start=anchor(s);end=s.t*q-s.y;
            h.old_geometry+=end<=255 && end-start>=7;
            h.old_range_skip+=end>255||end-start<7;
            int xlimit=d-a1;
            int ylimit=d-(b1-s.b[0]);
            int first=max({1,start_at(8-p+s.x+s.y,d),1+start_at(s.x,xlimit),
                           start_at(s.y-s.b[0],ylimit)});
            int last=min(divup(255,q),(255+s.y)/q);
            valid=s.y>=s.b[0] && s.t>=first && s.t<=last;
            if(!valid && s.y>=s.b[0] && s.t<1+start_at(s.x,xlimit))h.first_slope++;
            if(!valid && s.y>=s.b[0] && s.t>=1+start_at(s.x,xlimit) &&
               s.t<start_at(s.y-s.b[0],ylimit))h.second_slope++;
        }else{
            h.old_geometry++;
            bool forceL=len>=2 && s.a[2]==2*a1;
            bool forceH=len>=2 && s.b[2]==2*b1;
            bool l=forceL && s.x!=a1, u=forceH && s.y!=b1;
            valid=!l&&!u;h.first_slope+=l;h.second_slope+=!l&&u;
        }
        Profile original;
        bool oracle=attainable(s,original);
        if(oracle!=valid){
            cerr<<"p q r w x y t "<<p<<" "<<q<<" "<<s.r<<" "<<s.w<<" "<<s.x<<" "<<s.y<<" "<<s.t<<" expected "<<oracle<<"\n";
            throw runtime_error("family formula");
        }
        if(valid){
            h.kept++;slots++;
            int owners=0;
            for(int k=p;k<=q;k++){
                int lo=s.a[0],right=s.b[0];
                for(int j=1;j<=len;j++){
                    lo+=max(0,int(s.a[j]-s.a[j-1])-(q-k));
                    right+=max(0,int(s.b[j]-s.b[j-1])-(k-p));
                }
                if(large){
                    lo=max(start,(s.t-1)*k+1+lo)-start;
                    right=min(end,s.t*k-right)-start;
                }else{
                    lo=max(lo,int(k>q-s.x));
                    right=s.w-max(right,int(k<p+s.y));
                }
                need((lo<=right)==has(original.mask,k),"wrong live capacity");
                if(lo<=right){
                    need(lo==original.low[k]&&right==original.high[k],"endpoint mismatch");
                    owners+=right-lo+1;
                }else coincident++;
            }
            need(owners==occupants(original) && 256-(end-start)==trimmed_span(s,span),"extent");
        }
    });
    close();
    cout<<"{\"wide\":";wide.print();cout<<",\"narrow\":";narrow.print();
    cout<<",\"absent_lanes\":"<<coincident<<"}\n";
}
