#include "Vdigit_check.h"
#include <iostream>
#include <stdexcept>
#include <cstdint>
int main(){
    Vdigit_check d;
    unsigned first=0,pairs=0;
    for(unsigned den=1;den<=256;den++){
        d.den=den;
        for(int mode=0;mode<=1;mode++){
            unsigned base=mode?4:2;
            d.count=mode;
            for(unsigned r=0;r<(mode?den:1);r++)for(unsigned h=0;h<base;h++){
                d.rem=r;
                d.quot=uint64_t(h)<<(mode?31:32);
                d.eval();
                if(d.result!=(base*r+h)/den || d.residue!=(base*r+h)%den || d.residue>=den)
                    throw std::runtime_error("quotient digit or residual wrong");
                if(mode)pairs++;else first++;
            }
        }
    }
    std::cout<<"{\"first\":"<<first<<",\"pairs\":"<<pairs<<",\"steps\":17}\n";
}
