#!/usr/bin/env python3
"""Lazy sequence library. Zero dependencies."""

class LazySeq:
    def __init__(self, gen):
        self._gen = gen; self._cache = []; self._exhausted = False

    def __iter__(self):
        i = 0
        while True:
            if i < len(self._cache): yield self._cache[i]; i += 1; continue
            if self._exhausted: return
            try: val = next(self._gen); self._cache.append(val); yield val; i += 1
            except StopIteration: self._exhausted = True; return

    def take(self, n):
        result = []
        for i, v in enumerate(self):
            if i >= n: break
            result.append(v)
        return result

    def drop(self, n):
        def gen():
            for i, v in enumerate(self):
                if i >= n: yield v
        return LazySeq(gen())

    def map(self, fn):
        def gen():
            for v in self: yield fn(v)
        return LazySeq(gen())

    def filter(self, fn):
        def gen():
            for v in self:
                if fn(v): yield v
        return LazySeq(gen())

    def reduce(self, fn, init=None):
        acc = init; first = True
        for v in self:
            if first and init is None: acc = v; first = False
            else: acc = fn(acc, v); first = False
        return acc

    def zip_with(self, other, fn=None):
        if fn is None: fn = lambda a, b: (a, b)
        def gen():
            for a, b in zip(self, other): yield fn(a, b)
        return LazySeq(gen())

    def flat_map(self, fn):
        def gen():
            for v in self:
                for x in fn(v): yield x
        return LazySeq(gen())

    def take_while(self, fn):
        def gen():
            for v in self:
                if not fn(v): return
                yield v
        return LazySeq(gen())

def naturals(start=0):
    def gen():
        n = start
        while True: yield n; n += 1
    return LazySeq(gen())

def repeat(val):
    def gen():
        while True: yield val
    return LazySeq(gen())

def iterate(fn, seed):
    def gen():
        val = seed
        while True: yield val; val = fn(val)
    return LazySeq(gen())

if __name__ == "__main__":
    fibs = iterate(lambda x: (x[1], x[0]+x[1]), (0,1)).map(lambda x: x[0])
    print(fibs.take(10))
