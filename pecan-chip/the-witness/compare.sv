module compare;
    integer panel,gate,seal,obs,proof,e,raw,wp,wg,ws,wo,ww,edge_expected;
    integer events,fd,n,np,ns,nw;
    wire [1:0] outgate;
    wire [2:0] outobs;
    wire start_event,write_seal,write_proof;
    // 0 idle, 1 grant, 2 ask, 3 stop, 4 main loss, 5 blackout,
    // 6 replace host (no step), 7 missed light, 8 bad timing or reserve
    wire live=e!=4 && e!=5;
    wire active=panel==1 && e!=3;
    grant_step u(gate[1:0],active,e==2,live,e!=8,e!=6,seal[7:0],
                 outgate,write_seal,start_event);
    witness_step w(obs[2:0],e!=5,start_event && e!=7,e!=6,outobs,write_proof);
    initial begin
        fd=$fopen("rows.txt","r"); if(!fd)$fatal(1,"rows");
        events=0;
        while(!$feof(fd))begin
            n=$fscanf(fd,"%d %d %d %d %d %d %d %d %d %d %d %d %d\n",
                panel,gate,seal,obs,proof,e,raw,wp,wg,ws,wo,ww,edge_expected);
            if(n!=13)$fatal(1,"format");
            #1;
            // The maintained panel and memory adapter are fixture contracts.
            np=e==3 ? 2 : (e==1 && panel==0 ? 1 : panel);
            ns=(!live && gate==1) ? raw : (write_seal ? 0 : seal);
            nw=(e==5 && obs==3) ? raw : (write_proof ? 0 : proof);
            if({np,ns,nw}!=={wp,ws,ww} || outgate!==wg[1:0] ||
                outobs!==wo[2:0] || start_event!==edge_expected[0])
               $fatal(1,"transition %0d",events);
            events=events+1;
        end
        if (events!=1218) $fatal(1,"coverage");
        $display("PASS %0d gate and witness transitions",events);
        $finish;
    end
endmodule
