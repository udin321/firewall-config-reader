"""Conservative offline evidence assessment; no live network actions."""
from collections import defaultdict
import re

def assess(events):
    seen=defaultdict(list)
    syns={}
    replies={}
    validated=False
    repeats=0
    for e in events:
        flags=set(e["Flags"].split(", "))
        direction=(e["Source"],e["Destination"])
        seq,ack=e["Sequence"],e["Acknowledgment"]
        e["Observation type"]="Observed"
        if seq is not None and flags.intersection({"syn","fin","rst"}):
            key=(direction,e["Flags"],seq,ack)
            if seen[key]:
                repeats+=1
                e["Observation type"]="Repeated signature; cause uncertain"
            seen[key].append(e["Line"])
        if "syn" in flags and "ack" not in flags and seq is not None:
            syns[direction]=seq
        elif {"syn","ack"}<=flags and seq is not None and direction[::-1] in syns:
            if ack==(syns[direction[::-1]]+1)%2**32:
                replies[direction[::-1]]=seq
        elif "ack" in flags and not flags.intersection({"syn","rst","fin"}) and direction in replies:
            if ack==(replies[direction]+1)%2**32 and seq==(syns[direction]+1)%2**32:
                validated=True
    return {"Sequence validation":"Matching handshake sequence values observed" if validated else "Not established from available evidence","Repeated signatures":repeats}

def report(group):
    return "\n".join(["Connection investigation — offline evidence",*[f"{k}: {v}" for k,v in group.items() if k!="Events"],"", "Observations (source file and line):",*[f'{e["Line"]}: {e["Evidence"]}' for e in group["Events"]],"","Limitations: repeated observations may reflect capture on multiple interfaces. Endpoint grouping does not prove session identity, delivery or application success."])
