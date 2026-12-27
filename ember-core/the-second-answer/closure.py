"""Independent finite replay using the earlier library's arithmetic and bit sets."""
from itertools import permutations
import json
import sys

from knowledge import DOMAIN, HERE, HOLD, NAMES, Policy, ROOT, WORDS, require

sys.path.insert(0, str(HERE.parent/"lending-library"))
from reference import VALUES, TYPES, expected

# Each bit below represents a distinct COUNT, even with multiple tray capacities.
def oracle():
    result = []
    for n in range(256):
        for capacity in range(1, 8):
            vals = [capacity,n] + VALUES[2:]
            bank = [(mask << 10) + val + 1 for mask,val in zip(TYPES, vals)]
            t, s = expected(bank, 0)
            c, f = expected(bank, 1)
            g, _ = expected(bank, 2)
            count, bill = expected(bank, 3)
            result.append((capacity, (t<<8)|s, t, s, (c<<8)|f, g, (count<<8)|bill))
    return result


def mask(worlds):
    v = 0
    for i in worlds:
        v |= 1 << (i//7)
    return v


def example(p, u, queries, raw):
    sid = ROOT
    trace = []
    for q in queries:
        announced, after = p.step(sid, q, u)
        possible = {x//7 for x in p.states[sid] if raw[x][q] == raw[u][q]}
        counts = sorted({x//7 for x in p.states[after]})
        trace.append(dict(before=sid, query=NAMES[q], raw=raw[u][q],
                          if_disclosed=len(possible), shown=announced, after=after,
                          remaining=len(counts), examples=counts[:8]))
        sid = after
    return trace


def examine():
    raw = oracle()
    require(len(raw)==1792 and tuple(raw)==WORDS and tuple(range(1792))==DOMAIN, "raw answers")
    p = Policy()
    require(p.states[ROOT]==tuple(range(1792)) and len(NAMES)==7, "initial uncertainty")
    prior = HERE.parent/"lending-library"/"signals.json"
    pins = json.loads(prior.read_bytes())["live"][0]["pins"]
    u = 17*7+5
    require(pins[3]==(3<<20)+1 and pins[5]==(2<<20)+3 and raw[u]==(6,769,3,1,513,2670,515),
            "prior synthetic Library arithmetic")
    distance = {ROOT:0}
    edges = repair = checks = plain = withheld = held_edges = narrowed = 0
    smallest, largest_keys = 256, 0
    profile = [dict(name=s, releases=0, holds=0) for s in NAMES]
    for i, worlds in enumerate(p.states[1:], 1):
        require(i in distance and p.index[worlds]==i, ("reachability",i))
        for q in range(7):
            eligible = {}
            # Independent mapping from each answer to a bit set of feasible secrets.
            for w in worlds:
                key = raw[w][q]
                eligible[key] = eligible.get(key, 0) | (1 << (w//7))
            bad = {k for k,v in eligible.items() if v.bit_count()==1}
            leaked = set(eligible[k] for k in bad)
            if len(leaked)==1:
                repair += 1
                bad.add(min(eligible.keys()-bad))
            exact = eligible.keys()-bad
            largest_keys = max(largest_keys, len(exact))
            require(set(p.rows[i][q])==exact | ({HOLD} if bad else set()), ("public classes",i,q))
            outputs = {}
            for w in worlds:
                observed, j = p.step(i,q,w)
                want = HOLD if raw[w][q] in bad else raw[w][q]
                require(observed==want, ("observed",i,q,w))
                outputs.setdefault(observed,[]).append(w)
                require(0<j<len(p.states), "invalid successor")
                checks += 1
                if observed==HOLD:
                    withheld += 1
                    profile[q]["holds"] += 1
                else:
                    plain += 1
                    profile[q]["releases"] += 1
            for observed, group in outputs.items():
                j = p.rows[i][q][observed]
                require(tuple(group)==p.states[j], ("history loss",i,q,observed))
                distance.setdefault(j,distance[i]+1)
                distinct = mask(group).bit_count()
                require(distinct>=2, ("unique count",i,q,observed))
                smallest = min(smallest,distinct)
                edges += 1
                if observed==HOLD:
                    held_edges += 1
                    narrowed += int(i!=j)
    require(len(distance)==len(p.states)-1 and checks==7*sum(map(len,p.states))==plain+withheld, "coverage")
    require(p.repairs==repair and held_edges>narrowed>0 and smallest==2, "non-vacuity")
    # Earlier answers must survive more than one step. Every order has two useful releases.
    traces = {}
    for a,b,c in permutations((0,2,3)):
        name = "-".join(NAMES[x] for x in (a,b,c))
        t = example(p,u,[a,b,c],raw)
        require([s["shown"] for s in t]==[raw[u][a],raw[u][b],HOLD], name)
        require(t[1]["remaining"]=={(0,2):6,(0,3):42,(2,3):6}[tuple(sorted((a,b)))] and
                t[2]["if_disclosed"]==1, "all pairs")
        traces[name] = t
    for name, seq in [("first-capacity",[0,1,2,3]),("first-pack",[1,0,6,5])]:
        t = example(p,u,seq,raw)
        require(t[0]["shown"]>=0 and t[1]["shown"]==HOLD and t[1]["if_disclosed"]==1, name)
        traces[name] = t
    require(traces["first-pack"][0]["examples"]==[5,8,11,14,17,20], "reverse pair")
    # Losing the audience ledger, or treating separately shared transcripts as independent.
    a = p.step(ROOT,0,u)[0]
    b = p.step(ROOT,1,u)[0]
    require((b>>8)*a-(b&255)==17, "reset negative control")
    # Naively suppressing only unique results reveals zero by the refusal itself.
    sid = p.step(ROOT,0,5)[1]
    sizes = {}
    for w in p.states[sid]:
        sizes.setdefault(raw[w][2], set()).add(w//7)
    naive = [x for vals in sizes.values() if len(vals)==1 for x in vals]
    pooled = [w//7 for w in p.states[sid] if p.step(sid,2,w)[0]==HOLD]
    require(naive==[0] and pooled==list(range(7)), "silence repair")
    traces["empty"] = example(p,5,[0,2],raw)
    h,k = p.rom()
    stats = dict(worlds=len(raw), states=len(distance), choices=7*len(distance), checks=checks,
        exact=plain, holds=withheld, observations=edges, held_edges=held_edges,
        informative_holds=narrowed, repaired_rows=repair, min_count_choices=smallest,
        longest_shortest_path=max(distance.values()), bits=len(distance).bit_length(),
        header_bytes=len(h), pair_bytes=len(k), max_entries=largest_keys)
    print("PASS closed observation classes",stats)
    print("PASS all six three-answer orders, both packing orders, reset witness and refusal witness")
    return dict(stats=stats, profile=profile, examples=traces,
                naive_hold=naive, safe_hold=pooled, reset_would_reveal=17)


if __name__=="__main__":
    answer = examine()
    if len(sys.argv)==2:
        with open(sys.argv[1],"x",encoding="utf8") as f:
            json.dump(answer,f,indent=1)
