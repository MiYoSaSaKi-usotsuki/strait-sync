"""Recreate the Haikou experiments and a non-rail example."""
import csv
import json
from itertools import pairwise
from pathlib import Path
from statistics import mean
from bisect import bisect_left
from sync_dp import minute, clock, solve, local_mean, guaranteed

ROOT = Path(__file__).resolve().parent
BASE = tuple(map(minute,(ROOT/'haikou.txt').read_text().split()))
OUT = ROOT/'results'


def write(name, rows):
    with (OUT/name).open('w',newline='',encoding='utf8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def measure(path, arrivals, d=5):
    assert path[:7]==BASE[:7] and path[-1]==BASE[-1] and len(path)==48
    assert sum(t<540 for t in path)>=10 and local_mean(path)<=local_mean(BASE)
    gaps = [b-a for a,b in pairwise(path)]
    assert min(gaps)>=7 and max(gaps)<=44
    shifts = [abs(a-b) for a,b in zip(path,BASE)]
    # Walk-up passengers take the next departure, even if unprotected.
    waits = [path[bisect_left(path,a+j)]-a-j for a in arrivals for j in range(d+1)]
    return dict(protected=sum(t is not None for t in guaranteed(path,arrivals,d,10)),
                on_time=sum(t is not None for t in guaranteed(path,arrivals,0,10)),
                local_mean=round(local_mean(path),4), max_gap=max(gaps),
                changed=sum(bool(t) for t in shifts), max_shift=max(shifts),
                mean_next=round(mean(waits),4), worst_next=max(waits))


def fit(arrivals,r,d):
    k, label = solve(BASE,arrivals,r,d,freeze=7,checkpoints=(540,))
    assert k==measure(label.path,arrivals,d)['protected']
    assert label.total_shift==sum(abs(a-b) for a,b in zip(BASE,label.path))
    assert label.path and max(abs(a-b) for a,b in zip(BASE,label.path))<=r
    return label.path


def main():
    OUT.mkdir(exist_ok=True)
    assert len(BASE)==48 and round(local_mean(BASE),2)==12.66
    waves = tuple(range(510,1321,30))
    # Nominal symmetric rotation. Each vessel switches shore every 90 minutes.
    legs=[]
    for i, ready in enumerate(waves):
        for shore in (0,1):
            vessel=1+i%3+3*(shore^(i//3%2))
            legs.append(dict(ship=vessel,origin=('north','south')[shore],
                      depart=clock(ready-90),dock=clock(ready-15),available=clock(ready)))
    for v in range(1,7):
        chain=[leg for leg in legs if leg['ship']==v]
        for a,b in pairwise(chain):
            assert a['available']==b['depart'] and a['origin']!=b['origin']
    write('fleet.csv',legs)
    table = dict(original=BASE, punctual=fit(waves,5,0), robust=fit(waves,5,5))
    caps=[]
    for n in [0,4,8,12,14,15,16]:
        k, label=solve(BASE,waves,5,freeze=7,checkpoints=(540,),edit_limit=n)
        assert k==measure(label.path,waves)['protected'] and label.edits<=n
        caps.append(dict(limit=n,square=label.square,**measure(label.path,waves)))
    write('edits.csv',caps)
    table['sparse']=label.path
    k15, relaxed=solve(BASE,waves,5,freeze=7,checkpoints=(540,),
                       edit_limit=15,budget=47*44**2)
    print('15 changes without mean constraint:',k15,relaxed.square,local_mean(relaxed.path))
    assert k15==19 and relaxed.square==24710
    summary = [dict(plan=k,**measure(p,waves)) for k,p in table.items()]
    print(*summary,sep='\n',flush=True)
    write('summary.csv', summary)
    write('departures.csv',[dict(index=i+1,**{k:clock(p[i]) for k,p in table.items()})
                            for i in range(len(BASE))])
    write('connections.csv',[dict(ready=clock(a),opens=clock(a+5),closes=clock(a+10),
        **{k:next((clock(t) for t in p if a+5<=t<=a+10),'') for k,p in table.items()})
        for a in waves])
    frontier=[]
    for d in [0,3,5,8,10]:
        for r in [0,1,2,3,4,5,6,8,10,12,15]:
            p=fit(waves,r,d)
            frontier.append(dict(delay=d,radius=r,**measure(p,waves,d)))
    write('frontier.csv',frontier)
    phases=[]
    atlas=[]
    for start in range(490,520):
        arr=tuple(range(start,start+28*30,30))
        for r in (0,3,5,8,12):
            path=fit(arr,r,5)
            phases.append(dict(first=clock(start),radius=r,**measure(path,arr)))
            atlas.append([start,r,path])
    write('phases.csv',phases)
    (OUT/'atlas.json').write_text(json.dumps(atlas,separators=(',',':'))+'\n')
    for r in [0,3,5,8,12]:
        vals=[x['protected'] for x in phases if x['radius']==r]
        print(r,min(vals),mean(vals),max(vals))
    # Warehouse parcels become ready in batches. A courier serves all ready bins.
    lab=(0,18,36,54,72,90,108,126,144,162,180)
    ready=(11,29,48,66,89,102,119,136,158)
    # This version allows an extra 2% on the uniform-arrival wait budget.
    from sync_dp import local_cost
    k,answer=solve(lab,ready,4,3,7,gap=(10,25),budget=local_cost(lab)*102//100)
    old=sum(x is not None for x in guaranteed(lab,ready,3,7))
    assert k==sum(x is not None for x in guaranteed(answer.path,ready,3,7))
    print('Courier example:',old,k,answer)
    write('courier.csv',[dict(before=a,after=b) for a,b in zip(lab,answer.path)])


if __name__=='__main__':
    main()
