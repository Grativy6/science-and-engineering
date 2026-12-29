// Independent test in digit units. Generate schedules by scanning once
// from the left. No binary row construction or Python code is used.
#include <array>
#include <algorithm>
#include <cassert>
#include <iostream>
#include <cstdint>
using namespace std;
using row=array<int,16>;
const row tap={1,0,2,0,1,1,0,1,0,9,1,0,1,2,13,1};
int mul(int x,int y){
    int z=0;
    for(int i=0;i<4;i++){
        if(y&1)z^=x;
        x=x*2; if(x>=16)x^=19;
        y/=2;
    }
    return z;
}
int rankof(uint32_t mask){
    array<row,32> mat={};
    int n=0,r=0;
    for(int i=0;i<32;i++)if((mask>>i)&1){
        if(i<16)mat[n][i]=1;
        else for(int j=0;j<16;j++)mat[n][j]=tap[(j+32-i)%16];
        ++n;
    }
    for(int col=0;col<16;col++){
        int i=r;
        while(i<n&&!mat[i][col])++i;
        if(i==n)continue;
        swap(mat[i],mat[r]);
        int inv=1;
        while(inv<16&&mul(mat[r][col],inv)!=1)++inv;
        if(inv==16)throw 1;
        for(int j=col;j<16;j++)mat[r][j]=mul(mat[r][j],inv);
        for(int k=r+1;k<n;k++){
            int d=mat[k][col];
            if(d)for(int j=col;j<16;j++)mat[k][j]^=mul(mat[r][j],d);
        }
        ++r;
    }
    return r;
}
int counts[5][3]={};
void walk(int digit,bool speaker,int switches,uint32_t mask){
    if(digit==32){
        int l=rankof(mask),r=rankof(~mask);
        counts[switches][(l==16)+(r==16)]++;
        cout<<mask<<" "<<l<<" "<<r<<"\n";
        return;
    }
    walk(digit+1,speaker,switches,mask|(uint32_t(speaker)<<digit));
    if(digit>0&&switches<4)
        walk(digit+1,!speaker,switches+1,mask|(uint32_t(!speaker)<<digit));
}
int main(){
    walk(0,false,0,0);walk(0,true,0,0);
    int n=0;
    for(auto &v:counts){
        if(v[0])return 1;
        cerr<<v[0]<<" "<<v[1]<<" "<<v[2]<<"\n";
        n+=v[1]+v[2];
    }
    if(n!=72914)return 2;
    cerr<<"PASS "<<n<<" ordered schedules\n";
}
