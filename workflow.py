"""Dispatch a series of delivery requests, record unassigned jobs, track vehicle utilization, and summarize nearest-vehicle assignments."""
from app import Fleet
from collections import Counter

def run(data):
    fleet = Fleet()
    out = []
    counts = Counter()
    for id, pos in data['vehicles'].items():
        fleet.register(id, pos)
    for event in data['events']:
        if event['action'] == 'assign':
            id = fleet.assign(event['destination'])
            out.append({'request': event['request'], 'vehicle': id})
            if id:
                counts[id] += 1
        elif event['action'] == 'release':
            fleet.release(event['vehicle'], event['position'])
        else:
            raise ValueError('Unknown action')
    return {'assignments': out, 'by_vehicle': dict(counts), 'unassigned': sum((x['vehicle'] is None for x in out)), 'currently_available': sum((v['available'] for v in fleet.vehicles.values()))}
