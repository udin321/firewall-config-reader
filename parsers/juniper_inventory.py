"""Presentation models for read-only Junos configuration."""
from collections import OrderedDict
import re

def inventory(rows, prefix, pattern, labels):
    groups=OrderedDict()
    for row in rows:
        path=row["Path"].replace("inactive: ","")
        if not path.startswith(prefix):
            continue
        m=re.match(pattern,path)
        if not m:
            continue
        key=m.groups()
        if key not in groups:
            groups[key] = dict(zip(labels,key), **{"Statements":0,"First line":row["Line"],"State":"Inactive" if row["State"]=="Inactive" else "Configured"})
        g=groups[key]
        g["Statements"]+=1
        if row["State"]!=g["State"]:
            g["State"]="Mixed"
    return list(groups.values())

def policies(rows):
    result=OrderedDict()
    for row in rows:
        path=row["Path"].replace("inactive: ","")
        m=re.match(r"security / policies / from-zone (.*?) to-zone (.*?) / policy ([^/]+?)(?: / (.*))?$",path)
        if not m:
            continue
        src,dst,name,tail=m.groups()
        key=(src,dst,name)
        g=result.setdefault(key,{"Order":len(result)+1,"Name":name,"From zone":src,"To zone":dst,"Source":"","Destination":"","Application":"","Action":"","Logging":"","Description":"","First line":row["Line"],"State":row["State"]})
        statement=row["Statement"]
        field,_,value=statement.partition(" ")
        if tail=="match":
            col={"source-address":"Source","destination-address":"Destination","application":"Application"}.get(field)
            if col:
                g[col]=" ".join(filter(None,[g[col],value]))
        elif tail=="then" and field in ("permit","deny","reject"):
            g["Action"]=field
        elif tail and tail.startswith("then / log"):
            g["Logging"]=" ".join(filter(None,[g["Logging"],statement]))
        elif not tail and field=="description":
            g["Description"]=value
        if g["State"]!=row["State"]:
            g["State"]="Mixed"
    return list(result.values())

def interfaces(rows):
    return inventory(rows,"interfaces / ",r"interfaces / ([^/]+?)(?: / |$)",["Interface"])

def zones(rows):
    return inventory(rows,"security / zones / ",r"security / zones / security-zone ([^/]+?)(?: / |$)",["Zone"])

def applications(rows):
    return inventory(rows,"applications / ",r"applications / (application(?:-set)?) ([^/]+?)(?: / |$)",["Type","Name"])

def nat(rows):
    return inventory(rows,"security / nat / ",r"security / nat / ([^/]+?) / (rule-set|pool) ([^/]+?)(?: / |$)",["NAT type","Type","Name"])

def cluster(rows):
    return inventory(rows,"groups / ",r"groups / ([^/]+?)(?: / |$)",["Group"])
