"""Compose the existing reader with the new public scanner and private replay."""
from pathlib import Path
import json,shutil,sys
HERE=Path(__file__).resolve().parent
TRAY=HERE.parent/"tray-windows"
sys.path.insert(0,str(TRAY))
from link import PREV,PRIOR,selector,need,run,build,main,HOT,EARLIER,cases
sys.path.insert(0,str(HERE))

def patch(text,original,replacement):
    need(text.count(original)==1,original)
    return text.replace(original,replacement)

def decoder():
    s=selector()
    s=patch(s,"GOOD=5,BAD=6;","GOOD=5,BAD=6,REPLAY=7;")
    s=patch(s,"    wire [32:0] limit=cursor+33'(item.slots)*33'(item.span)*33'(repeats);","""
    wire [32:0] extent=item.kind>=9 ? item.rows[32:0] :
                      33'(item.slots)*33'(item.span)*33'(repeats);
    wire [32:0] limit=cursor+extent;
    reg [8:0] phase_index;
    wake_block_t leaf;
    wire take_phase;
    wire [32:0] phase_size;
    phase_expand #(.BITS(BITS)) replay_phase(
        .packet(winner),.index(phase_index),.result(leaf),
        .valid(take_phase),.size(phase_size));
    wire hit_phase=winner.kind>=9 && take_phase && quot<phase_size;
""")
    s=patch(s,"stage<=IDLE;original<=0;","stage<=IDLE;phase_index<=0;original<=0;")
    s=patch(s,"stage!=IDLE && stage<GOOD","stage!=IDLE && (stage<GOOD || stage==REPLAY)")
    s=patch(s,"                      stage<=DIVIDE;","                      stage<=REPLAY;")
    s=patch(s,"              DIVIDE:begin","""              REPLAY:begin
                  // The same 420 edges are spent on every word. A
                  // zero-length phase does not consume an address.
                  if(winner.kind>=9 && take_phase)begin
                      if(hit_phase)begin
                          winner<=leaf;
                          if(!leaf.possible)bad<=1;
                      end else quot<=quot-phase_size;
                  end
                  if(phase_index==419)begin
                      if(winner.kind>=9 && !hit_phase)bad<=1;
                      stage<=DIVIDE;
                  end else phase_index<=phase_index+1'b1;
              end
              DIVIDE:begin""")
    return s

def sources(folder,online=True,lanes=8):
    need(lanes in (1,8),"tested sizes are 1 and 8")
    folder.mkdir()
    paths=[PREV/"format.svh",PRIOR/"skip.sv",TRAY/"windows.sv",TRAY/"bundle.sv",HERE/"phase.sv"]
    if online:paths.extend([PREV/f for f in HOT]+[PREV/"top.sv"])
    for path in paths:shutil.copyfile(path,folder/path.name)
    files=[folder/path.name for path in paths]
    # Set the default in both front and walk for this standalone build.
    s=(HERE/"prefix.sv").read_text(encoding="utf8").replace("LANES=8","LANES="+str(lanes))
    (folder/"prefix.sv").write_text(s,encoding="utf8")
    files.append(folder/"prefix.sv")
    if online:
        (folder/"resolve.sv").write_text(decoder(),encoding="utf8")
        files.append(folder/"resolve.sv")
    return files

def compiled(tmp,bits,lanes,top,driver):
    if not tmp.exists():tmp.mkdir()
    files=sources(tmp/"source",top=="first_light",lanes)
    if top=="inspect":files.append(HERE/"inspect.sv")
    if driver not in ("interruption.cpp","reserved.cpp"):
        files.extend(PREV/v for v in EARLIER)
    files.append((HERE if driver in ("check.cpp","reserved.cpp") else PREV)/driver)
    return build(tmp,bits,top,list(map(str,files)))

def variants(fn):
    def both(tmp,bits):
        tmp.mkdir()
        return [fn(tmp/str(lanes),bits,lanes) for lanes in (1,8)]
    main(both)

if __name__=="__main__":
    if len(sys.argv) not in (2,3):raise SystemExit("Pass a fresh output folder and optionally 1 or 8")
    for f in sources(Path(sys.argv[1]).resolve(),True,int(sys.argv[2]) if len(sys.argv)==3 else 8):print(f.name)
