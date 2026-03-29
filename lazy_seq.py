#!/usr/bin/env python3
"""lazy_seq - Lazy sequences with memoization and infinite stream support."""
import sys, itertools

class LazySeq:
    def __init__(self, gen_fn):
        self._gen_fn = gen_fn
        self._cache = []
        self._gen = None
        self._exhausted = False

    def _ensure_gen(self):
        if self._gen is None:
            self._gen = self._gen_fn()

    def _realize(self, n):
        self._ensure_gen()
        while len(self._cache) < n and not self._exhausted:
            try:
                self._cache.append(next(self._gen))
            except StopIteration:
                self._exhausted = True

    def take(self, n):
        self._realize(n)
        return self._cache[:n]

    def drop(self, n):
        self._realize(n)
        return LazySeq(lambda: iter(self._cache[n:]) if self._exhausted
                       else itertools.chain(self._cache[n:], self._gen))

    def map(self, fn):
        parent = self
        def gen():
            parent._ensure_gen()
            for x in itertools.chain(parent._cache, parent._gen):
                yield fn(x)
        return LazySeq(gen)

    def filter(self, pred):
        parent = self
        def gen():
            parent._ensure_gen()
            for x in itertools.chain(parent._cache, parent._gen):
                if pred(x):
                    yield x
        return LazySeq(gen)

    def reduce(self, fn, init=None):
        self._ensure_gen()
        acc = init
        for x in itertools.chain(self._cache, self._gen):
            if acc is None:
                acc = x
            else:
                acc = fn(acc, x)
        return acc

    def __iter__(self):
        self._ensure_gen()
        yield from self._cache
        for x in self._gen:
            self._cache.append(x)
            yield x

    @staticmethod
    def from_iter(iterable):
        return LazySeq(lambda: iter(iterable))

    @staticmethod
    def integers(start=0):
        return LazySeq(lambda: itertools.count(start))

    @staticmethod
    def repeat(value):
        return LazySeq(lambda: itertools.repeat(value))

    @staticmethod
    def fibonacci():
        def gen():
            a, b = 0, 1
            while True:
                yield a
                a, b = b, a + b
        return LazySeq(gen)

def test():
    s = LazySeq.from_iter([1, 2, 3, 4, 5])
    assert s.take(3) == [1, 2, 3]
    assert s.take(5) == [1, 2, 3, 4, 5]
    ints = LazySeq.integers(1)
    assert ints.take(5) == [1, 2, 3, 4, 5]
    evens = LazySeq.integers(0).filter(lambda x: x % 2 == 0)
    assert evens.take(5) == [0, 2, 4, 6, 8]
    squares = LazySeq.integers(1).map(lambda x: x ** 2)
    assert squares.take(4) == [1, 4, 9, 16]
    fibs = LazySeq.fibonacci()
    assert fibs.take(8) == [0, 1, 1, 2, 3, 5, 8, 13]
    r = LazySeq.from_iter(range(1, 6)).reduce(lambda a, b: a + b)
    assert r == 15
    rep = LazySeq.repeat(7)
    assert rep.take(3) == [7, 7, 7]
    print("All tests passed!")

if __name__ == "__main__":
    test() if "--test" in sys.argv else print("lazy_seq: Lazy sequences. Use --test")
