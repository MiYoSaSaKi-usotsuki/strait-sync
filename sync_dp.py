"""Exact ordered service retiming, integer minutes. Python 3.10+, standard library."""
from bisect import bisect_left, bisect_right
from itertools import pairwise
from typing import NamedTuple


def local_cost(times):
    return sum((v-u)**2 for u, v in pairwise(times))


def local_mean(times):
    return local_cost(times) / (2 * (times[-1]-times[0]))


def guaranteed(times, arrivals, delay, wait):
    """Direct independent check. Each batch needs one common departure for all delays."""
    for a in arrivals:
        i = bisect_left(times, a+delay)
        yield times[i] if i < len(times) and times[i] <= a+wait else None


class Label(NamedTuple):
    square: int
    edits: int
    total_shift: int
    path: tuple


def solve(base, arrivals, radius, delay=5, wait=10, *, gap=(7,44),
          freeze=1, checkpoints=(), budget=None, edit_limit=None):
    """Return (number of protected batches, label). Unlimited sharing, no wraparound.

    Ordered departures have individual windows, a frozen prefix, and a fixed last.
    Each checkpoint t protects the baseline count of departures strictly before t.
    The default squared-headway budget preserves baseline uniform waiting time.
    """
    if (len(base)<2 or any(t>=u for t,u in pairwise(base)) or
            min(radius, delay, wait)<0 or not 1<=freeze<=len(base)
            or not 0<gap[0]<=gap[1]):
        raise ValueError('invalid timetable or parameter')
    budget = local_cost(base) if budget is None else budget
    releases = sorted(a+delay for a in arrivals)
    width = wait-delay
    first = base[0]
    score = sum(first-width<=a<=first for a in releases)
    states = {first: {(score,0): Label(0, 0, 0, (first,))}}
    for i, b in enumerate(base[1:], 1):
        r = 0 if i<freeze or i==len(base)-1 else radius
        ceiling = min([b+r]+[t-1 for t in checkpoints if b<t])
        layer = {}
        for v in range(b-r, ceiling+1):
            best = {}
            stop = bisect_right(releases,v)
            start = bisect_left(releases,v-width)
            for u, labels in states.items():
                if not gap[0]<=v-u<=gap[1]:
                    continue
                # Credit an interval only on the first service >= its release.
                gain = max(0, stop-max(start,bisect_right(releases,u)))
                for (k,_), old in labels.items():
                    edits = old.edits+(b!=v)
                    if edit_limit is not None and edits>edit_limit:
                        continue
                    key = (k+gain, edits if edit_limit is not None else 0)
                    sq = old.square+(v-u)**2
                    if sq>budget or (key in best and best[key].square<sq):
                        continue
                    candidate = Label(sq, edits, old.total_shift+abs(b-v),
                                      old.path+(v,))
                    if key not in best or candidate<best[key]:
                        best[key] = candidate
            # At the same endpoint a better score with no more cost dominates.
            front = {}
            bound = {}
            for k in sorted(best, reverse=True):
                if best[k].square<bound.get(k[1],budget+1):
                    front[k] = best[k]
                    bound[k[1]] = best[k].square
            if front:
                layer[v] = front
        states = layer
    if not states:
        raise ValueError('no feasible schedule')
    (k,_), label = min(states[base[-1]].items(), key=lambda x:(-x[0][0],x[1]))
    return k,label


def minute(clock):
    h,m = map(int,clock.split(':'))
    return 60*h+m


def clock(t):
    return f'{t//60:02d}:{t%60:02d}'
