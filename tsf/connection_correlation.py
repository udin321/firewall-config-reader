"""Offline candidate matching, not session identity."""
import re
from collections import defaultdict
FLOW=re.compile(r"\b(\d{1,3}(?:\.\d{1,3}){3}):(\d+)\s*->\s*(\d{1,3}(?:\.\d{1,3}){3}):(\d+)")
def trace_index(rows):
    index=defaultdict(set)
    for row in rows:
        if not row.get("Trace"): continue
        m=FLOW.search(row["Text"])
        p=re.search(r"\bproto=(6|17)\b",row["Text"])
        if m and p:
            a,ap,b,bp=m.groups()
            index[("TCP" if p[1]=="6" else "UDP",*sorted((a+"."+ap,b+"."+bp)))].add((row["File"],str(row["Trace"])))
    return index

def candidates(group,index):
    return [{"File":f,"Trace":t,"Basis":"Endpoint pair and protocol only"} for f,t in sorted(index.get((group["Protocol"],group["Endpoint A"],group["Endpoint B"]),()))]
