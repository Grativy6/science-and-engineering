// The first address above the cut can be a reserved hole. Test the true
// first legal position as well as the two numeric neighbors of the cut.
int main(){
    Bench bench;
    unsigned count;
    U split;
    std::cin>>count>>split;
    std::cout<<"[";
    for(unsigned i=0;i<count;i++){
        U id;int live,fault,when;
        std::cin>>id>>live>>fault>>when;
        need(bool(std::cin),"input");
        if(i)std::cout<<",";
        if(live<0){
            try {
                auto r=slim?decode32(id):decode(id);
                live=r.k>0;
            } catch(const std::invalid_argument&){live=0;}
        }
        bench.trial("test",id,live,fault,when,split);
    }
    std::cout<<"]\n";
}
