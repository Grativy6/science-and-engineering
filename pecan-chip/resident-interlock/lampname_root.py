"""Two fixed, separate lamp-side observers beside the unmodified earlier reader."""
from gleam_root import HERE,need,change,text,sha,digest,pins,execute,prepare,save,Path,sys,tempfile
import gleam_root as previous
import gleam_run as previous_run
ROOT=previous.ROOT.parent/"lampname-01"
def assemble(d):
    files=previous.assemble(d)
    (d/"lampname.sv").write_bytes((HERE/"lampname.sv").read_bytes())
    return files+["lampname.sv"]
def fixture():
    s=previous_run.fixture().replace("module gleam_trial","module lampname_trial")
    s=change(s,"    reg previously_allowed,prior_send,prior_frame,beat;", """    reg previously_allowed,prior_send,prior_frame,beat;
    reg [127:0] nonce;
    wire ok=main_ok && present && observer_ok;
    wire [1:0] destination={show[3],show[0]};
    wire va,vb;
    wire [136:0] sa,sb;
    lampname_origin #(.ID(1)) one(clk,ok,vote,lamp_request,lamp[0],eye[0],destination,nonce,va,sa);
    lampname_origin #(.ID(2)) two(clk,ok,vote,lamp_request,lamp[3],eye[1],destination,nonce,vb,sb);
    reg voted,issued;
    reg [1:0] target_before;""")
    s=change(s,'                watch=0;active=0;', '''                if($fscanf(f,"%h",nonce)!=1)$fatal(1,"challenge");
                watch=0;active=0;''')
    s=change(s,"                    path={advance,qualified,waiting,kept,fresh};","""                    path={advance,qualified,waiting,kept,fresh};
                    voted=vote;issued=lamp_request;target_before=destination;""")
    return change(s,"                    if(instant>=940 && instant%20==0)",'''                    if(instant==560 || instant==940 || instant==1000 || instant==1180)
                        $display("origin %0d %0d %0d %0d %0d %0d %h %0d %h",t,instant,
                            voted,issued,target_before,va,sa,vb,sb);
                    if(instant>=940 && instant%20==0)''')
def vectors(items,challenges):
    v=previous_run.vectors(items).splitlines(keepends=True);i=0
    for (_,seq),c in zip(items,challenges,strict=True):
        v[i]=v[i].strip()+" "+c+"\n";i+=len(seq)+1
    need(i==len(v),"events")
    return "".join(v)
