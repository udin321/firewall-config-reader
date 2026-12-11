"""Offline candidate matching, not session identity."""
import re
from collections import defaultdict
from datetime import datetime

def timestamp(value):
    try:
        return datetime.fromisoformat(value)
    except (ValueError,TypeError):
        return None

FLOW=re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3}):(\d+)\s*->\s*(\d{1,3}(?:\.\d{1,3}){3}):(\d+)")
def trace_index(rows):
    index=defaultdict(list)
    for row in rows:
        if not row.get("Trace"): continue
        m=FLOW.search(row["Text"])
        p=re.search(r"\bproto=(6|17)\b",row["Text"])
        if m and p:
            a,ap,b,bp=m.groups()
            index[("TCP" if p[1]=="6" else "UDP",*sorted((a+"."+ap,b+"."+bp)))].append((row["File"],str(row["Trace"]),row.get("Timestamp","")))
    return index

def candidates(group,index):
    observed=[t for e in group.get("Events",[]) if (t:=timestamp(e.get("Timestamp")))]
    matches={}
    for f,t,raw in index.get((group["Protocol"],group["Endpoint A"],group["Endpoint B"]),()):
        dt=timestamp(raw)
        comparable=[x for x in observed if dt is not None and (x.utcoffset() is None)==(dt.utcoffset() is None)]
        delta=min((abs((x-dt).total_seconds()) for x in comparable),default=None)
        key=(f,t)
        old=matches.get(key)
        if old is None or (delta is not None and (old["Nearest seconds"] is None or delta<old["Nearest seconds"])):
            matches[key]={"File":f,"Trace":t,"Nearest seconds":delta,"Basis":"Endpoint pair and protocol; clock alignment unverified"}
    return sorted(matches.values(),key=lambda x:(x["Nearest seconds"] is None,x["Nearest seconds"] or 0,x["File"],x["Trace"]))
