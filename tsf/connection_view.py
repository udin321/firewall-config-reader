"""Passive, read-only conversation summaries for captured IPv4 traffic text."""
import re
from ipaddress import IPv4Address
from collections import defaultdict
PACKET=re.compile(r'(?P<src>\d{1,3}(?:\.\d{1,3}){3}\.\d+)\s*->\s*(?P<dst>\d{1,3}(?:\.\d{1,3}){3}\.\d+):\s*(?P<detail>.*)',re.I)
def _number(detail, field):
    m=re.search(r"\b"+field+r"\s*[=:]?\s*(\d+)\b",detail,re.I)
    return int(m.group(1)) if m else None

def conversations(rows):
    groups=defaultdict(list)
    for row in rows:
        m=PACKET.search(row["Text"])
        if not m: continue
        detail=m["detail"]
        flags=set(re.findall(r'\b(syn|ack|rst|fin)\b',detail,re.I))
        flags={f.lower() for f in flags}
        protocol = "UDP" if re.search(r"\budp\b", detail, re.I) else "TCP" if flags or re.search(r"\btcp\b", detail, re.I) else ""
        if not protocol: continue
        interface = re.search(r"(\S+)\s+(in|out)\s*$", row["Text"][:m.start()])
        a,b=m["src"],m["dst"]
        try:
            for endpoint in (a,b):
                ip,port=endpoint.rsplit(".",1)
                IPv4Address(ip)
                if not 0<=int(port)<=65535: raise ValueError("port")
        except ValueError:
            continue
        key=(row["File"],protocol,*sorted((a,b)))
        groups[key].append({"Source":a,"Destination":b,"Flags":", ".join(sorted(flags)) or protocol,"Interface":interface.group(1) if interface else "", "Direction":interface.group(2) if interface else "","Line":row["Line"],"Timestamp":row["Timestamp"],"Evidence":row["Text"],"Sequence":_number(detail,"seq"),"Acknowledgment":_number(detail,"ack")})
    result=[]
    for (file,protocol,a,b),events in groups.items():
        events.sort(key=lambda e:e["Line"])
        syn=None; reply=False; complete=False; reset=False; fin=False
        for e in events:
            flags=set(e["Flags"].split(", "))
            direction=(e["Source"],e["Destination"])
            if "rst" in flags: reset=True
            if "fin" in flags: fin=True
            if "syn" in flags and "ack" not in flags:
                syn=direction; reply=False
            elif syn and direction==syn[::-1] and {"syn","ack"}<=flags:
                reply=True
            elif syn and direction==syn and reply and "ack" in flags and "syn" not in flags:
                complete=True
        state="Reset observed" if reset else "FIN observed" if fin else "Handshake flags observed" if complete else "Partial handshake evidence" if syn else "State undetermined"
        if protocol == "UDP":
            state = "Bidirectional traffic observed" if len({e["Source"] for e in events}) > 1 else "One-way traffic observed"
        result.append({"Protocol":protocol,"File":file,"Endpoint A":a,"Endpoint B":b,"Observed lines":len(events),"State":state,"Forward observations":sum(e["Source"]==a for e in events),"Reverse observations":sum(e["Source"]==b for e in events),"Events":events})
    return result
