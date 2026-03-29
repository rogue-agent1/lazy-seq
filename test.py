from lazy_seq import LazySeq, naturals, repeat, iterate
assert naturals().take(5) == [0,1,2,3,4]
assert naturals(10).take(3) == [10,11,12]
assert naturals().filter(lambda x: x%2==0).take(5) == [0,2,4,6,8]
assert naturals().map(lambda x: x*x).take(4) == [0,1,4,9]
assert naturals(1).take_while(lambda x: x<5).take(10) == [1,2,3,4]
assert naturals(1).drop(3).take(3) == [4,5,6]
assert repeat(42).take(3) == [42,42,42]
fibs = iterate(lambda x: (x[1],x[0]+x[1]), (0,1)).map(lambda x: x[0])
assert fibs.take(8) == [0,1,1,2,3,5,8,13]
z = naturals().zip_with(naturals(100)).take(3)
assert z == [(0,100),(1,101),(2,102)]
fm = naturals(1).flat_map(lambda x: [x, x*10]).take(6)
assert fm == [1,10,2,20,3,30]
print("lazy_seq tests passed")
