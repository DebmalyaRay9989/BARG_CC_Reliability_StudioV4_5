"""Small per-session LRU of fits. Always rescore in the original engine."""
from collections import OrderedDict
from hashlib import sha256
import numpy as np

class FitCache:
    def __init__(self, budget=4*1024**2):
        self.items=OrderedDict()
        self.bytes=0
        self.budget=budget
        self.hits=0

    def bind(self, data, fit):
        arr=np.ascontiguousarray(data)
        identity=(arr.shape,arr.dtype.str,sha256(arr.view(np.uint8)).digest())
        def solve(k, seed, restarts):
            key=(identity,k,seed,restarts)
            if key in self.items:
                self.hits+=1
                self.items.move_to_end(key)
                return tuple(a.copy() for a in self.items[key])
            pair=fit(data,k,seed,restarts)
            size=sum(a.nbytes for a in pair)
            if size<=self.budget:
                while self.items and (self.bytes+size>self.budget or len(self.items)>=24):
                    self.bytes-=sum(a.nbytes for a in self.items.popitem(last=False)[1])
                self.items[key]=tuple(a.copy() for a in pair)
                self.bytes+=size
            return pair
        return solve
