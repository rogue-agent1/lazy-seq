#!/usr/bin/env python3
"""lazy_seq - Lazy sequence with functional operations."""
import sys, itertools

class LazySeq:
    def __init__(self, iterable):
        self._iter = iter(iterable)
        self._ops = []
    
    def map(self, fn):
        return LazySeq(_map_gen(self, fn))
    
    def filter(self, pred):
        return LazySeq(_filter_gen(self, pred))
    
    def flat_map(self, fn):
        return LazySeq(_flatmap_gen(self, fn))
    
    def take(self, n):
        return LazySeq(itertools.islice(self, n))
    
    def drop(self, n):
        return LazySeq(_drop_gen(self, n))
    
    def take_while(self, pred):
        return LazySeq(itertools.takewhile(pred, self))
    
    def drop_while(self, pred):
        return LazySeq(itertools.dropwhile(pred, self))
    
    def zip_with(self, other, fn=lambda a,b: (a,b)):
        return LazySeq(_zip_gen(self, other, fn))
    
    def enumerate(self, start=0):
        return LazySeq(_enum_gen(self, start))
    
    def chunk(self, size):
        return LazySeq(_chunk_gen(self, size))
    
    def scan(self, fn, initial):
        return LazySeq(_scan_gen(self, fn, initial))
    
    def reduce(self, fn, initial=None):
        acc = initial
        first = True
        for item in self:
            if first and initial is None:
                acc = item
                first = False
            else:
                acc = fn(acc, item)
                first = False
        return acc
    
    def to_list(self):
        return list(self)
    
    def first(self, default=None):
        try:
            return next(iter(self))
        except StopIteration:
            return default
    
    def count(self):
        return sum(1 for _ in self)
    
    def __iter__(self):
        return self._iter
    
    def __next__(self):
        return next(self._iter)

def _map_gen(seq, fn):
    for item in seq:
        yield fn(item)

def _filter_gen(seq, pred):
    for item in seq:
        if pred(item):
            yield item

def _flatmap_gen(seq, fn):
    for item in seq:
        yield from fn(item)

def _drop_gen(seq, n):
    it = iter(seq)
    for _ in range(n):
        try: next(it)
        except StopIteration: return
    yield from it

def _zip_gen(s1, s2, fn):
    for a, b in zip(s1, s2):
        yield fn(a, b)

def _enum_gen(seq, start):
    for i, item in builtins_enumerate(seq, start):
        yield (i, item)

builtins_enumerate = enumerate

def _chunk_gen(seq, size):
    chunk = []
    for item in seq:
        chunk.append(item)
        if len(chunk) == size:
            yield chunk
            chunk = []
    if chunk:
        yield chunk

def _scan_gen(seq, fn, initial):
    acc = initial
    yield acc
    for item in seq:
        acc = fn(acc, item)
        yield acc

# Infinite generators
def naturals(start=0):
    return LazySeq(itertools.count(start))

def repeat(value):
    return LazySeq(itertools.repeat(value))

def cycle(iterable):
    return LazySeq(itertools.cycle(iterable))

def fibonacci():
    def _fib():
        a, b = 0, 1
        while True:
            yield a
            a, b = b, a + b
    return LazySeq(_fib())

def test():
    # Basic ops
    result = LazySeq(range(10)).map(lambda x: x*2).filter(lambda x: x > 10).to_list()
    assert result == [12, 14, 16, 18]
    
    # Take/drop
    assert naturals().take(5).to_list() == [0, 1, 2, 3, 4]
    assert LazySeq(range(10)).drop(7).to_list() == [7, 8, 9]
    
    # FlatMap
    assert LazySeq([1,2,3]).flat_map(lambda x: [x, x*10]).to_list() == [1,10,2,20,3,30]
    
    # Reduce
    assert LazySeq(range(1,6)).reduce(lambda a,b: a+b) == 15
    
    # Scan
    assert LazySeq([1,2,3]).scan(lambda a,b: a+b, 0).to_list() == [0,1,3,6]
    
    # Chunk
    assert LazySeq(range(7)).chunk(3).to_list() == [[0,1,2],[3,4,5],[6]]
    
    # Fibonacci
    assert fibonacci().take(8).to_list() == [0, 1, 1, 2, 3, 5, 8, 13]
    
    # Chaining
    result = (naturals(1)
              .filter(lambda x: x % 2 == 0)
              .map(lambda x: x ** 2)
              .take(5)
              .to_list())
    assert result == [4, 16, 36, 64, 100]
    
    # First
    assert naturals().filter(lambda x: x > 100).first() == 101
    
    print("All tests passed!")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        test()
    else:
        print("Usage: lazy_seq.py test")
