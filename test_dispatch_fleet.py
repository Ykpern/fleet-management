from dispatch_fleet import Fleet
f = Fleet()
f.register('a', (0, 0))
f.register('b', (3, 3))
assert f.assign((2, 2)) == 'b'
assert f.assign((2, 2)) == 'a'
assert f.assign((2, 2)) is None
f.release('b', (2, 2))
assert f.assign((2, 2)) == 'b'
print('Fleet tests passed')
