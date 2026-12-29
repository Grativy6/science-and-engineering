"""Connect the new endpoints to the previous registered lamp. Keep the wire external."""
from atlamp_root import HERE,need,change,text,sha,digest,pins,execute,prepare,save,Path,sys,tempfile
import atlamp_root as prior
ROOT=prior.ROOT.parent/"gleam-01"
PORTS="""    input wire [1:0] eye,input wire incoming,returned_ack,reply_flip,observer_ok,
    input wire [5:0] payload,output wire [5:0] word,output wire ready_mail,
    output wire got,mail_error,confirmed,flip,output wire [4:0] record,
"""
def shell(d):
    s=text(d/"catchup_reader.sv");head=s[:s.index(");")+2]
    head=change(head,"module atlamp_reader","module gleam_top")
    head=change(head,"    input wire local_ok,",PORTS+"    input wire local_ok,")
    return head+"""
    atlamp_reader #(.CUT(CUT)) earlier(.*);
    wire observing=main_ok && present && observer_ok;
    gleam_sender sender(.clk(clk),.run(observing),.request(lamp_request),
        .driver({lamp[3],lamp[0]}),.eye(eye),.returned_ack(returned_ack),
        .reply_flip(reply_flip),.ready(ready_mail),.word(word));
    gleam_reader recipient_record(.clk(clk),.run(observing),.request(lamp_request),
        .named({show[3],show[0]}),.incoming(incoming),.payload(payload),
        .flip(flip),.got(got),.mail_error(mail_error),.record(record),.confirmed(confirmed));
endmodule
"""
def assemble(d):
    fs=prior.assemble(d)
    (d/"gleam_receipt.sv").write_bytes((HERE/"gleam_receipt.sv").read_bytes())
    (d/"gleam_top.sv").write_bytes(shell(d).encode())
    return fs+["gleam_receipt.sv","gleam_top.sv"]
