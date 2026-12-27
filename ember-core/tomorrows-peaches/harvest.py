"""An exact two-date observer. One delivery occurs between two runs of questions."""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"the-second-answer"))
from knowledge import WORDS, NAMES, HOLD, require
sys.path.pop(0)

# Index is ((old * 7 + k - 1) * 4 + arrival). Arrival 0 means before delivery.
INITIAL = tuple(range(0, 253*7*4, 4))
OLD = tuple(w//28 for w in range(7084))
NOW = tuple(x+(w%4) for w,x in enumerate(OLD))
ANSWERS = tuple(WORDS[(w//4)+7*(w%4)] for w in range(len(OLD)))


def inventory(n, k, arrival=0):
    require(0<=n<=252 and 1<=k<=7 and 0<=arrival<=3, "inventory")
    return 28*n+4*(k-1)+arrival


def deliver(before, announcement):
    """None is an undisclosed size. Every old world admits all three sizes."""
    require(announcement in (None,1,2,3) and all(w%4==0 for w in before), "arrival")
    if announcement is None:
        return tuple(w+d for w in before for d in (1,2,3))
    return tuple(w+announcement for w in before)


def enough(group):
    first = group[0]
    return (any(OLD[w]!=OLD[first] for w in group) and
            any(NOW[w]!=NOW[first] for w in group))


def partition(state, job, current_only=False):
    # current_only is the intentionally flawed control for comparison.
    def safe(g):
        if current_only:
            return any(NOW[w]!=NOW[g[0]] for w in g)
        return enough(g)
    bins = {}
    for w in state:
        bins.setdefault(ANSWERS[w][job], []).append(w)
    exact, withheld = {}, []
    for word, group in bins.items():
        if safe(group):
            exact[word] = tuple(group)
        else:
            withheld.extend(group)
    if withheld:
        if not safe(withheld):
            # A whole additional class repairs a hold that would reveal either date.
            withheld.extend(exact.pop(min(exact)))
        exact[HOLD] = tuple(sorted(withheld))
    return exact


def answer(state, real, job, current_only=False):
    require(real in state and 0<=job<len(NAMES), "request outside state")
    groups = partition(state,job,current_only)
    raw = ANSWERS[real][job]
    observed = raw if raw in groups else HOLD
    return observed,groups[observed]


def support(s):
    return (sorted({OLD[w] for w in s}),sorted({NOW[w] for w in s}))


def changing_witness(announcement=None, prior=1, initial_count=17, k=6, amount=2, following=0):
    w = inventory(initial_count,k)
    first,s = answer(INITIAL,w,prior)
    delivered = deliver(s,announcement)
    actual = w+amount
    later,protected = answer(delivered,actual,following)
    naive,miss = answer(delivered,actual,following,True)
    return dict(first=first, before=support(s)[0], after_move=support(delivered),
                current_only=naive, current_only_support=support(miss),
                guarded=later, guarded_support=support(protected))


if __name__=="__main__":
    for announced in (None,2):
        print("Reported delivery",announced,changing_witness(announced))
