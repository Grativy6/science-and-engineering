"""The actual small, bounded learner. All lessons run on copies of Cinder."""
import json
from itertools import product
from pathlib import Path
import sys

ORIGIN=Path(__file__).resolve().parents[1]/"who-asked"
sys.path.insert(0,str(ORIGIN))
from emitter import forward

INPUTS=tuple(product((0,1),repeat=2))
CUES={"A":(0,1), "B":(1,1)}
ROOT=(ORIGIN/"cinder.json").read_bytes().replace(b"\r\n",b"\n")


def encode(model):
    return (json.dumps(model,sort_keys=True,separators=(",",":"))+"\n").encode()


class Cinder:
    def __init__(self,raw=ROOT):
        self.model=json.loads(raw)
        if encode(self.model)!=raw:
            raise ValueError("noncanonical model")

    @property
    def raw(self):
        return encode(self.model)

    def predict(self):
        return "".join(str(int(forward(self.raw,x))) for x in INPUTS)

    def features(self,cue):
        x,y=CUES[cue]
        return [max(0,i*x+j*y+b) for i,j,b in self.model["hidden"]]

    def score(self,cue):
        i,j=self.features(cue)
        u,v,b=self.model["readout"]
        return u*i+v*j+b

    def mistakes(self):
        return [c for c in CUES if not forward(self.raw,CUES[c])]

    def choose(self):
        # Ask for practice where the signed score is lowest.
        return min(self.mistakes(),key=lambda c:(self.score(c),c),default=None)

    def learn(self,cue):
        if cue not in self.mistakes():
            raise ValueError("no update on a correct answer")
        # Unit-step perceptron correction for target +1. Bias stays fixed.
        for k,value in enumerate(self.features(cue)):
            self.model["readout"][k]+=value
        return self.raw


if __name__=="__main__":
    agent=Cinder()
    print("start",agent.model["readout"],agent.predict())
    while (cue:=agent.choose()) is not None:
        agent.learn(cue)
        print(cue,agent.model["readout"],agent.predict())
