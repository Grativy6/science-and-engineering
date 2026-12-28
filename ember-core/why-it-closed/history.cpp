// Appended to the same fixture helpers as reader.cpp.
// Give a hypothetical observer all earlier receipts, even after collection.
// Use the same number of clocks and the same pre-decision stimuli in each trio.
int main(){
    const int past[]={DATA,STOP,EMPTY,DATA,STOP,STOP,DATA,EMPTY,DATA,DATA,STOP,EMPTY,EMPTY,DATA,STOP,DATA};
    for(int length:{0,1,4,16})for(int keep:{0,1})for(int cause:{STOP,DATA,EMPTY}){
        fresh();string saved;
        for(int i=0;i<length;i++){
            int x=past[i];read_turn(x==STOP?END:-1,x==DATA?2:-1,x,false,x==EMPTY);
            until(3);check(d.a==17*x,"earlier receipt");
            saved+=char('0'+(d.a&15));
            collect(x);reserve();
        }
        active=cause;
        for(int e=0;e<=END;e++){
            int tick=e/2+1;
            d.request=tick==R-8;d.confirm=tick==R-7;
            d.eval();quiet();
            if(e==END){
                check(d.w==255&&!d.a&&!d.veto&&!d.command&&d.reader_reset_n,"pre-release");
                if(cause==STOP)d.withdraw=1;
                if(cause==EMPTY)d.owner_live=0;
                d.eval();
            }
            d.clk=e%2==0;d.eval();
            if(e!=END||cause!=DATA)quiet();
            else check(d.visible&&d.word==2&&!d.held,"positive history");
        }
        int sent=d.visible;
        d.clk=0;d.grant=1;d.withdraw=d.request=d.confirm=0;d.owner_live=1;d.eval();
        step(true);step(true);quiet();
        check(d.command==2&&d.target==17*cause,"same elapsed cut");
        write_byte(2,d.target,keep?15:0);
        cut(3);
        check(!d.issue&&!d.ready&&d.w==255&&d.a==(keep?cause:0),"restart");
        active=keep?cause:UNKNOWN;
        cout<<length<<" "<<(length?saved:"-")<<" "<<keep<<" "<<cause<<" "<<sent<<" "<<int(d.w)<<" "<<int(d.a);
        for(int j=0;j<7;j++){
            quiet();check(!d.ready&&!d.issue&&d.veto,"no authority after cut");
            cout<<" "<<int(d.w)<<","<<int(d.a)<<","<<int(d.command)<<","<<int(d.reason);
            step();
        }
        check(d.present&&d.reason==active,"recovered label");
        cout<<" "<<int(d.reason)<<endl;
    }
}
