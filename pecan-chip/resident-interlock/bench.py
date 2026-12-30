"""Resident bench index with one actual decision path and routes into the bench."""
import json,sys,re
from pathlib import Path
from bell_cases import programs
from bell_run import score
from bell_root import ROOT,HERE,need,text
LABS=[
 ("Approval","The Telltale Pixel","../telltale-pixel/The-Telltale-Pixel.html","Can a scanner read a card that never appeared?"),
 ("Approval","Before the Tap","../before-the-tap/Before-the-Tap.html","What does PECAN show before the key is tapped?"),
 ("Approval","On the Die","../on-the-die/On-the-Die.html","Can PECAN check the signature without trusting the relay?"),
 ("Approval","Your Key","../your-key/Your-Key.html","Can an owner confirm one more review without granting a blink?"),
 ("Approval","Still No","../still-no/Still-No.html","Can a new OFFER repeat a refused request?"),
 ("Approval","At Retirement","../at-retirement/At-Retirement.html","Can a CPU instruction create a request at retirement?"),
 ("Approval","Made This Turn","../made-this-turn/Made-This-Turn.html","Can a later copy speak for a quiet turn?"),
 ("Approval","One Bit In","../one-bit-in/One-Bit-In.html","Who supplies the model tag when software can send one bit?"),
 ("Approval","A Little Static","../a-little-static/A-Little-Static.html","When can noise hide a crossing?"),
 ("Approval","The Far End","../the-far-end/The-Far-End.html","Which wire reaches the reader beyond the last switch?"),
 ("Approval","All Five","../all-five/All-Five.html","Can a switch see a split between identical marks?"),
 ("Approval","Every Handoff","../every-handoff/Every-Handoff.html","What happens if speakers switch at every mark?"),
 ("Approval","The Fourth Handoff","../fourth-handoff/Fourth-Handoff.html","What changes at the fifth switch?"),
 ("Approval","The Third Handoff","../third-handoff/Third-Handoff.html","Can three handoffs create a third valid name?"),
 ("Approval","Anyone Else?","../anyone-else/Anyone-Else.html","Can two chips say the name of a third? Follow the last light."),
 ("Approval","Two Nametags","../two-nametags/Two-Nametags.html","Trade two 128-bit labels and see where the name lives."),
 ("Approval","Room for Ember","../room-for-ember/Room-for-Ember.html","Fit a fixed resident on one tile and withdraw approval on the last edge."),
 ("Approval","One Tile","../tiny-tapeout/One-Tile.html","What fits on one tile? Inspect the cells and follow one wrong bit."),
 ("Approval","Same Socket","Same-Socket.html","Can a replacement finish an earlier lamp’s turn?"),
 ("Approval","Signed at the Lamp","Signed-at-the-Lamp.html","Which lamp signed the receipt, and does it belong to this turn?"),
 ("Approval","The Lamp Writes Back","The-Lamp-Writes-Back.html","Can a named pickup capture a single step of light?"),
 ("Approval","At the Lamp","At-the-Lamp.html","How much light can fit between a release and the next reading?"),
 ("Approval","Wait for Both","Wait-for-Both.html","Does waiting help if the reader keeps the old answer?"),
 ("Approval","Opposite Day","Opposite-Day.html","Can two complementary wires catch a single fault on the last tick?"),
 ("Approval","Say No First","Say-No-First.html","Can a stuck-high wire pass a deliberate low test?"),
 ("Approval","Across the Gap","Across-the-Gap.html","Can a local memory catch an interruption while a wire is quiet?"),
 ("Approval","Hold the Light","Hold-the-Light.html","Wait for the sensors and try a press that starts before they settle."),
 ("Approval","The Light Itself","The-Light-Itself.html","Can two optical views catch a wrong panel report?"),
 ("Approval","At the Click","At-the-Click.html","Capture the exact panel report when a button moves between ticks."),
 ("Approval","When You Press","When-You-Press.html","Hold a button while the card changes during a pause."),
 ("Resident","What Has to Stay","What-Has-to-Stay.html","Swap two equally labeled cards. Test all seven positions on the chip."),
 ("Approval","One Last Edge","One-Last-Edge.html","Pause the reader while the lamp is on. Can it still turn off?"),
 ("Approval","Seven to Spare","Seven-to-Spare.html","Try to keep a vote alive past the last allowed clock."),
 ("Approval","Before the Blink","Before-the-Blink.html","Cut power between programming pulses and retry the grant."),
 ("Resident","Already Ringing","Already-Ringing.html","Compare four policies that give all 64 of the same answers."),
 ("Resident","Still Ember?","../still-ember/Still-Ember.html","Swap a helper while the resident holds a ticket."),
 ("Resident","Break Before Make","Break-Before-Make.html","Skip an all-zero piece of an otherwise identical load."),
 ("Resident","The Old Echo","index.html","Bring a queued request across a replacement."),
 ("Owner","When the Post Comes","When-the-Post-Comes.html","The same event follows two different promises."),
 ("Owner","Job and Lunch","Job-and-Lunch.html","Swap which name belongs to the canceled task."),
 ("Owner","Who Acts?","Who-Acts.html","Separate explaining a task from doing it."),
 ("Owner","Which No?","Which-No.html","Trace a refusal to an action and a person."),
 ("Approval","Hold the Stop","Hold-the-Stop.html","Withdraw briefly between clock edges."),
 ("Approval","One Button","One-Button.html","Press on a card while the proposal changes."),
 ("Approval","Feedback","Feedback.html","Flip one return bit on the display."),
 ("Approval","This Sample","This-Sample.html","Recognize a correct card from the wrong moment."),
 ("Writer","One Borrowed Piece","One-Borrowed-Piece.html","Let a helper finish a resident's question."),
 ("Writer","One Idle Tick","One-Idle-Tick.html","Watch a lost write turn quiet into a question."),
 ("Writer","The Next Read","The-Next-Read.html","Change a value after a successful readback.")
]
CHOICES={
 "normal":("Fresh ring","The contact really fell and rose. The resident requested a blink for @. A press on that card retires the grant before PECAN starts the lamp."),
 "held":("Already high","The resident still requests a blink. A steady high line has never delivered a fresh ring. There is no card to approve."),
 "helper":("Helper asks","The helper's low draft bit says yes while the resident's own score says no. The helper cannot borrow the private request path."),
 "change":("Switch person","After launch the input selects the other person and the draft changes. The approved card and the saved address still belong to @."),
 "wrong_card":("Wrong card","The owner presses while feedback describes the other person. The review fails, leaving the slot open."),
 "no_vote":("No press","The card was displayed, but approval never arrived in this recorded window. The grant stays open."),
 "late":("Last veto","The owner withdraws between edges after the write. The grant stays spent. The output never starts."),
 "power":("Power cut","Power disappears after the persistent write. The surviving word is identical to the successful run, but the lamp never started.")
}
def path_data():
    stimuli=list(programs());result=score(text(ROOT/"sample/high.txt"),"high",stimuli)
    rowmap={f"{k}/{w}":rows for k,w,rows,a,b,keep in stimuli if keep}
    choices={}
    for name in CHOICES:
        for person in (1,2):
            tag=f"{name}/{person}";r=result["stories"][tag];s=r["summary"]
            frames=[]
            for j,(y,(slot,p)) in enumerate(zip(r["pins"],rowmap[tag][1:],strict=True),1):
                frames.append([j,slot,y["bound"],y["ticket"],y["launch"],y["wants"],y["send_cue"],
                  y["show"],y["confirm"],y["wr"],y["effects"],y["journal"],y["draft"],p.get("recipient"),p.get("pulse",0)])
            need(frames[-1][11]==s[-1],tag)
            need(any(x[10] for x in frames)==(name in ("normal","change")),tag)
            choices[tag]=dict(frames=frames,summary=s)
    return choices
def page():
    for _,_,link,_ in LABS:need((HERE/link).is_file(),link)
    value=dict(labs=LABS,names=CHOICES,data=path_data())
    s=text(HERE/"bench.in");need(s.count("__DATA__")==1,"template")
    return s.replace("__DATA__",json.dumps(value,separators=(",",":"),ensure_ascii=False))
if __name__=="__main__":
    html=page();p=HERE/"Bench.html"
    if sys.argv[1:]==["--write"]:
        with p.open("x",encoding="utf8",newline="\n") as h:h.write(html)
    need(text(p)==html,"bench drift")
    print("PASS",len(LABS),"routes,",2*len(CHOICES),"decision histories,",len(html.encode()),"bytes")
