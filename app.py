import math

class Fleet:

    def __init__(self):
        self.vehicles = {}

    def register(self, id, pos):
        self.vehicles[id] = {'pos': tuple(pos), 'available': True}

    def assign(self, destination):
        candidates = [k for k, v in self.vehicles.items() if v['available']]
        if not candidates:
            return None
        id = min(candidates, key=lambda k: (math.dist(self.vehicles[k]['pos'], destination), k))
        self.vehicles[id]['available'] = False
        return id

    def release(self, id, pos):
        self.vehicles[id] = {'pos': tuple(pos), 'available': True}
if __name__ == '__main__':
    f = Fleet()
    f.register('V1', (0, 0))
    f.register('V2', (5, 5))
    print(f.assign((4, 4)))
