"""Compile the guard for one fixed audience and one immutable inventory."""
from collections import defaultdict
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
NAMES = ("Capacity", "Packing", "Trays", "Spare", "Crates", "Mass", "Dispatch")
DOMAIN = tuple(range(256*7))
ROOT = 1
HOLD = -1


def facts(u):
    n, ix = divmod(u, 7)
    k = ix + 1
    t = (n+k-1)//k
    c = (t+1)//2
    g = 150*n + 40*t
    return k, t*256+t*k-n, t, t*k-n, c*256+2*c-t, g, c*256+(g+125*c+999)//1000


WORDS = tuple(map(facts, DOMAIN))


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def enough(group):
    first = group[0]//7
    return any(x//7 != first for x in group)


def partition(before, q):
    # Decide all visible response classes together. Never expose a reason code.
    groups = defaultdict(list)
    for world in before:
        groups[WORDS[world][q]].append(world)
    clear = {}
    withheld = []
    for word, group in sorted(groups.items()):
        if enough(group):
            clear[word] = tuple(group)
        else:
            withheld.extend(group)
    repair = bool(withheld and not enough(withheld))
    if repair:
        # The state itself includes two counts. There must be another class.
        withheld.extend(clear.pop(min(clear)))
    if withheld:
        clear[HOLD] = tuple(sorted(withheld))
    return clear, repair


class Policy:
    def __init__(self):
        self.states = [(), DOMAIN]  # zero means unprovisioned, never the initial state
        self.index = {DOMAIN: ROOT}
        self.rows = [None]
        self.repairs = 0
        sid = ROOT
        while sid < len(self.states):
            row = []
            for q in range(len(NAMES)):
                cells, repaired = partition(self.states[sid], q)
                self.repairs += repaired
                out = {}
                for word, cell in cells.items():
                    if cell not in self.index:
                        self.index[cell] = len(self.states)
                        self.states.append(cell)
                    out[word] = self.index[cell]
                row.append(out)
            self.rows.append(row)
            sid += 1

    def step(self, sid, q, world):
        require(0 < sid < len(self.states) and 0 <= q < len(NAMES), "invalid state or query")
        require(world in self.states[sid], "snapshot mismatch")
        keys = self.rows[sid][q]
        raw = WORDS[world][q]
        shown = raw if raw in keys else HOLD
        return shown, keys[shown]

    def rom(self):
        # Header has the half-open range of tagged words and the sole hold target.
        # Sorted exact entries carry (16-bit public word, 13-bit next state).
        headers, items = bytearray(), bytearray()
        for row in self.rows[1:]:
            for cells in row:
                start = len(items)//4
                for word, dest in sorted(cells.items()):
                    if word != HOLD:
                        items.extend(struct.pack("<HH", word, dest))
                headers.extend(struct.pack("<HHH", start, len(items)//4, cells.get(HOLD, 0)))
        require(len(self.states)-1 < 8192 and len(items)//4 < 65536, "ROM capacity")
        return headers, items
