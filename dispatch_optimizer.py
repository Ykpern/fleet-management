"""Distance-based assignment planning with exclusive reservations."""

from math import dist

def analyze(data):
    vehicles={key:tuple(value) for key,value in data["vehicles"].items()}
    busy=set()
    assignments=[]
    distance_total=0.0
    for event in data["events"]:
        if event["action"]=="release":
            key=event["vehicle"]
            if key not in vehicles: raise ValueError("Unknown vehicle")
            busy.discard(key); vehicles[key]=tuple(event["position"])
        elif event["action"]=="assign":
            options=[key for key in vehicles if key not in busy]
            if not options:
                assignments.append({"request":event["request"],"vehicle":None})
                continue
            key=min(options,key=lambda k:(dist(vehicles[k],event["destination"]),k))
            distance=dist(vehicles[key],event["destination"])
            distance_total+=distance
            busy.add(key)
            assignments.append({"request":event["request"],"vehicle":key,"distance":round(distance,4)})
    return {"assignments":assignments,"occupied":sorted(busy),"total_deadhead_distance":round(distance_total,4)}
