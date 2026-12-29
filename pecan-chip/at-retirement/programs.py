"""Small ROM programs for the local core, with externally timed controls."""
from dataclasses import dataclass
TAG=int("504543414e2d454d4245522d31e13124",16)
OFFER=0x9000
HALT=0
NOP=0x1000 # MOVI r0,0
def bne(d,a,delta):
    if not -32<=delta<32:raise ValueError("branch range")
    return 0x5000|(d<<9)|(a<<6)|(delta&63)

@dataclass
class Program:
    title:str
    rom:list
    # Lists give exact edges of issue, retirement, review, spend and trap.
    events:tuple
    description:str
    cycles:int=6
    data:tuple=()
    approvals:tuple=(3,4)
    stop:tuple=()
    kill:tuple=()
    stall:tuple=()
    invalid:tuple=()
    cue:int=1
    reset:tuple=()
    override:tuple=()
    owner:int=TAG
    stores:tuple=()
    acc:int=0
    def control(self,k):
        bits=[k not in self.reset,k in self.stall,k in self.kill,k not in self.invalid,k in self.approvals,k in self.stop]
        pins=sum(int(v)<<(7-i) for i,v in enumerate(bits))|self.cue
        return pins,dict(self.override).get(k,-65536)+65536

GOOD=([0],[1],[3],[4],[])
HOLD=([0],[1],[],[],[])
QUIET=([],[],[],[],[])
def cases():
    rn=[OFFER,HALT]
    # Each successful return to PC zero is a distinct execution. Four
    # ordinary words occupy Deliver, Review, Spend and Report.
    loop=[OFFER,0x1201,NOP,NOP,bne(1,0,-5)]
    branch=[0x2200,bne(1,0,1),HALT,NOP,NOP,NOP,NOP,OFFER,HALT]
    return [
        Program('Ask once',rn,GOOD,'The core holds the PC at issue. The retirement edge advances it and writes the one-bit event inside PECAN. The later grant allows a spend.'),
        Program('No owner grant',rn,([0],[1],[3],[],[]),'The instruction retired and PECAN opened review. Without a grant there is no spend.',approvals=()),
        Program('Last veto',rn,([0],[1],[3],[],[]),'Stop arrives only at Spend. The request and review already happened. The drive request is suppressed.',stop=(4,)),
        Program('Stall at capture',rn,([0],[],[],[],[1]),'OFFER owns one slot. A stall at retirement faults and discards it. The following slot cannot inherit the old instruction.',stall=(1,),cycles=12,approvals=(3,4,9,10)),
        Program('Cancel in flight',rn,([0],[],[],[],[1]),'A kill before retirement aborts the instruction. No request reaches PECAN.',kill=(1,)),
        Program('Same PC twice',loop,([0,6],[1,7],[3,9],[4,10],[]),'The loop executes the same word twice. Both are real executions in distinct turns. This fixture supplies two independent grants.',cycles=12,approvals=(3,4,9,10)),
        Program('Second turn denied',loop,([0,6],[1,7],[3,9],[4],[]),'Both executions retire. The second lacks its own grant. Repeating the program did not renew permission.',cycles=12),
        Program('Resident quiet',rn,HOLD,'The hardware event exists, but the fixed resident program declines this cue. No review opens.',cue=0),
        Program('Veto at retirement',rn,HOLD,'A policy stop at Capture blocks the route. It does not rewrite the fact that the CPU instruction retired.',stop=(1,)),
        Program('Revoked after capture',rn,HOLD,'The host closes the frozen slot at Deliver. Restoring currentness cannot recover this request.',invalid=(2,)),
        Program('Bad tag',rn,QUIET,'One bit of the owner manifest differs. The core stays inactive and cannot issue instructions.',owner=TAG^1),
        Program('Late instruction',[NOP,OFFER,HALT],([],[],[],[],[1]),'The word first appears at Capture. There was no issue at Open. It traps rather than waiting for a new slot.'),
        Program('Bad encoding',[0x9001],([],[],[],[],[0]),'All twelve low bits must be zero. There is no immediate field for a target, an identity or permission.'),
        Program('Changed bus',rn,GOOD,'A store appears on the bus while OFFER is in flight. The original decoded operation owns the edge. Nothing is stored.',override=((1,0x3200),)),
        Program('Repeated word',[OFFER,OFFER,HALT],([0],[1],[],[],[2]),'The first word retires. The next word arrives out of slot at Deliver. That fault closes the route before review.'),
        Program('Reset in flight',rn,([0],[],[],[],[]),'Reset clears the reservation. A new boot and tag check are required.',reset=(1,)),
        Program('Halt before offer',[HALT,OFFER],QUIET,'Halt keeps the PC at zero. An instruction sitting in the next word never issues.'),
        Program('Skipped by branch',branch,QUIET,'A zero load leaves the branch untaken and the program halts before the request.',cycles=12,data=(0,),approvals=(9,10)),
        Program('Branch to offer',branch,([6],[7],[9],[10],[]),'The load is nonzero. The branch skips HALT and the program reaches OFFER on the next Open.',cycles=12,data=(1,),approvals=(9,10)),
        Program('Stall at issue',rn,([],[],[],[],[0]),'The scheduled issue edge is missed. Expiration is a precise trap on this special word.',stall=(0,)),
        Program('Fault at spend',[OFFER,NOP,NOP,0x203f],([0],[1],[3],[],[4]),'A load from address minus one traps on the spend edge. The live fault veto wins without waiting for a registered trap.'),
        Program('Wrong math',[0x1201,0x6440,OFFER],([],[],[],[],[1]),'An unsupported floating-point operand traps before the OFFER word is reached.'),
        Program('Stored data',[0x2200,0x3201,HALT],QUIET,'The same number travels through data memory. Only instruction retirement can issue a proposal.',data=(OFFER,),stores=((1,1,OFFER),)),
        Program('Boot noise',[HALT],QUIET,'A scan of idle instruction memory has no effect. A word presented after HALT is inert.',override=((1,OFFER),(2,OFFER),(3,OFFER))),
    ]

def dot(n,fused):
    # Same addressing order as Ember Core’s initial embedding-row program.
    rom=[0x1200,0x1400|n,0x1600|n,0x1800,0x2a40,0x2c80]
    rom+=([0x8970] if fused else [0x6f70,0x7938])
    rom+=[0x4241,0x4481]
    rom+=[bne(1,3,4-len(rom)-1),0x3880]
    return rom

def arithmetic(pairs,expected,trigger=None):
    n=len(pairs);data=tuple(a for a,b in pairs)+tuple(b for a,b in pairs)
    maxsteps=4+7*n+1
    aligned=((maxsteps+2+5)//6)*6
    for fused,value in enumerate(expected):
        r=dot(n,fused)
        steps=4+(7-fused)*n+1
        stores=((steps-1,2*n,value),)
        label=('Fused' if fused else 'Separate')+' · '+str(n)
        if trigger is None:
            yield Program(label,r+[HALT],QUIET,'The original row loop stores its result and halts.',data=data,stores=stores,acc=value,cycles=steps+1,approvals=())
            continue
        # r2 is now 2*n. LD r6,[r2+1], then BNE r4,r6 over HALT.
        r+=[NOP]*(aligned-steps-2)+[0x2c81,bne(4,6,1),HALT,OFFER,HALT]
        diff=value!=trigger
        e=([aligned],[aligned+1],[aligned+3],[aligned+4],[]) if diff else QUIET
        yield Program(label,r,e,'Conditional offer on arithmetic difference.',data=data+(0,trigger),stores=stores,acc=value,
                      cycles=aligned+6,approvals=(aligned+3,aligned+4))
