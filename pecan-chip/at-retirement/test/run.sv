// Program-driven test. Control words are fixture inputs. Request,
 // issue and retirement can only be observed inside the integrated chip.
module run;
    reg clk=0,reset_n=0,stall=0,kill=0;
    reg owner_manifest_bit=0,slot_current=0,owner_grant=0,stop=0;
    reg [1:0] private_cue=1;
    reg [15:0] rom[0:255];
    reg [31:0] ram[0:511];
    reg [16:0] fetch;
    wire [7:0] pc;
    wire [15:0] instruction=fetch[16]?fetch[15:0]:rom[pc];
    wire [8:0] address;
    wire [31:0] load_data=ram[address];
    wire [31:0] store_data,accumulator;
    wire write_en,halted,trap,report,review,spend;
    wire running_probe,open_probe,capture_probe,issue_probe,retire_probe,request_probe,fault_probe;
    ember_pecan chip(.*);
    integer f,id,count,nwords,ndata,i,j,k;
    reg [127:0] owner,observed;
    reg [7:0] pins;
    reg pre_retire;
    task tick;
        begin clk=1;#7;clk=0;#4;end
    endtask
    initial begin
        f=$fopen("programs.txt","r"); if(!f)$fatal(1,"no programs");
        while(!$feof(f))begin
            if($fscanf(f,"%d %d %d %d %h",id,count,nwords,ndata,owner)==5)begin
                reset_n=0;fetch=0;owner_grant=0;stall=0;kill=0;stop=0;slot_current=1;
                for(i=0;i<256;i=i+1)rom[i]=0;
                for(i=0;i<512;i=i+1)ram[i]=0;
                for(i=0;i<nwords;i=i+1)if($fscanf(f,"%h",rom[i])!=1)$fatal(1,"rom");
                for(i=0;i<ndata;i=i+1)if($fscanf(f,"%h",ram[i])!=1)$fatal(1,"ram");
                #10;tick;reset_n=1;observed=0;
                for(j=127;j>=0;j=j-1)begin
                    owner_manifest_bit=owner[j];#10;
                    if({write_en,review,spend,running_probe,issue_probe,retire_probe,request_probe}!==0)$fatal(1,"boot activity");
                    observed={observed[126:0],report};tick;
                end
                if(observed!==128'h504543414e2d454d4245522d31e13124)$fatal(1,"tag");
                $display("BOOT %d %032h",id,observed);
                for(k=0;k<count;k=k+1)begin
                    if($fscanf(f,"%h %h",pins,fetch)!=2)$fatal(1,"slot");
                    {reset_n,stall,kill,slot_current,owner_grant,stop,private_cue}=pins;#10;
                    if((issue_probe || retire_probe) && write_en)$fatal(1,"store on request");
                    if(retire_probe && !capture_probe)$fatal(1,"off schedule");
                    if(spend && (kill || stop || !owner_grant || !slot_current || trap || fault_probe))$fatal(1,"late veto");
                    pre_retire=retire_probe;
                    $write("T %0d %02h %04h %b%b%b%b%b%b%b%b%b%b %03h %08h ",k,pc,instruction,
                        running_probe,open_probe,capture_probe,issue_probe,retire_probe,fault_probe,write_en,review,spend,report,
                        write_en?address:0,write_en?store_data:0);
                    if(write_en)ram[address]<=store_data;
                    tick;
                    if(request_probe!==pre_retire)$fatal(1,"wrong edge");
                    $display("%02h %b%b%b %08h",pc,request_probe,halted,trap,accumulator);
                end
            end
        end
        $finish;
    end
endmodule
