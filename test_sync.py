"""Small independent oracles. Run with python -m unittest."""
from itertools import product, pairwise
import random
import unittest
from sync_dp import solve, local_cost, guaranteed
from study import BASE, measure


class Timetable(unittest.TestCase):
    def test_boundary(self):
        self.assertEqual(list(guaranteed((10,14,20),[0,5,9,16],5,10)),[10,10,14,None])
        self.assertEqual(solve((0,7,15),[0,0,4],0,0,15)[0],3)
        self.assertEqual(solve((0,7,15),[0,2],0,11,10)[0],0)

    def test_against_tiny_oracle(self):
        rng=random.Random(2212)
        for _ in range(120):
            b=[0]
            for j in range(4):
                b.append(b[-1]+rng.randrange(3,10))
            arr=[rng.randrange(-4,34) for j in range(9)]
            d=rng.randrange(6)
            w=rng.randrange(2,10)
            limit=rng.choice([None,1,2])
            options=[]
            for shift in product(range(-2,3),repeat=3):
                p=tuple(t+s for t,s in zip(b,(0,*shift,0)))
                edits=sum(bool(s) for s in shift)
                if limit is not None and edits>limit:
                    continue
                if not all(3<=y-x<=9 for x,y in pairwise(p)):
                    continue
                if sum(t<12 for t in p)<sum(t<12 for t in b) or local_cost(p)>local_cost(b):
                    continue
                hits=sum(any(a+d<=t<=a+w for t in p) for a in arr)
                options.append((-hits,local_cost(p),edits,sum(map(abs,shift)),p))
            k,l=solve(b,arr,2,d,w,gap=(3,9),checkpoints=(12,),edit_limit=limit)
            self.assertEqual((-k,*l),min(options))

    def test_certificate(self):
        arr=range(510,1321,30)
        upper=sum(any(a<=b<=a+15 for b in BASE) for a in arr)
        self.assertEqual((upper,local_cost(BASE)),(19,24666))
        for n,target in [(15,18),(16,19),(None,19)]:
            k,l=solve(BASE,arr,5,freeze=7,checkpoints=(540,),edit_limit=n)
            self.assertEqual(k,target)
            self.assertEqual(k,measure(l.path,arr)['protected'])

    def test_infeasible(self):
        with self.assertRaises(ValueError):
            solve((1,2),[],0)
